import streamlit as st
import json
import os
import pandas as pd
import altair as alt
import datetime
import numpy as np
from agents.observer_agent import ObserverAgent
from agents.profiler_agent import ProfilerAgent
from agents.guardian_agent import GuardianAgent
from agents.liaison_agent import LiaisonAgent
from utils.data_generator import generate_synthetic_data

st.set_page_config(page_title="Digital Elder Safety Guardian", layout="wide", page_icon="🛡️")

# --- CSS FOR CAREGIVING DASHBOARD LOOK ---
st.markdown("""
<style>
    .main {
        background-color: #f9fbfd;
    }
    .stApp {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    h1, h2, h3 {
        color: #2c3e50;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        text-align: center;
    }
    .privacy-badge {
        background-color: #e9ecef;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #6c757d;
        font-size: 0.85rem;
        color: #495057;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

DATA_PATH = "activity_data.json"

if not os.path.exists(DATA_PATH):
    generate_synthetic_data(DATA_PATH)

with open(DATA_PATH, "r") as f:
    all_data = json.load(f)

# --- 4. REVIEW PERIOD (SIDEBAR) ---
st.sidebar.title("Review Period")
st.sidebar.markdown("Simulate scenarios or review past data.")

# Preset Buttons (Simulate Scenarios)
if st.sidebar.button("Simulate Normal Day"):
    st.session_state['day_index'] = 5 
if st.sidebar.button("Simulate Late Start"):
    st.session_state['day_index'] = 28 
if st.sidebar.button("Simulate Silent Day"):
    st.session_state['day_index'] = 29 

# Initialize session state if not present
if 'day_index' not in st.session_state:
    st.session_state['day_index'] = 30

# Dropdown Selector for Time Context
view_option = st.sidebar.radio(
    "View Report For:",
    ["Today", "Yesterday", "Last 30 Days (Learning Window)"]
)

if view_option == "Yesterday":
    selected_day = max(1, st.session_state['day_index'] - 1)
else:
    # For "Today" and "Last 30 Days", we use the current day for the single-day view
    selected_day = st.session_state['day_index']

# --- 4. PRIVACY & ETHICS BADGE (SIDEBAR) ---
st.sidebar.markdown("""
    <div class="privacy-badge">
        <strong>🔒 Privacy Mode Active</strong><br>
        Only activity metadata patterns are analysed. No audio, video, message content, or personal identifiers are accessed.
    </div>
""", unsafe_allow_html=True)

# --- DATA PREP ---
current_day_key = str(selected_day)
current_data = all_data.get(current_day_key, [])
history_data = [all_data.get(str(d), []) for d in range(1, selected_day)]

# Generate Fake Dates for "Realism"
real_today = datetime.date.today()
date_map = {}
for d in range(1, 31):
    delta = selected_day - d
    date_val = real_today - datetime.timedelta(days=delta)
    date_map[d] = date_val

# --- AGENT EXECUTION ---
# 1. Observer
observer = ObserverAgent()
daily_summary = observer.run(current_data, day_id=str(selected_day))

# 2. Profiler
profiler = ProfilerAgent()
profile = profiler.run(history_data)

# 3. Guardian
guardian = GuardianAgent()
risk_assessment = guardian.run(daily_summary, profile)

# 4. Liaison
liaison = LiaisonAgent()
family_msg = liaison.run(risk_assessment)

# Extract values for UI
risk = risk_assessment.level
obs_count = daily_summary.activity_count
obs_start = daily_summary.start_time
prof_count = profile.avg_activity
prof_start_minutes = profile.avg_start_minutes
prof_start = (datetime.datetime.min + datetime.timedelta(minutes=int(prof_start_minutes))).time() if prof_start_minutes else None
z_score = risk_assessment.activity_z
z_score_start = risk_assessment.start_time_z
std_dev = profile.std_activity
causal_explanation = risk_assessment.causal_explanation

# --- 1. TOP ZONE — REASSURANCE BANNER ---
if risk == "Low":
    st.success(f"**Status: Normal Routine.** Mum is active and following her usual patterns.")
elif risk == "Medium":
    st.warning(f"**Status: Behavioural Deviation Detected (Statistically Significant).** Mum started the day later than usual.")
else: # High
    st.error(f"**Status: Check-in Suggested.** Unusual silence detected today.")

# Decision Summary / Causal Explanation
st.markdown(f"**Decision Summary:** {causal_explanation.replace('Why: ', '')}")

# --- 3. IMPROVED METRICS FOR HUMAN UNDERSTANDING ---
# Adjust title based on selection
display_title = "Today vs Learned Routine"
if view_option == "Yesterday":
    display_title = "Yesterday vs Learned Routine"
elif view_option == "Last 30 Days (Learning Window)":
    display_title = "Last 30 Days Performance (Aggregated)"

st.subheader(display_title)

col_metrics, col_graph = st.columns([1, 2])

with col_metrics:
    # Activity Volume
    diff = obs_count - prof_count
    delta_str = f"{diff:+.0f} vs baseline" # Changed from 'avg' to 'baseline'
    
    st.metric(
        label="Activity Volume", # Changed label
        value=f"{obs_count} events", # Changed value format
        delta=delta_str
    )
    
    # Wake-up Time
    if obs_start and prof_start:
        obs_min = obs_start.hour * 60 + obs_start.minute
        prof_min = prof_start.hour * 60 + prof_start.minute
        time_diff = obs_min - prof_min
        delta_time = f"{time_diff:+.0f} min vs baseline"
        time_val = obs_start.strftime('%I:%M %p')
        delta_color = "inverse" if time_diff > 60 else "normal"
    else:
        time_val = "--:--"
        delta_time = "No data"
        delta_color = "off"

    st.metric(
        label="Wake-up Time",
        value=time_val,
        delta=delta_time,
        delta_color=delta_color
    )
    
    # Routine Consistency (Strictly Mapped from Risk)
    if risk == "Low":
        consistency = "High"
        consistency_desc = "Daytime rhythm stable"
    elif risk == "Medium":
        consistency = "Moderate"
        consistency_desc = "Minor deviation detected"
    else: # High
        consistency = "Low"
        consistency_desc = "Significant anomaly"
    
    st.metric("Routine Consistency", consistency)
    st.caption(f"{consistency_desc}")
    
    # Dynamic Z-Score Caption
    if obs_start:
        z_caption = f"Wake-up Time Z-Score: {z_score_start:+.2f}σ" # 2 decimal places
        if abs(z_score_start) > 2.0: z_caption += " (Significant Deviation)"
        elif abs(z_score_start) > 1.0: z_caption += " (Minor Deviation)"
        else: z_caption += " (Normal Range)"
        st.caption(z_caption)
    else:
        st.caption("No wake-up time to analyze.")

with col_graph:
    # Daily Trend Graph
    chart_data = []
    for d in range(1, 31):
        d_key = str(d)
        count = len(all_data.get(d_key, []))
        chart_data.append({
            "Date": date_map[d].strftime("%b %d"),
            "Activity": count,
            "Baseline": prof_count,
            "Lower": max(0, prof_count - std_dev),
            "Upper": prof_count + std_dev,
            "DayIndex": d
        })
    
    df = pd.DataFrame(chart_data)
    
    base = alt.Chart(df).encode(
        x=alt.X("Date:O", sort=None, title="Date"),
    )
    
    band = base.mark_area(opacity=0.2, color='gray').encode(
        y='Lower:Q',
        y2='Upper:Q'
    )
    
    baseline_line = base.mark_line(strokeDash=[5, 5], color='gray').encode(
        y='Baseline:Q'
    )
    
    line = base.mark_line(point=True, color='#007bff').encode(
        y=alt.Y('Activity:Q', title="Activity Events"),
        tooltip=['Date', 'Activity', 'Baseline']
    )
    
    today_point = base.transform_filter(alt.datum.Date == date_map[selected_day].strftime("%b %d")).mark_circle(size=150, color='red').encode(
        y='Activity:Q'
    )
    
    st.altair_chart((band + baseline_line + line + today_point).properties(height=250, title="Previous 30 Days (Learning Window)"), use_container_width=True)

# --- 1. HOURLY BREAKDOWN GRAPH ---
st.subheader(f"Hourly Routine Breakdown ({view_option} vs Learned Routine)")
st.caption("Hourly values are rounded for interpretability.")

# Calculate Hourly Data
def get_hourly_counts(data_list):
    hourly = {h: 0 for h in range(24)}
    for event in data_list:
        dt = datetime.datetime.strptime(event['timestamp'], "%Y-%m-%d %H:%M:%S")
        hourly[dt.hour] += 1
    return hourly

today_hourly = get_hourly_counts(current_data)

baseline_hourly_sum = {h: 0 for h in range(24)}
valid_history_days = 0
for day_events in history_data:
    if day_events:
        valid_history_days += 1
        day_counts = get_hourly_counts(day_events)
        for h in range(24):
            baseline_hourly_sum[h] += day_counts[h]

# Fix: Ensure integers for plotting
baseline_hourly_avg = {h: int(round(cnt / valid_history_days)) if valid_history_days > 0 else 0 for h, cnt in baseline_hourly_sum.items()}

hourly_chart_data = []
for h in range(24):
    hourly_chart_data.append({"Hour": h, "Value": int(today_hourly[h]), "Type": view_option})
    hourly_chart_data.append({"Hour": h, "Value": baseline_hourly_avg[h], "Type": "Learned Routine"})

df_hourly = pd.DataFrame(hourly_chart_data)

hourly_chart = alt.Chart(df_hourly).mark_bar(opacity=0.7).encode(
    x=alt.X('Hour:O', title="Hour of Day"),
    y=alt.Y('Value:Q', title="Events", axis=alt.Axis(format='d')), # Ensure integers on axis
    color=alt.Color('Type', scale=alt.Scale(domain=[view_option, 'Learned Routine'], range=['#007bff', '#adb5bd'])),
    tooltip=['Hour', 'Value', 'Type']
).properties(height=250)

st.altair_chart(hourly_chart, use_container_width=True)


# --- 2. CHAT-STYLE AGENT LOGS (EXPANDED BY DEFAULT) ---
with st.expander("🧠 View Agent Reasoning / Internal Monologue", expanded=True):
    
    # Observer
    with st.chat_message("Observer", avatar="👁️"):
        st.write("**Perception Layer**")
        for log in observer.logs:
            clean_log = log.replace(f"[{observer.name}]: ", "")
            st.write(clean_log)
            
    # Profiler
    with st.chat_message("Profiler", avatar="🧠"):
        st.write("**Memory & Learning Layer**")
        for log in profiler.logs:
            clean_log = log.replace(f"[{profiler.name}]: ", "")
            st.write(clean_log)
            
    # Guardian
    with st.chat_message("Guardian", avatar="🛡️"):
        st.write("**Reasoning & Safety Layer**")
        for log in guardian.logs:
            clean_log = log.replace(f"[{guardian.name}]: ", "")
            st.write(clean_log)
            
    # Liaison
    with st.chat_message("Liaison", avatar="💬"):
        st.write("**Communication Layer**")
        for log in liaison.logs:
            clean_log = log.replace(f"[{liaison.name}]: ", "")
            st.write(clean_log)

# --- FAMILY MESSAGE CARD ---
st.markdown("---")
st.subheader("Family Communication")
st.markdown(f"""
    <div style="
        border-left: 5px solid {'#28a745' if risk == 'Low' else '#ffc107' if risk == 'Medium' else '#dc3545'};
        background-color: white;
        padding: 20px;
        border-radius: 5px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    ">
        <h3 style="margin-top: 0; color: #333;">Message to Family</h3>
        <p style="font-size: 1.2rem; font-style: italic; color: #555;">"{family_msg}"</p>
    </div>
""", unsafe_allow_html=True)

# --- FOOTER ---
if st.button("Clear Personal Data (Simulation Reset)"):
    st.toast("Personal data simulation cleared from memory.", icon="🗑️")
