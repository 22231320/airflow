from __future__ import annotations

from typing import Dict, Any, List, Optional
import polars as pl

REQUIRED_COLUMNS = {
	"Ad unit": ["Ad unit", "Ad unit ID", "Ad unit name", "Ad unit (hierarchy)"],
	"Date": ["Date", "Day", "Date range"],
	"Total code served count": ["Total code served count", "Impressions"],
	"Unfilled impressions": ["Unfilled impressions"],
	"Total revenue": ["Total revenue", "Estimated revenue", "Revenue"],
	"Total CTR": ["Total CTR", "CTR"],
	"Total ad requests": ["Total ad requests", "Ad requests"],
	"Total fill rate": ["Total fill rate", "Fill rate"],
}

OPTIONAL_COLUMNS = {
	"CPM": ["CPM", "Average eCPM", "eCPM"],
	"CPC": ["CPC"],
	"Viewability": ["Viewability", "Viewable rate"],
}

ALERT_THRESHOLDS = {
	"revenue_drop_critical": -30,
	"revenue_drop_high": -20,
	"revenue_drop_medium": -10,
	"fill_rate_drop_critical": -15,
	"fill_rate_drop_high": -10,
	"ctr_drop_critical": -25,
	"ctr_drop_high": -15,
	"impression_drop_critical": -40,
	"impression_drop_high": -25,
	"revenue_increase": 15,
	"fill_rate_increase": 5,
	"ctr_increase": 10,
	"impression_increase": 20,
	"unfilled_spike": 25,
}


def _find_column(columns: List[str], candidates: List[str]) -> str:
	for cand in candidates:
		if cand in columns:
			return cand
	raise ValueError(f"Required columns missing: any of {candidates}")


def _normalize_columns(df: pl.DataFrame) -> pl.DataFrame:
	columns = df.columns
	mapping: Dict[str, str] = {}
	for std, candidates in REQUIRED_COLUMNS.items():
		mapping[_find_column(columns, candidates)] = std
	for std, candidates in OPTIONAL_COLUMNS.items():
		for c in candidates:
			if c in columns:
				mapping[c] = std
				break
	return df.rename(mapping)


def _coerce_types(df: pl.DataFrame) -> pl.DataFrame:
	# Dates
	if df.schema.get("Date") is not None:
		df = df.with_columns(pl.col("Date").str.strptime(pl.Date, strict=False).alias("Date"))
	# Numerics: strip commas/percent/currency
	numeric_cols = [
		"Total code served count",
		"Unfilled impressions",
		"Total revenue",
		"Total CTR",
		"Total ad requests",
		"Total fill rate",
		"CPM",
		"CPC",
		"Viewability",
	]
	for col in numeric_cols:
		if col in df.columns:
			df = df.with_columns(
				pl.when(pl.col(col).is_not_null())
					.then(pl.col(col).cast(pl.Utf8, strict=False)
						.str.replace_all(",", "")
						.str.replace_all("%", "")
						.str.replace_all("$", ""))
					.otherwise(pl.lit(None))
					.alias(col)
			).with_columns(pl.col(col).cast(pl.Float64, strict=False))
	return df


def _compute_derived(df: pl.DataFrame) -> pl.DataFrame:
	if "CPM" not in df.columns and "Total revenue" in df.columns and "Total code served count" in df.columns:
		df = df.with_columns(
			(pl.col("Total revenue") / pl.when(pl.col("Total code served count") == 0).then(None).otherwise(pl.col("Total code served count")) * 1000.0).alias("CPM")
		)
	if "Total fill rate" in df.columns:
		df = df.with_columns(
			pl.when(pl.col("Total fill rate") <= 1).then(pl.col("Total fill rate") * 100).otherwise(pl.col("Total fill rate")).alias("Total fill rate")
		)
	if "Total CTR" in df.columns:
		df = df.with_columns(
			pl.when(pl.col("Total CTR") <= 1).then(pl.col("Total CTR") * 100).otherwise(pl.col("Total CTR")).alias("Total CTR")
		)
	return df


