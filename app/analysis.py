from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import math
import numpy as np
import pandas as pd
from dateutil import parser as dateparser
from sklearn.ensemble import IsolationForest
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from app.schema import map_columns, validate_required_columns


@dataclass
class Alert:
	ad_unit: str
	metric: str
	change_pct: float
	change_abs: float
	severity: str
	date: Optional[pd.Timestamp] = None

def parse_numeric(value) -> Optional[float]:
	if value is None or (isinstance(value, float) and math.isnan(value)):
		return None
	if isinstance(value, (int, float)):
		return float(value)
	text = str(value).strip()
	if text == "" or text.lower() in {"na", "n/a", "none", "null", "-"}:
		return None
	# remove currency symbols and commas
	text = text.replace(",", "")
	for sym in ["US$", "$", "€", "£", "₹"]:
		text = text.replace(sym, "")
	# remove percent sign
	is_percent = False
	if text.endswith("%"):
		is_percent = True
		text = text[:-1]
	try:
		val = float(text)
		return val / 100.0 if is_percent else val
	except ValueError:
		return None


def coerce_columns(df: pd.DataFrame, colmap: Dict[str, Optional[str]]) -> pd.DataFrame:
	out = df.copy()
	# Date
	date_col = colmap.get("date")
	if date_col:
		out[date_col] = out[date_col].apply(lambda x: pd.to_datetime(x, errors="coerce"))
	# Numerics
	for logical in [
		"impressions",
		"unfilled_impressions",
		"total_revenue",
		"ctr",
		"ad_requests",
		"fill_rate",
		"cpm",
		"cpc",
		"viewability",
	]:
		col = colmap.get(logical)
		if col and col in out.columns:
			out[col] = out[col].apply(parse_numeric)
	return out


def derive_metrics(df: pd.DataFrame, colmap: Dict[str, Optional[str]]) -> pd.DataFrame:
	out = df.copy()
	ad_req = colmap.get("ad_requests")
	impr = colmap.get("impressions")
	rev = colmap.get("total_revenue")
	ctr = colmap.get("ctr")
	fill = colmap.get("fill_rate")
	cpm = colmap.get("cpm")
	# Derive fill rate if missing and requests available
	if (not fill or fill not in out.columns) and ad_req and impr and ad_req in out.columns and impr in out.columns:
		out["derived_fill_rate"] = np.where(
			out[ad_req].astype(float) > 0, out[impr].astype(float) / out[ad_req].astype(float), np.nan
		)
		colmap["fill_rate"] = "derived_fill_rate"
	# Derive CTR if missing: clicks / impressions; clicks rarely present; skip unless exists
	if (not ctr or ctr not in out.columns) and impr and "Clicks" in out.columns:
		out["derived_ctr"] = np.where(out[impr].astype(float) > 0, out["Clicks"].astype(float) / out[impr].astype(float), np.nan)
		colmap["ctr"] = "derived_ctr"
	# Derive CPM if missing
	if (not cpm or cpm not in out.columns) and rev and impr and rev in out.columns and impr in out.columns:
		out["derived_cpm"] = np.where(out[impr].astype(float) > 0, (out[rev].astype(float) / out[impr].astype(float)) * 1000.0, np.nan)
		colmap["cpm"] = "derived_cpm"
	return out


def percentage_change_series(values: pd.Series) -> pd.Series:
	return values.pct_change() * 100.0


def get_severity_level(change_pct: float, negative_is_bad: bool, thresholds: Dict[str, float]) -> Optional[str]:
	if change_pct is None or math.isnan(change_pct):
		return None
	val = change_pct if negative_is_bad else -change_pct  # normalize so bigger negative => worse
	if val <= thresholds.get("critical", -30):
		return "Critical"
	if val <= thresholds.get("high", -20):
		return "High"
	if val <= thresholds.get("medium", -10):
		return "Medium"
	if val <= thresholds.get("low", -5):
		return "Low"
	return None


