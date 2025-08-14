import io
import json
from typing import Dict, Optional

import altair as alt
import pandas as pd
import streamlit as st

from app.schema import REQUIRED_FIELDS, OPTIONAL_FIELDS
from app.analysis import (
	Alert,
	prepare_dataframe,
	analyze_changes,
	detect_time_series_anomalies,
	compute_health_score,
	forecast_revenue,
	top_gainers_losers,
	generate_recommendations,
)

st.set_page_config(page_title="Ad Performance Analysis", layout="wide")

DEFAULT_ALERT_CONFIG: Dict = {
	"alert_thresholds": {
		"revenue_drop_critical": -30,
		"revenue_drop_high": -20,
		"revenue_drop_medium": -10,
		"fill_rate_drop_critical": -15,
		"fill_rate_drop_high": -10,
		"ctr_drop_critical": -25,
		"ctr_drop_high": -15,
		"impression_drop_critical": -40,
		"impression_drop_high": -25,
	},
	"notification_settings": {
		"email_alerts": True,
		"dashboard_notifications": True,
		"slack_integration": False,
	},
}


def sidebar_config() -> Dict:
	st.sidebar.header("Upload & Settings")
	uploaded = st.sidebar.file_uploader(
		"Upload Google Ad Manager CSV", type=["csv"], accept_multiple_files=False
	)
	st.sidebar.markdown("Required columns: " + ", ".join(REQUIRED_FIELDS))
	with st.sidebar.expander("Alert thresholds"):
		rev_medium = st.slider("Revenue drop (Medium %)", -50, -1, -10, 1)
		rev_high = st.slider("Revenue drop (High %)", -60, rev_medium - 1, -20, 1)
		rev_crit = st.slider("Revenue drop (Critical %)", -90, rev_high - 1, -30, 1)
		fr_high = st.slider("Fill rate drop (High %)", -50, -1, -10, 1)
		fr_crit = st.slider("Fill rate drop (Critical %)", -80, fr_high - 1, -15, 1)
		ctr_high = st.slider("CTR drop (High %)", -60, -1, -15, 1)
		ctr_crit = st.slider("CTR drop (Critical %)", -90, ctr_high - 1, -25, 1)
		imp_high = st.slider("Impression drop (High %)", -80, -1, -25, 1)
		imp_crit = st.slider("Impression drop (Critical %)", -95, imp_high - 1, -40, 1)

	config = DEFAULT_ALERT_CONFIG.copy()
	config["alert_thresholds"]["revenue_drop_medium"] = rev_medium
	config["alert_thresholds"]["revenue_drop_high"] = rev_high
	config["alert_thresholds"]["revenue_drop_critical"] = rev_crit
	config["alert_thresholds"]["fill_rate_drop_high"] = fr_high
	config["alert_thresholds"]["fill_rate_drop_critical"] = fr_crit
	config["alert_thresholds"]["ctr_drop_high"] = ctr_high
	config["alert_thresholds"]["ctr_drop_critical"] = ctr_crit
	config["alert_thresholds"]["impression_drop_high"] = imp_high
	config["alert_thresholds"]["impression_drop_critical"] = imp_crit
	return {"file": uploaded, "config": config}


def render_executive_summary(df: pd.DataFrame, colmap: Dict[str, Optional[str]], alerts: Dict[str, list]):
	ad_col = colmap.get("ad_unit")
	date_col = colmap.get("date")
	rev_col = colmap.get("total_revenue")
	fill_col = colmap.get("fill_rate")
	ctr_col = colmap.get("ctr")
	impr_col = colmap.get("impressions")
	latest_date = pd.to_datetime(df[date_col]).max() if date_col else None
	latest_df = df[df[date_col] == latest_date] if latest_date is not None else df
	# KPIs
	revenue = latest_df[rev_col].sum() if rev_col in latest_df.columns else None
	fill_rate = latest_df[fill_col].mean() if fill_col in latest_df.columns else None
	ctr = latest_df[ctr_col].mean() if ctr_col in latest_df.columns else None
	impressions = latest_df[impr_col].sum() if impr_col in latest_df.columns else None

	# Health score
	sev_counts = {"Critical": 0, "High": 0, "Medium": 0}
	for a in alerts.get("drops", []):
		if a.severity in sev_counts:
			sev_counts[a.severity] += 1
	health = compute_health_score(sev_counts["Critical"], sev_counts["High"], sev_counts["Medium"], total_units=len(df[ad_col].unique()) if ad_col else 1)

	c1, c2, c3, c4, c5 = st.columns(5)
	c1.metric("Health score", value=health)
	if revenue is not None:
		c2.metric("Revenue (latest)", f"${revenue:,.2f}")
	if impressions is not None:
		c3.metric("Impressions (latest)", f"{int(impressions):,}")
	if fill_rate is not None:
		c4.metric("Fill rate (avg)", f"{fill_rate * 100.0:.2f}%")
	if ctr is not None:
		c5.metric("CTR (avg)", f"{ctr * 100.0:.2f}%")


