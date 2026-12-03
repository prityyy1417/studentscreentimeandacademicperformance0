import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Student Analytics Dashboard", layout="wide")

st.title("393 Student Screen Time & Academic Performance Dashboard")
st.markdown("An interactive web app analyzing how sleep, screen time, and study habits relate to CGPA.")

# Load cleaned data relative to the repository path
@st.cache_data
def load_data():
    return pd.read_csv("cleaned_student_screen_time_dataset.csv")

try:
    df_clean = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.warning("4A1 Please make sure 'cleaned_student_screen_time_dataset.csv' has been uploaded directly into the same GitHub repository directory as this app.py file.")
    st.stop()

# Sidebar Controls
st.sidebar.header("Dashboard Controls")
group_by = st.sidebar.selectbox(
    "Group By (Categorical Filter)",
    options=["gender", "year_of_study", "major_category", "residence_type", "chronotype", "primary_device"]
)

metric = st.sidebar.selectbox(
    "Numeric Metric to Analyze",
    options=["daily_screen_time_hours", "avg_sleep_hours_weekday", "sleep_quality_score", "weekly_study_hours", "class_attendance_percent", "cgpa"]
)

# SECTION 1: UNIQUE HIGH-DIMENSIONAL VISUALIZATIONS
st.markdown("--- ")
st.header("✨ Unique Analytical Visualizations")
col_v1, col_v2 = st.columns(2)

with col_v1:
    st.subheader("△ 1. Ternary Activity Balance Plot")
    st.markdown("See how students balance **Study %, Sleep %, and Screen Time %** of their active week. Larger markers denote higher **CGPAs**.")
    
    # Calculate relative percentages
    total_activities = df_clean['weekly_study_hours'] + (df_clean['avg_sleep_hours_weekday'] * 7) + (df_clean['daily_screen_time_hours'] * 7)
    df_ternary = df_clean.copy()
    df_ternary['Study %'] = (df_clean['weekly_study_hours'] / total_activities) * 100
    df_ternary['Sleep %'] = ((df_clean['avg_sleep_hours_weekday'] * 7) / total_activities) * 100
    df_ternary['Screen Time %'] = ((df_clean['daily_screen_time_hours'] * 7) / total_activities) * 100

    fig_ternary = px.scatter_ternary(
        df_ternary,
        a="Study %",
        b="Sleep %",
        c="Screen Time %",
        color=group_by,
        size="cgpa",
        template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    st.plotly_chart(fig_ternary, use_container_width=True)

with col_v2:
    st.subheader("🕸️ 2. Polar Profile Radar Chart")
    st.markdown("A comparison footprint showing normalized averages of lifestyle attributes across different student categories.")
    
    features = ['sleep_quality_score', 'energy_level', 'class_attendance_percent', 'weekly_study_hours', 'daily_screen_time_hours']
    df_radar = df_clean.copy()
    for col in features:
        min_val = df_radar[col].min()
        max_val = df_radar[col].max()
        df_radar[col] = ((df_radar[col] - min_val) / (max_val - min_val)) * 10

    grouped = df_radar.groupby(group_by)[features].mean().reset_index()
    
    fig_radar = go.Figure()
    for i, row in grouped.iterrows():
        fig_radar.add_trace(go.Scatterpolar(
            r=[row[f] for f in features] + [row[features[0]]], 
            theta=features + [features[0]],
            fill='toself',
            name=str(row[group_by])
        ))
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        showlegend=True,
        template="plotly_white"
    )
    st.plotly_chart(fig_radar, use_container_width=True)

# SECTION 2: 3D SPACE VISUALIZATION
st.markdown("--- ")
st.subheader("🌐 Interactive 3D Analysis: Sleep, Screen Time, and CGPA")
fig_3d = px.scatter_3d(
    df_clean,
    x="daily_screen_time_hours",
    y="sleep_quality_score",
    z="cgpa",
    color=group_by,
    size="weekly_study_hours",
    size_max=18,
    hover_data=["student_id", "weekly_study_hours", "class_attendance_percent"],
    labels={
        "daily_screen_time_hours": "Daily Screen Time (hrs)",
        "sleep_quality_score": "Sleep Quality Score",
        "cgpa": "CGPA"
    },
    template="plotly_dark",
    color_discrete_sequence=px.colors.qualitative.Safe
)
fig_3d.update_layout(margin=dict(r=0, l=0, b=0, t=30))
st.plotly_chart(fig_3d, use_container_width=True)

# SECTION 3: STANDARD EDA SEGMENTS
st.markdown("--- ")
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"{metric.replace('_', ' ').title()} Distributions")
    fig_box = px.box(
        df_clean,
        x=group_by,
        y=metric,
        color=group_by,
        title=f"{metric} by {group_by}",
        template="plotly_white"
    )
    st.plotly_chart(fig_box, use_container_width=True)

with col2:
    st.subheader("Screen Time vs CGPA Analysis")
    fig_scatter = px.scatter(
        df_clean,
        x="daily_screen_time_hours",
        y="cgpa",
        color=group_by,
        trendline="ols",
        title="Daily Screen Time vs CGPA",
        template="plotly_white"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

if st.checkbox("Show Cleaned Raw Dataset"):
    st.dataframe(df_clean)