def analyze_changes(df: pd.DataFrame, colmap: Dict[str, Optional[str]], alert_config: Dict) -> Dict[str, List[Alert]]:
	"""Compute day-over-day changes per ad unit and emit alerts for drops and increases."""
	results: Dict[str, List[Alert]] = {
		"drops": [],
		"increases": [],
	}

	ad_col = colmap.get("ad_unit")
	date_col = colmap.get("date")
	if not ad_col or not date_col:
		return results

	metrics = {
		"revenue": colmap.get("total_revenue"),
		"fill_rate": colmap.get("fill_rate"),
		"ctr": colmap.get("ctr"),
		"impressions": colmap.get("impressions"),
		"unfilled_impressions": colmap.get("unfilled_impressions"),
	}

	thresholds = alert_config.get("alert_thresholds", {})
	# Normalize thresholds
	drop_thresholds = {
		"critical": thresholds.get("revenue_drop_critical", -30),
		"high": thresholds.get("revenue_drop_high", -20),
		"medium": thresholds.get("revenue_drop_medium", -10),
		"low": -5,
	}

	increase_limits = {
		"revenue": 15,
		"fill_rate": 5,
		"ctr": 10,
	}

	for ad_unit, unit_df in df.groupby(ad_col):
		unit_df = unit_df.sort_values(date_col)
		for metric_key, metric_col in metrics.items():
			if not metric_col or metric_col not in unit_df.columns:
				continue
			chg_pct = percentage_change_series(unit_df[metric_col].astype(float))
			abs_chg = unit_df[metric_col].diff()
			for i in range(1, len(unit_df)):
				pct = float(chg_pct.iloc[i]) if not math.isnan(chg_pct.iloc[i]) else None
				absval = float(abs_chg.iloc[i]) if not math.isnan(abs_chg.iloc[i]) else None
				if pct is None:
					continue
				date_value = unit_df[date_col].iloc[i]
				# Drops
				neg_is_bad = metric_key in {"revenue", "fill_rate", "ctr", "impressions"}
				sev = get_severity_level(pct, negative_is_bad=neg_is_bad, thresholds=drop_thresholds)
				if sev:
					results["drops"].append(Alert(ad_unit=ad_unit, metric=metric_key, change_pct=pct, change_abs=absval or 0.0, severity=sev, date=date_value))
				# Increases
				inc_limit = increase_limits.get(metric_key)
				if inc_limit is not None and pct >= inc_limit:
					results["increases"].append(Alert(ad_unit=ad_unit, metric=metric_key, change_pct=pct, change_abs=absval or 0.0, severity="Positive", date=date_value))
	return results


def detect_time_series_anomalies(df: pd.DataFrame, colmap: Dict[str, Optional[str]]) -> List[Alert]:
	ad_col = colmap.get("ad_unit")
	date_col = colmap.get("date")
	impr = colmap.get("impressions")
	unfilled = colmap.get("unfilled_impressions")
	alerts: List[Alert] = []
	if not ad_col or not date_col or not impr:
		return alerts
	for ad_unit, unit_df in df.groupby(ad_col):
		unit_df = unit_df.sort_values(date_col)
		for metric_key, metric_col in {"impressions": impr, "unfilled_impressions": unfilled}.items():
			if not metric_col or metric_col not in unit_df.columns:
				continue
			values = unit_df[metric_col].astype(float).values.reshape(-1, 1)
			if len(values) < 7:
				continue
			model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
			labels = model.fit_predict(values)
			for idx, label in enumerate(labels):
				if label == -1:
					current = float(values[idx][0])
					prev = float(values[idx - 1][0]) if idx > 0 else current
					pct = ((current - prev) / prev * 100.0) if prev != 0 else 0.0
					alerts.append(Alert(ad_unit=ad_unit, metric=f"anomaly_{metric_key}", change_pct=pct, change_abs=current - prev, severity="Anomaly", date=unit_df[date_col].iloc[idx]))
	return alerts


def compute_health_score(num_critical: int, num_high: int, num_medium: int, total_units: int) -> int:
	# Start from 100 and penalize by alert counts scaled by total units
	if total_units <= 0:
		return 100
	score = 100
	score -= min(60, int(40 * num_critical / max(1, total_units)))
	score -= min(25, int(20 * num_high / max(1, total_units)))
	score -= min(15, int(10 * num_medium / max(1, total_units)))
	return max(1, min(100, score))