def _pct_change_expr(col: str) -> pl.Expr:
	return ((pl.col(col) - pl.col(col).shift(1)) / pl.col(col).shift(1)) * 100.0


def _severity(value_pct: float) -> str:
	v = value_pct
	if v <= -30:
		return "Critical"
	if v <= -20:
		return "High"
	if v <= -10:
		return "Medium"
	if v <= -5:
		return "Low"
	return "Info"


def _positive_severity(value_pct: float) -> str:
	v = value_pct
	if v >= 30:
		return "Outstanding"
	if v >= 20:
		return "Strong"
	if v >= 10:
		return "Moderate"
	if v >= 5:
		return "Mild"
	return "Info"


def _summarize_changes(unit_df: pl.DataFrame) -> Dict[str, Any]:
	unit_df = unit_df.sort(by="Date")
	res = {"alerts": [], "positives": []}
	metrics = [
		("Total revenue", -10.0, ALERT_THRESHOLDS["revenue_increase"]),
		("Total fill rate", -5.0, ALERT_THRESHOLDS["fill_rate_increase"]),
		("Total CTR", -15.0, ALERT_THRESHOLDS["ctr_increase"]),
		("Total code served count", -20.0, ALERT_THRESHOLDS["impression_increase"]),
		("Unfilled impressions", float(ALERT_THRESHOLDS["unfilled_spike"] * -1), None),
	]
	for metric, drop_thr, inc_thr in metrics:
		if metric not in unit_df.columns or unit_df.height < 2:
			continue
		changes = unit_df.with_columns(_pct_change_expr(metric).alias("__chg__"))
		chg = changes["__chg__"].to_list()[-1]
		if chg is None:
			continue
		chg_f = float(chg)
		if metric == "Unfilled impressions":
			if chg_f >= ALERT_THRESHOLDS["unfilled_spike"]:
				res["alerts"].append({"metric": metric, "change_pct": round(chg_f, 2), "severity": _severity(-chg_f)})
			continue
		if chg_f <= drop_thr:
			res["alerts"].append({"metric": metric, "change_pct": round(chg_f, 2), "severity": _severity(chg_f)})
		elif inc_thr is not None and chg_f >= inc_thr:
			res["positives"].append({"metric": metric, "change_pct": round(chg_f, 2), "severity": _positive_severity(chg_f)})
	return res


def _health_score(df: pl.DataFrame) -> int:
	if df.height < 2:
		return 50
	df = df.sort(by="Date")
	last2 = df.tail(2)
	score = 50.0
	weights = {
		"Total revenue": 0.5,
		"Total fill rate": 0.2,
		"Total CTR": 0.2,
		"Total code served count": 0.1,
	}
	for metric, w in weights.items():
		if metric in df.columns:
			chg = last2.with_columns(_pct_change_expr(metric).alias("__chg__"))["__chg__"].to_list()[-1]
			if chg is not None:
				chg_c = max(min(float(chg), 50.0), -50.0)
				score += chg_c * w / 5.0
	return int(max(min(score, 100.0), 1.0))


def _recommendations(unit: str, summary: Dict[str, Any]) -> List[str]:
	recs: List[str] = []
	for alert in summary["alerts"]:
		metric = alert["metric"]
		chg = alert["change_pct"]
		if metric == "Total revenue":
			recs.append(f"Increase floor prices or demand sources for {unit} - revenue declined {abs(chg)}%")
		elif metric == "Total fill rate":
			recs.append(f"Review ad placements for {unit} - fill rate degrading")
		elif metric == "Total CTR":
			recs.append(f"Investigate inventory quality for {unit} - CTR dropped {abs(chg)}%")
		elif metric == "Total code served count":
			recs.append(f"Check traffic routing for {unit} - impressions down {abs(chg)}%")
		elif metric == "Unfilled impressions":
			recs.append(f"Reduce floor or add bidders for {unit} - unfilled spiked {abs(chg)}%")
	return recs


