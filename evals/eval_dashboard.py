import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import os

st.set_page_config(
    page_title="Agent Eval Dashboard",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 Multi-Agent vs Single-Agent Eval Dashboard")

RESULTS_PATH = os.path.join(os.path.dirname(__file__), "eval_results.json")

# ── Load Data ─────────────────────────────────────────────────────────────────
if not os.path.exists(RESULTS_PATH):
    st.warning("⚠️ No eval results found. Run `python eval_agents.py` first.")
    st.code("cd evals && python eval_agents.py")
    st.stop()

with open(RESULTS_PATH) as f:
    data = json.load(f)

df = pd.json_normalize(data)
df.columns = [c.replace("scores.", "") for c in df.columns]

SCORE_COLS = ["factual_accuracy", "content_depth", "naturalness",
              "location_specificity", "section_coverage", "overall"]

# ── Top Metrics ───────────────────────────────────────────────────────────────
st.markdown("## 📊 Overall Results")
multi_df = df[df.agent_type == "multi"]
single_df = df[df.agent_type == "single"]

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric(
        "Multi-Agent Avg Score",
        f"{multi_df['overall'].mean():.2f}/5",
        delta=f"{multi_df['overall'].mean() - single_df['overall'].mean():.2f} vs Single"
    )
with m2:
    st.metric(
        "Single-Agent Avg Score",
        f"{single_df['overall'].mean():.2f}/5"
    )
with m3:
    st.metric(
        "Multi-Agent Avg Latency",
        f"{multi_df['latency_seconds'].mean():.1f}s",
        delta=f"{multi_df['latency_seconds'].mean() - single_df['latency_seconds'].mean():.1f}s vs Single",
        delta_color="inverse"
    )
with m4:
    st.metric(
        "Single-Agent Avg Latency",
        f"{single_df['latency_seconds'].mean():.1f}s"
    )

st.markdown("---")

# ── Radar Chart ───────────────────────────────────────────────────────────────
st.markdown("## 🕸️ Quality Comparison — Radar Chart")

radar_metrics = ["factual_accuracy", "content_depth", "naturalness",
                 "location_specificity", "section_coverage"]

multi_avg = [multi_df[m].mean() for m in radar_metrics]
single_avg = [single_df[m].mean() for m in radar_metrics]

fig_radar = go.Figure()
fig_radar.add_trace(go.Scatterpolar(
    r=multi_avg + [multi_avg[0]],
    theta=radar_metrics + [radar_metrics[0]],
    fill="toself",
    name="Multi-Agent",
    line_color="#636EFA"
))
fig_radar.add_trace(go.Scatterpolar(
    r=single_avg + [single_avg[0]],
    theta=radar_metrics + [radar_metrics[0]],
    fill="toself",
    name="Single-Agent",
    line_color="#EF553B",
    opacity=0.7
))
fig_radar.update_layout(
    polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
    showlegend=True,
    height=450
)
st.plotly_chart(fig_radar, use_container_width=True)

# ── Bar Chart per Test Case ───────────────────────────────────────────────────
st.markdown("## 📍 Overall Score per Test Case")

fig_bar = px.bar(
    df,
    x="location",
    y="overall",
    color="agent_type",
    barmode="group",
    color_discrete_map={"multi": "#636EFA", "single": "#EF553B"},
    labels={"overall": "Overall Score (1-5)", "location": "Location", "agent_type": "Agent Type"},
    height=350
)
st.plotly_chart(fig_bar, use_container_width=True)

# ── Latency vs Quality ────────────────────────────────────────────────────────
st.markdown("## ⚡ Latency vs Quality Trade-off")

fig_scatter = px.scatter(
    df,
    x="latency_seconds",
    y="overall",
    color="agent_type",
    symbol="test_id",
    size_max=15,
    color_discrete_map={"multi": "#636EFA", "single": "#EF553B"},
    labels={
        "latency_seconds": "Latency (seconds)",
        "overall": "Overall Score (1-5)",
        "agent_type": "Agent Type"
    },
    hover_data=["location", "interests", "total_words"],
    height=350
)
fig_scatter.update_traces(marker=dict(size=14))
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Detailed Scores Table ─────────────────────────────────────────────────────
st.markdown("## 📋 Detailed Scores")

display_cols = ["test_id", "agent_type", "location", "latency_seconds",
                "total_words"] + SCORE_COLS
st.dataframe(
    df[display_cols].round(2).sort_values(["test_id", "agent_type"]),
    use_container_width=True,
    hide_index=True
)

# ── LLM Judge Reasoning ───────────────────────────────────────────────────────
st.markdown("## 🧠 LLM Judge Reasoning")
for _, row in df.iterrows():
    with st.expander(f"{row['agent_type'].upper()} | {row['location']} | Score: {row['overall']}/5"):
        st.markdown(row.get("reasoning", "No reasoning available"))

# ── Summary ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("## 🏆 Verdict")

multi_score = multi_df["overall"].mean()
single_score = single_df["overall"].mean()
multi_latency = multi_df["latency_seconds"].mean()
single_latency = single_df["latency_seconds"].mean()

c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.markdown("### 🤖 Multi-Agent")
        st.markdown(f"**Avg Quality Score:** {multi_score:.2f}/5")
        st.markdown(f"**Avg Latency:** {multi_latency:.1f}s")
        st.markdown("**Strengths:** Higher depth, better specificity per domain")
        st.markdown("**Weaknesses:** Slower, higher cost, stitching artifacts")

with c2:
    with st.container(border=True):
        st.markdown("### ⚡ Single-Agent")
        st.markdown(f"**Avg Quality Score:** {single_score:.2f}/5")
        st.markdown(f"**Avg Latency:** {single_latency:.1f}s")
        st.markdown("**Strengths:** Faster, cheaper, more natural flow")
        st.markdown("**Weaknesses:** Less depth per section, may skip details")