def forecast_revenue(df: pd.DataFrame, colmap: Dict[str, Optional[str]], periods: int = 7) -> Optional[pd.DataFrame]:
	date_col = colmap.get("date")
	rev_col = colmap.get("total_revenue")
	if not date_col or not rev_col:
		return None
	series = (
		df[[date_col, rev_col]]
		.dropna()
		.groupby(date_col)[rev_col]
		.sum()
		.asfreq("D")
		.fillna(0.0)
	)
	if len(series) < 10:
		return None
	try:
		model = ExponentialSmoothing(series, trend="add", seasonal=None, initialization_method="estimated")
		fit = model.fit(optimized=True)
		fcast = fit.forecast(periods)
		return fcast.reset_index().rename(columns={"index": date_col, 0: "forecast_revenue"})
	except Exception:
		return None


def top_gainers_losers(df: pd.DataFrame, colmap: Dict[str, Optional[str]], metric: str = "total_revenue", window: int = 1) -> Tuple[pd.DataFrame, pd.DataFrame]:
	ad_col = colmap.get("ad_unit")
	date_col = colmap.get("date")
	metric_col = colmap.get(metric)
	if not ad_col or not date_col or not metric_col:
		return pd.DataFrame(), pd.DataFrame()
	latest_date = pd.to_datetime(df[date_col]).max()
	prev_date = latest_date - pd.Timedelta(days=window)
	curr = df[df[date_col] == latest_date].groupby(ad_col)[metric_col].sum()
	prev = df[df[date_col] == prev_date].groupby(ad_col)[metric_col].sum()
	joined = pd.DataFrame({"current": curr, "previous": prev}).fillna(0.0)
	joined["delta"] = joined["current"] - joined["previous"]
	joined["pct_change"] = np.where(joined["previous"] != 0, (joined["delta"] / joined["previous"]) * 100.0, np.nan)
	joined = joined.sort_values("delta", ascending=False)
	gainers = joined.head(5).reset_index().rename(columns={ad_col: "ad_unit"})
	losers = joined.tail(5).reset_index().rename(columns={ad_col: "ad_unit"})
	return gainers, losers


def generate_recommendations(df: pd.DataFrame, colmap: Dict[str, Optional[str]], alerts: Dict[str, List[Alert]]) -> List[str]:
	recs: List[str] = []
	# Example rules
	# 1. If CTR dropped > 30%
	for alert in alerts.get("drops", []):
		if alert.metric == "ctr" and alert.change_pct <= -30:
			recs.append(f"Investigate inventory quality for [{alert.ad_unit}] - CTR dropped {abs(alert.change_pct):.1f}%")
		if alert.metric == "fill_rate" and alert.change_pct <= -15:
			recs.append(f"Review ad placements for [{alert.ad_unit}] - fill rate declining")
		if alert.metric == "revenue" and alert.change_pct <= -25:
			recs.append(f"Audit demand partners for [{alert.ad_unit}] - revenue down {abs(alert.change_pct):.1f}%")
	# 2. Scale winners by CPM
	cpm_col = colmap.get("cpm")
	rev_col = colmap.get("total_revenue")
	ad_col = colmap.get("ad_unit")
	date_col = colmap.get("date")
	if cpm_col and rev_col and ad_col and date_col and cpm_col in df.columns:
		latest = df.sort_values(date_col).groupby(ad_col).tail(1)
		median_cpm = latest[cpm_col].median()
		for _, row in latest.iterrows():
			if pd.notna(row[cpm_col]) and row[cpm_col] >= 1.45 * median_cpm and row[rev_col] >= latest[rev_col].median():
				recs.append(f"Scale successful strategy from [{row[ad_col]}] - CPM {row[cpm_col]:.2f} well above median")
	return recs


def prepare_dataframe(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Optional[str]], List[str]]:
	colmap = map_columns(list(raw_df.columns))
	missing = validate_required_columns(colmap)
	df = coerce_columns(raw_df, colmap)
	df = derive_metrics(df, colmap)
	return df, colmap, missing