def _aggregate_kpis(df: pl.DataFrame) -> Dict[str, Any]:
	latest_date = df.select(pl.max("Date")).item()
	prev_date = df.filter(pl.col("Date") < latest_date).select(pl.max("Date")).item() if latest_date is not None else None
	current = df.filter(pl.col("Date") == latest_date)
	previous = df.filter(pl.col("Date") == prev_date) if prev_date is not None else pl.DataFrame()
	agg: Dict[str, Any] = {
		"date_current": str(latest_date) if latest_date else None,
		"date_previous": str(prev_date) if prev_date else None,
		"metrics": {}
	}
	metrics = ["Total revenue", "Total fill rate", "Total CTR", "Total code served count", "Unfilled impressions"]
	for m in metrics:
		if m in df.columns:
			curr_val = current.select(pl.sum(m)).item() if current.height > 0 else None
			prev_val = previous.select(pl.sum(m)).item() if previous.height > 0 else None
			chg = None
			if prev_val not in (None, 0):
				chg = ((curr_val - prev_val) / prev_val) * 100.0 if curr_val is not None else None
			agg["metrics"][m] = {
				"current": float(curr_val) if curr_val is not None else None,
				"previous": float(prev_val) if prev_val is not None else None,
				"change_pct": round(float(chg), 2) if chg is not None else None,
			}
	return agg


def parse_csv(path: str) -> pl.DataFrame:
	# Read file with Polars; handle large files efficiently
	df = pl.read_csv(path, try_parse_dates=True, ignore_errors=True)
	df = _normalize_columns(df)
	df = _coerce_types(df)
	df = _compute_derived(df)
	return df


def analyze_files(file_paths: List[str]) -> Dict[str, Any]:
	frames = [parse_csv(p) for p in file_paths]
	df = pl.concat(frames, how="vertical", rechunk=True) if frames else pl.DataFrame()
	if df.is_empty():
		return {"error": "No data parsed"}
	if not {"Date", "Ad unit"}.issubset(set(df.columns)):
		return {"error": "Missing required columns after parsing"}
	# Drop invalid rows
	df = df.drop_nulls(["Date", "Ad unit"]) 
	# Per-unit summaries
	unit_results: List[Dict[str, Any]] = []
	all_alerts: List[Dict[str, Any]] = []
	all_positives: List[Dict[str, Any]] = []
	for unit, unit_df in df.group_by("Ad unit", maintain_order=True):
		summary = _summarize_changes(unit_df)
		unit_score = _health_score(unit_df)
		recs = _recommendations(unit, summary)
		unit_result = {
			"ad_unit": unit,
			"health_score": unit_score,
			"alerts": summary["alerts"],
			"positives": summary["positives"],
			"recommendations": recs,
		}
		unit_results.append(unit_result)
		for a in summary["alerts"]:
			all_alerts.append({**a, "ad_unit": unit})
		for p in summary["positives"]:
			all_positives.append({**p, "ad_unit": unit})

	# Executive summary
	agg = _aggregate_kpis(df)
	overall_health = _health_score(df)

	# Top gainers/losers by revenue change (last two days per unit)
	changes: List[Dict[str, Any]] = []
	if "Total revenue" in df.columns:
		for unit, unit_df in df.group_by("Ad unit", maintain_order=True):
			u = unit_df.sort(by="Date")
			if u.height < 2:
				continue
			chg = u.with_columns(_pct_change_expr("Total revenue").alias("__chg__"))["__chg__"].to_list()[-1]
			if chg is not None:
				changes.append({"ad_unit": unit, "revenue_change_pct": round(float(chg), 2)})
		top_losers = sorted(changes, key=lambda x: x["revenue_change_pct"])[:5]
		top_gainers = sorted(changes, key=lambda x: x["revenue_change_pct"], reverse=True)[:5]
	else:
		top_losers = []
		top_gainers = []

	return {
		"executive": {
			"overall_health": overall_health,
			"top_gainers": top_gainers,
			"top_losers": top_losers,
			"kpis": agg,
		},
		"units": unit_results,
		"alerts": sorted(all_alerts, key=lambda x: x["change_pct"]),
		"positives": sorted(all_positives, key=lambda x: -x["change_pct"]),
	}