def render_time_series(df: pd.DataFrame, colmap: Dict[str, Optional[str]]):
	date_col = colmap.get("date")
	rev_col = colmap.get("total_revenue")
	impr_col = colmap.get("impressions")
	if not date_col:
		return
	agg = df.groupby(date_col).agg({rev_col: "sum", impr_col: "sum"}).reset_index()
	agg = agg.rename(columns={rev_col: "Revenue", impr_col: "Impressions"})
	line = alt.Chart(agg).mark_line().encode(
		x=alt.X(f"{date_col}:T", title="Date"),
		y=alt.Y("Revenue:Q", title="Revenue"),
		tooltip=[date_col, "Revenue", "Impressions"],
	).properties(height=300)
	bar = alt.Chart(agg).mark_bar(opacity=0.3, color="#999").encode(
		x=alt.X(f"{date_col}:T"), y=alt.Y("Impressions:Q", axis=alt.Axis(titleColor="#666"))
	)
	st.altair_chart(alt.layer(bar, line).resolve_scale(y="independent"), use_container_width=True)


def render_gainers_losers(df: pd.DataFrame, colmap: Dict[str, Optional[str]]):
	gainers, losers = top_gainers_losers(df, colmap)
	c1, c2 = st.columns(2)
	with c1:
		st.subheader("Top 5 revenue gainers")
		st.dataframe(gainers)
	with c2:
		st.subheader("Top 5 revenue losers")
		st.dataframe(losers)


def alerts_to_dataframe(alerts: Dict[str, list]) -> pd.DataFrame:
	rows = []
	for kind, arr in alerts.items():
		for a in arr:
			rows.append({
				"type": kind,
				"ad_unit": a.ad_unit,
				"metric": a.metric,
				"change_pct": a.change_pct,
				"change_abs": a.change_abs,
				"severity": a.severity,
				"date": a.date,
			})
	return pd.DataFrame(rows)


def main():
	state = sidebar_config()
	uploaded = state["file"]
	config = state["config"]
	st.title("Ad Performance Analysis System")

	if not uploaded:
		st.info("Upload a Google Ad Manager CSV to begin.")
		st.stop()

	# Load CSV efficiently
	try:
		raw_df = pd.read_csv(uploaded)
	except Exception as e:
		st.error(f"Failed to read CSV: {e}")
		st.stop()

	df, colmap, missing = prepare_dataframe(raw_df)
	if missing:
		st.warning("Missing required fields: " + ", ".join(missing))

	# Filter by date range
	date_col = colmap.get("date")
	if date_col:
		mind, maxd = pd.to_datetime(df[date_col]).min(), pd.to_datetime(df[date_col]).max()
		start, end = st.slider("Date range", value=(mind, maxd), min_value=mind, max_value=maxd)
		df = df[(df[date_col] >= start) & (df[date_col] <= end)]

	# Analyses
	changes = analyze_changes(df, colmap, config)
	anoms = detect_time_series_anomalies(df, colmap)
	all_alerts = {"drops": changes.get("drops", []), "increases": changes.get("increases", []), "anomalies": anoms}

	# Executive summary
	render_executive_summary(df, colmap, all_alerts)
	st.divider()
	st.subheader("Alerts")
	alerts_df = alerts_to_dataframe(all_alerts)
	if not alerts_df.empty:
		st.dataframe(alerts_df.sort_values(["severity", "date"]))
	else:
		st.success("No alerts detected in the selected period.")

	# Visuals
	st.divider()
	st.subheader("Key Trends")
	render_time_series(df, colmap)
	st.divider()
	render_gainers_losers(df, colmap)

	# Forecast
	st.divider()
	st.subheader("Revenue Forecast (7 days)")
	fcast = forecast_revenue(df, colmap, periods=7)
	if fcast is not None:
		st.dataframe(fcast)
		chart = alt.Chart(fcast).mark_line(color="#2a7").encode(x=alt.X(f"{colmap.get('date')}:T"), y=alt.Y("forecast_revenue:Q"))
		st.altair_chart(chart, use_container_width=True)
	else:
		st.info("Not enough history to produce a forecast.")

	# Recommendations
	st.divider()
	st.subheader("Recommendations")
	recs = generate_recommendations(df, colmap, changes)
	if recs:
		for i, r in enumerate(recs, start=1):
			st.write(f"{i}. {r}")
	else:
		st.info("No specific recommendations at this time.")

	# Downloads
	st.divider()
	st.subheader("Export")
	alerts_csv = alerts_df.to_csv(index=False).encode("utf-8") if not alerts_df.empty else b""
	st.download_button("Download alerts CSV", data=alerts_csv, file_name="alerts.csv", mime="text/csv", disabled=alerts_csv == b"")
	# Excel export with key tabs
	if not alerts_df.empty:
		buffer = io.BytesIO()
		with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
			alerts_df.to_excel(writer, index=False, sheet_name="Alerts")
			# Summary metrics
			staged = df.copy()
			staged.to_excel(writer, index=False, sheet_name="Data")
		buffer.seek(0)
		st.download_button("Download Excel report", data=buffer, file_name="analysis_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

	st.sidebar.download_button("Download config JSON", data=json.dumps(config, indent=2), file_name="alert_config.json")


if __name__ == "__main__":
	main()