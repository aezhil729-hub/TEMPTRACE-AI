import os
import io
import json
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

st.set_page_config(page_title="TEMPTRACE AI", page_icon="🌡️", layout="wide")

st.markdown("""
<style>
    .main {background: #f7f9fc;}
    .hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#102a43,#176b87); color:white; margin-bottom:1rem;}
    .hero h1 {font-size:2.25rem; margin:0;}
    .hero p {font-size:1rem; opacity:.9; margin:.4rem 0 0 0;}
    .metric-card {background:white; padding:1rem; border-radius:14px; border:1px solid #e5eaf0;}
    .small-note {color:#52606d; font-size:.9rem;}
    div[data-testid="stMetric"] {background:white; padding:12px; border-radius:12px; border:1px solid #e5eaf0;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🌡️ TEMPTRACE AI</h1>
  <p>When cold-chain data disappears, intelligence investigates.</p>
  <p>Upload shipment records • detect monitoring gaps • assess exposure risk • generate an explainable report</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Investigation settings")
    lower = st.number_input("Minimum acceptable temperature (°C)", value=2.0, step=0.5)
    upper = st.number_input("Maximum acceptable temperature (°C)", value=8.0, step=0.5)
    gap_limit = st.number_input("Gap considered significant (minutes)", min_value=1, value=60, step=15)
    st.divider()
    st.caption("Typical vaccine cold-chain range is often 2–8°C, but always use the product-specific limits supplied by its manufacturer.")
    st.caption("TEMPTRACE is a decision-support prototype, not a substitute for qualified quality assurance.")

SAMPLE = pd.DataFrame({
    "timestamp": [
        "2026-12-20 08:00:00", "2026-12-20 08:15:00", "2026-12-20 08:30:00",
        "2026-12-20 08:45:00", "2026-12-20 11:45:00", "2026-12-20 12:00:00",
        "2026-12-20 12:15:00", "2026-12-20 12:30:00", "2026-12-20 12:45:00",
        "2026-12-20 13:00:00"
    ],
    "temperature_c": [4.2, 4.4, 4.7, 5.1, 7.4, 8.6, 8.2, 7.8, 6.9, 6.2],
    "location": ["Warehouse A"] * 4 + ["Transit"] * 6,
    "event_note": ["Normal reading", "Normal reading", "Normal reading", "Sensor stable",
                   "Sensor resumed", "Power interruption reported", "High temperature alert",
                   "Cooling restored", "Cooling restored", "Normalising"]
})

def normalise_columns(df):
    df = df.copy()
    lookup = {str(c).strip().lower(): c for c in df.columns}
    time_candidates = ["timestamp", "time", "datetime", "date"]
    temp_candidates = ["temperature_c", "temperature", "temp_c", "temp", "temperature (c)", "temp (c)"]
    time_col = next((lookup[x] for x in time_candidates if x in lookup), None)
    temp_col = next((lookup[x] for x in temp_candidates if x in lookup), None)
    if time_col is None or temp_col is None:
        raise ValueError("CSV must contain a timestamp column and a temperature column. Accepted names include timestamp/time and temperature_c/temp_c.")
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out[time_col], errors="coerce")
    out["temperature_c"] = pd.to_numeric(out[temp_col], errors="coerce")
    out = out.dropna(subset=["timestamp"]).sort_values("timestamp").drop_duplicates("timestamp")
    return out

def analyse(df, lower, upper, gap_limit):
    data = normalise_columns(df)
    if len(data) < 2:
        raise ValueError("Please provide at least two valid timestamp records.")
    data = data.reset_index(drop=True)
    data["minutes_from_previous"] = data["timestamp"].diff().dt.total_seconds().div(60)
    median_interval = data["minutes_from_previous"].dropna().median()
    if pd.isna(median_interval) or median_interval <= 0:
        median_interval = 15.0
    data["gap_minutes"] = data["minutes_from_previous"].apply(
        lambda x: max(0.0, float(x - median_interval)) if pd.notna(x) else 0.0
    )
    data["significant_gap"] = data["gap_minutes"] > gap_limit
    data["observed_status"] = np.where(
        data["temperature_c"].isna(), "Missing temperature",
        np.where((data["temperature_c"] < lower) | (data["temperature_c"] > upper), "Out of range", "Within range")
    )
    # Interpolate only to visualise a possible trend; never treat it as observed evidence.
    indexed = data.set_index("timestamp")
    full_index = pd.date_range(data["timestamp"].min(), data["timestamp"].max(), freq=f"{max(1, int(median_interval))}min")
    series = indexed["temperature_c"].reindex(indexed.index.union(full_index)).sort_index()
    interpolated = series.interpolate(method="time", limit_area="inside")
    data["estimated_temperature_at_record"] = data["temperature_c"]
    # Build explicit gaps between consecutive records.
    gaps = []
    for i in range(1, len(data)):
        prev = data.iloc[i-1]
        curr = data.iloc[i]
        extra = float(curr["minutes_from_previous"] - median_interval)
        if extra > gap_limit:
            gaps.append({
                "start": prev["timestamp"], "end": curr["timestamp"],
                "elapsed_minutes": float(curr["minutes_from_previous"]),
                "estimated_missing_minutes": max(0.0, extra),
                "before_temp": prev["temperature_c"],
                "after_temp": curr["temperature_c"],
                "location": curr.get("location", "Not supplied")
            })
    observed = data["temperature_c"].dropna()
    below = data[data["temperature_c"] < lower]
    above = data[data["temperature_c"] > upper]
    # A missing interval is uncertainty, not proof of a temperature excursion.
    if len(above) or len(below):
        risk = "HIGH"
    elif gaps:
        risk = "REVIEW REQUIRED"
    else:
        risk = "LOW (based on supplied readings)"
    return data, gaps, risk, float(observed.min()) if len(observed) else None, float(observed.max()) if len(observed) else None, median_interval, len(above), len(below)

def make_summary(data, gaps, risk, min_temp, max_temp, lower, upper, above_count, below_count):
    lines = [
        f"Overall assessment: {risk}",
        f"Records received: {len(data)}",
        f"Observed temperature range: {min_temp if min_temp is not None else 'N/A'}°C to {max_temp if max_temp is not None else 'N/A'}°C",
        f"Configured acceptable range: {lower}°C to {upper}°C",
        f"Observed readings above limit: {above_count}",
        f"Observed readings below limit: {below_count}",
        f"Significant monitoring gaps: {len(gaps)}",
    ]
    for idx, g in enumerate(gaps, 1):
        lines.append(f"Gap {idx}: {g['start']} to {g['end']} ({g['elapsed_minutes']:.0f} minutes between records; estimated unobserved interval {g['estimated_missing_minutes']:.0f} minutes).")
    lines.append("Important: interpolated values are estimates only and do not prove the actual temperature during a gap.")
    return "\n".join(lines)

def nebius_report(summary, model):
    key = os.getenv("NEBIUS_API_KEY")
    if not key:
        return None, "NEBIUS_API_KEY is not configured. Showing the rule-based investigation summary."
    client = OpenAI(
        base_url=os.getenv("NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1/"),
        api_key=key,
        timeout=45.0
    )
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        max_tokens=900,
        messages=[
            {"role": "system", "content": (
                "You are TEMPTRACE AI, a cautious cold-chain evidence analyst. "
                "Use only the supplied facts. Never invent sensor readings or claim that interpolated values are actual measurements. "
                "Separate observed facts, possible explanations, uncertainties, and recommended human checks. "
                "Do not declare medicines safe or unsafe; recommend review by a qualified quality-assurance professional."
            )},
            {"role": "user", "content": "Create a concise, structured investigation report from these records:\n\n" + summary}
        ]
    )
    return response.choices[0].message.content, "Report generated with Nebius Token Factory."

st.sidebar.markdown("---")
st.sidebar.subheader("Nebius AI")
model = st.sidebar.text_input("Token Factory model ID", value=os.getenv("NEBIUS_MODEL", "meta-llama/Meta-Llama-3.1-70B-Instruct"))
if os.getenv("NEBIUS_API_KEY"):
    st.sidebar.success("Nebius API key detected")
else:
    st.sidebar.info("Add NEBIUS_API_KEY to .env to enable AI reports.")

col_a, col_b = st.columns([1, 1])
with col_a:
    st.subheader("1. Add shipment evidence")
    uploaded = st.file_uploader("Upload CSV shipment temperature log", type=["csv"])
    if uploaded:
        try:
            raw_df = pd.read_csv(uploaded)
            st.success(f"Loaded {len(raw_df)} rows from uploaded CSV.")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")
            raw_df = SAMPLE.copy()
    else:
        raw_df = SAMPLE.copy()
        st.info("Sample shipment loaded. Upload your own CSV to investigate a different shipment.")
    with st.expander("Preview shipment records"):
        st.dataframe(raw_df, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇ Download sample CSV",
        SAMPLE.to_csv(index=False).encode("utf-8"),
        file_name="temptrace_sample_shipment.csv",
        mime="text/csv"
    )

with col_b:
    st.subheader("2. Run investigation")
    st.markdown("TEMPTRACE checks observed excursions and long gaps between consecutive sensor records.")
    run = st.button("🔍 Investigate shipment", type="primary", use_container_width=True)

if run or "analysis_result" not in st.session_state:
    try:
        result = analyse(raw_df, lower, upper, gap_limit)
        st.session_state["analysis_result"] = result
        st.session_state["analysis_source"] = raw_df.copy()
    except Exception as e:
        st.error(str(e))
        st.stop()

data, gaps, risk, min_temp, max_temp, median_interval, above_count, below_count = st.session_state["analysis_result"]

st.divider()
st.subheader("3. Investigation overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Risk assessment", risk)
m2.metric("Significant data gaps", len(gaps))
m3.metric("Readings above limit", above_count)
m4.metric("Readings below limit", below_count)

if risk == "HIGH":
    st.error("Observed temperature readings exceed the configured acceptable range. Human quality review is recommended.")
elif risk == "REVIEW REQUIRED":
    st.warning("Monitoring gaps were detected. Actual conditions during these intervals are unknown; review supporting evidence.")
else:
    st.success("No out-of-range values or significant gaps were found in the supplied records. This is not a product-release decision.")

chart = go.Figure()
chart.add_trace(go.Scatter(
    x=data["timestamp"], y=data["temperature_c"], mode="lines+markers",
    name="Observed temperature", connectgaps=False,
    hovertemplate="%{x}<br>Observed: %{y}°C<extra></extra>"
))
chart.add_hrect(y0=lower, y1=upper, line_width=0, fillcolor="green", opacity=0.08,
                annotation_text="Configured acceptable range", annotation_position="top left")
chart.add_hline(y=upper, line_dash="dash", line_color="red", annotation_text=f"Upper limit {upper}°C")
chart.add_hline(y=lower, line_dash="dash", line_color="orange", annotation_text=f"Lower limit {lower}°C")
for g in gaps:
    chart.add_vrect(x0=g["start"], x1=g["end"], fillcolor="orange", opacity=0.13, line_width=0)
chart.update_layout(height=390, xaxis_title="Timestamp", yaxis_title="Temperature (°C)",
                    legend_orientation="h", margin=dict(l=10, r=10, t=45, b=10))
st.plotly_chart(chart, use_container_width=True)
st.caption("Orange shaded areas indicate long intervals between recorded samples. The chart does not infer actual temperatures inside those gaps.")

st.subheader("4. Missing-data investigation")
if gaps:
    gap_df = pd.DataFrame([{
        "Gap start": g["start"], "Next reading": g["end"],
        "Elapsed (min)": round(g["elapsed_minutes"], 1),
        "Estimated unobserved interval (min)": round(g["estimated_missing_minutes"], 1),
        "Temperature before (°C)": g["before_temp"],
        "Temperature after (°C)": g["after_temp"],
        "Location": g["location"]
    } for g in gaps])
    st.dataframe(gap_df, use_container_width=True, hide_index=True)
else:
    st.info("No significant monitoring gaps detected using the selected threshold.")

st.subheader("5. AI investigation report")
summary = make_summary(data, gaps, risk, min_temp, max_temp, lower, upper, above_count, below_count)
with st.expander("View evidence summary sent to AI"):
    st.text(summary)

if st.button("✨ Generate report with Nebius AI", use_container_width=True):
    with st.spinner("Analysing evidence with Nebius Token Factory..."):
        try:
            report, status = nebius_report(summary, model)
            st.session_state["ai_report"] = report
            st.session_state["ai_status"] = status
        except Exception as e:
            st.session_state["ai_report"] = None
            st.session_state["ai_status"] = f"Nebius request failed: {e}"

if st.session_state.get("ai_status"):
    if st.session_state.get("ai_report"):
        st.success(st.session_state["ai_status"])
        st.markdown(st.session_state["ai_report"])
    else:
        st.warning(st.session_state["ai_status"])
        st.markdown("**Rule-based investigation summary**")
        st.text(summary)
else:
    st.text(summary)

report_text = (
    "TEMPTRACE AI — COLD-CHAIN INVESTIGATION REPORT\n"
    + "=" * 48 + "\n\n"
    + f"Generated: {datetime.now().isoformat(timespec='minutes')}\n\n"
    + summary + "\n\n"
    + "Caution: This prototype provides decision support only. Missing data cannot establish actual exposure. "
      "A qualified quality-assurance professional must review original logger records, product specifications, "
      "calibration details, transport records, and applicable procedures before making product disposition decisions.\n"
)
st.download_button("⬇ Download investigation report (.txt)", report_text,
                   file_name="temptrace_investigation_report.txt", mime="text/plain")

st.divider()
st.caption("TEMPTRACE AI • Hackathon prototype • Missing data is uncertainty, not proof of safety.")
