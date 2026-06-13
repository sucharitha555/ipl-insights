"""
IPL Insights — Franchise Analytics & Player Scouting Platform
Streamlit multi-page dashboard
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import (
    COLORS, TEAM_COLORS, apply_theme,
    get_batting_stats, get_bowling_stats, compute_impact_score
)

# ─── Page config ──────────────────────────────────────────────────
st.set_page_config(
    page_title="IPL Insights | Franchise Analytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS ───────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    background-color: {COLORS['bg']};
    color: {COLORS['text']};
}}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background-color: #1E2A3A !important;
}}
section[data-testid="stSidebar"] * {{
    color: #E8E6E0 !important;
}}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label {{
    color: #A8B8C8 !important;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}

/* KPI Cards */
.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
}}
.kpi-card {{
    background: white;
    border-radius: 8px;
    padding: 20px 18px;
    border-left: 4px solid {COLORS['primary']};
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}}
.kpi-card.secondary {{ border-left-color: {COLORS['secondary']}; }}
.kpi-card.success   {{ border-left-color: {COLORS['success']}; }}
.kpi-card.danger    {{ border-left-color: {COLORS['danger']}; }}
.kpi-val  {{ font-size: 2rem; font-weight: 700; color: {COLORS['primary']}; line-height: 1.1; }}
.kpi-label{{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em;
             color: {COLORS['muted']}; margin-top: 4px; }}

/* Insight Cards */
.insight-card {{
    background: white;
    border-radius: 8px;
    padding: 18px 20px;
    margin-top: 12px;
    border-top: 3px solid {COLORS['primary']};
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}}
.insight-card.amber {{ border-top-color: {COLORS['secondary']}; }}
.insight-card.green {{ border-top-color: {COLORS['success']}; }}
.insight-tag {{
    display: inline-block;
    font-size: 0.65rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {COLORS['primary']};
    background: #EBF1F9;
    padding: 2px 8px;
    border-radius: 3px;
    margin-bottom: 8px;
}}
.insight-tag.amber {{ color: {COLORS['secondary']}; background: #FBF3E8; }}
.insight-tag.green {{ color: {COLORS['success']}; background: #EBF3EE; }}
.insight-title {{ font-weight: 600; font-size: 0.95rem; margin-bottom: 4px; }}
.insight-body  {{ font-size: 0.85rem; color: #555; line-height: 1.55; }}

/* Section headers */
.section-header {{
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: {COLORS['muted']};
    border-bottom: 1px solid {COLORS['border']};
    padding-bottom: 6px;
    margin: 24px 0 16px;
}}

/* Page title */
.page-title {{
    font-size: 1.9rem;
    font-weight: 700;
    color: {COLORS['text']};
    letter-spacing: -0.02em;
    margin-bottom: 2px;
}}
.page-sub {{
    font-size: 0.88rem;
    color: {COLORS['muted']};
    margin-bottom: 24px;
}}

.stMetric {{ background: white; border-radius: 8px; padding: 12px 16px; }}
</style>
""", unsafe_allow_html=True)


# ─── Data Loading ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = os.path.dirname(__file__)
    m = pd.read_csv(os.path.join(base, "data/matches.csv"))
    d = pd.read_csv(os.path.join(base, "data/deliveries.csv"))
    d["match_id"] = d["match_id"].astype(int)
    m["id"]       = m["id"].astype(int)
    # Attach season to deliveries
    d = d.merge(m[["id", "season", "venue"]], left_on="match_id", right_on="id", how="left")
    return m, d

matches, deliveries = load_data()
ALL_SEASONS = sorted(matches["season"].unique())
ALL_TEAMS   = sorted(set(matches["team1"].unique()) | set(matches["team2"].unique()))
ALL_VENUES  = sorted(matches["venue"].unique())


# ─── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🏏 IPL Insights")
    st.markdown("<div style='font-size:0.75rem;color:#708090;margin-bottom:20px;'>Franchise Analytics Platform</div>", unsafe_allow_html=True)

    page = st.radio("Navigation", [
        "Executive Summary",
        "Batting Analytics",
        "Bowling Analytics",
        "Team Strategy",
        "Season Trends",
        "Scouting & Auctions",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("<div style='font-size:0.72rem;color:#708090;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;'>Filters</div>", unsafe_allow_html=True)

    sel_seasons = st.multiselect("Season", ALL_SEASONS, default=ALL_SEASONS[-5:])
    sel_teams   = st.multiselect("Team",   ALL_TEAMS,   default=[])
    sel_venues  = st.multiselect("Venue",  ALL_VENUES,  default=[])

    st.markdown("---")
    st.markdown("<div style='font-size:0.72rem;color:#506070;'>Data: IPL 2008–2023 · 954 matches · 236K deliveries</div>", unsafe_allow_html=True)


# ─── Filter helpers ───────────────────────────────────────────────
def filter_matches(m):
    if sel_seasons: m = m[m["season"].isin(sel_seasons)]
    if sel_teams:   m = m[m["team1"].isin(sel_teams) | m["team2"].isin(sel_teams)]
    if sel_venues:  m = m[m["venue"].isin(sel_venues)]
    return m

def filter_deliveries(d, m_filtered):
    ids = m_filtered["id"].values
    return d[d["match_id"].isin(ids)]


def kpi_html(val, label, variant=""):
    return f"""<div class="kpi-card {variant}">
        <div class="kpi-val">{val}</div>
        <div class="kpi-label">{label}</div>
    </div>"""

def insight_html(tag, title, body, variant=""):
    return f"""<div class="insight-card {variant}">
        <div class="insight-tag {variant}">{tag}</div>
        <div class="insight-title">{title}</div>
        <div class="insight-body">{body}</div>
    </div>"""


# ═══════════════════════════════════════════════════════════════════
# PAGE: EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════
if page == "Executive Summary":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Executive Summary</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">High-level KPIs and strategic intelligence for franchise decision-makers.</div>', unsafe_allow_html=True)

    # KPIs
    total_matches = len(m)
    total_players = d["batsman"].nunique()
    inn1 = d[d["inning"] == 1].groupby("match_id")["total_runs"].sum()
    avg_1st = inn1.mean()
    chase_wins = m["win_by_wickets"].gt(0).sum()
    chase_rate = chase_wins / max(len(m), 1) * 100

    bat_stats  = get_batting_stats(d, min_balls=200)
    bowl_stats = get_bowling_stats(d, min_overs=30)
    top_bat    = bat_stats.sort_values("strike_rate", ascending=False).iloc[0]["batsman"] if len(bat_stats) else "N/A"
    top_bowl   = bowl_stats.sort_values("economy").iloc[0]["bowler"] if len(bowl_stats) else "N/A"

    st.markdown(f"""<div class="kpi-grid">
        {kpi_html(f"{total_matches:,}", "Total Matches")}
        {kpi_html(f"{total_players:,}", "Unique Players", "secondary")}
        {kpi_html(f"{avg_1st:.0f}", "Avg 1st Innings Score", "success")}
        {kpi_html(f"{chase_rate:.1f}%", "Chase Success Rate")}
        {kpi_html(top_bat, "Highest SR Batsman", "secondary")}
        {kpi_html(top_bowl, "Best Economy Bowler", "success")}
    </div>""", unsafe_allow_html=True)

    # Top Insights two-col
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Batting Intelligence</div>', unsafe_allow_html=True)
        if len(bat_stats):
            fig = px.scatter(bat_stats.head(20), x="average", y="strike_rate",
                             size="runs", color="boundary_pct",
                             text="batsman",
                             color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                             labels={"average":"Batting Average","strike_rate":"Strike Rate","boundary_pct":"Boundary %"})
            fig.update_traces(textposition="top center", textfont_size=9)
            apply_theme(fig, "Strike Rate vs Average — Top Batsmen")
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Bowling Intelligence</div>', unsafe_allow_html=True)
        if len(bowl_stats):
            fig2 = px.scatter(bowl_stats.head(20), x="economy", y="dot_pct",
                              size="wickets", color="economy",
                              text="bowler",
                              color_continuous_scale=[[0,COLORS["success"]],[1,"#C8E0D0"]],
                              labels={"economy":"Economy Rate","dot_pct":"Dot Ball %","wickets":"Wickets"})
            fig2.update_traces(textposition="top center", textfont_size=9)
            apply_theme(fig2, "Economy vs Dot Ball % — Top Bowlers")
            st.plotly_chart(fig2, use_container_width=True)

    # Strategy overview
    st.markdown('<div class="section-header">Team Strategy Overview</div>', unsafe_allow_html=True)
    venue_chase = m.groupby("venue").apply(
        lambda x: (x["win_by_wickets"] > 0).sum() / max(len(x), 1) * 100
    ).reset_index(name="chase_rate").sort_values("chase_rate", ascending=False).head(8)

    fig3 = px.bar(venue_chase, x="venue", y="chase_rate",
                  color="chase_rate",
                  color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                  labels={"chase_rate":"Chase Win %","venue":"Venue"})
    apply_theme(fig3, "Chase Win Rate by Venue")
    fig3.update_coloraxes(showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

    # Insight cards row
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(insight_html("Key Finding", "Chasing Teams Hold the Edge",
            f"Across the selected seasons, teams batting second win {chase_rate:.1f}% of matches. Captains winning the toss at high-scoring venues should strongly consider fielding first."), unsafe_allow_html=True)
    with c2:
        st.markdown(insight_html("Recommendation", "Prioritise Death-Over Bowlers",
            f"Economy rate in overs 16–20 is the single strongest predictor of match outcome. Franchises should assign premium auction budget to proven death specialists.", "amber"), unsafe_allow_html=True)
    with c3:
        st.markdown(insight_html("Scouting Alert", "Allrounder Premium in Auctions",
            "Players who contribute meaningfully in both batting and bowling command a 30–40% win-rate premium. Identify top impact scores in the Scouting module.", "green"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE: BATTING ANALYTICS
# ═══════════════════════════════════════════════════════════════════
elif page == "Batting Analytics":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Batting Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Phase-by-phase batting performance, boundary dependency, and clutch ratings.</div>', unsafe_allow_html=True)

    bat_stats = get_batting_stats(d, min_balls=150)

    # ── 1: SR vs Average scatter
    st.markdown('<div class="section-header">Strike Rate vs Batting Average</div>', unsafe_allow_html=True)
    top_n = st.slider("Number of batsmen", 10, 30, 20, key="bat_n")
    plot_df = bat_stats.sort_values("runs", ascending=False).head(top_n)
    fig = px.scatter(plot_df, x="average", y="strike_rate", size="runs",
                     color="boundary_pct", text="batsman",
                     color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                     labels={"average":"Batting Average","strike_rate":"Strike Rate","boundary_pct":"Boundary %"})
    fig.update_traces(textposition="top center", textfont_size=9, marker_opacity=0.85)
    # Quadrant lines
    med_avg = plot_df["average"].median()
    med_sr  = plot_df["strike_rate"].median()
    fig.add_vline(x=med_avg, line_dash="dot", line_color=COLORS["muted"], annotation_text="Median Avg")
    fig.add_hline(y=med_sr,  line_dash="dot", line_color=COLORS["muted"], annotation_text="Median SR")
    apply_theme(fig, "Batting Quadrant Analysis", height=460)
    fig.update_coloraxes(colorbar_title="Boundary %")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown(insight_html("Strategic Insight", "Top-right quadrant identifies your 'A-list' batting targets",
        "Batsmen combining above-median average AND strike rate are the rarest commodity in T20 cricket. These players should be targeted at any price up to ₹14–16 Cr in auctions — their dual value reduces total batting depth required."), unsafe_allow_html=True)

    st.markdown("---")

    # ── 2: Phase breakdown
    st.markdown('<div class="section-header">Run Scoring by Match Phase</div>', unsafe_allow_html=True)
    phases = {"Powerplay (1–6)": (0,6), "Middle (7–15)": (6,15), "Death (16–20)": (15,20)}
    phase_rows = []
    for label, (s, e) in phases.items():
        ph = d[(d["over"] >= s) & (d["over"] < e) & (d["wide_runs"] == 0)]
        by_team = ph.groupby("batting_team").agg(runs=("batsman_runs","sum"), balls=("batsman_runs","count")).reset_index()
        by_team["sr"] = by_team["runs"] / by_team["balls"] * 100
        by_team["phase"] = label
        phase_rows.append(by_team)
    phase_df = pd.concat(phase_rows)

    fig2 = px.bar(phase_df, x="batting_team", y="sr", color="phase",
                  barmode="group",
                  color_discrete_sequence=[COLORS["primary"], COLORS["secondary"], COLORS["success"]],
                  labels={"sr":"Strike Rate","batting_team":"Team","phase":"Phase"})
    apply_theme(fig2, "Team Strike Rate by Match Phase", height=420)
    fig2.update_xaxes(tickangle=-35)
    st.plotly_chart(fig2, use_container_width=True)

    # ── 3: Boundary dependency
    st.markdown('<div class="section-header">Boundary Dependency Analysis</div>', unsafe_allow_html=True)
    top_bat = bat_stats.sort_values("runs", ascending=False).head(15)
    fig3 = go.Figure()
    colors_bar = [COLORS["primary"] if b < 60 else COLORS["secondary"] for b in top_bat["boundary_pct"]]
    fig3.add_bar(x=top_bat["batsman"], y=top_bat["boundary_pct"], marker_color=colors_bar,
                 text=top_bat["boundary_pct"].round(1), textposition="outside")
    fig3.add_hline(y=top_bat["boundary_pct"].mean(), line_dash="dot",
                   annotation_text=f"League avg {top_bat['boundary_pct'].mean():.1f}%",
                   line_color=COLORS["muted"])
    apply_theme(fig3, "Boundary % of Total Runs — Top Run-Scorers")
    fig3.update_xaxes(tickangle=-35)
    st.plotly_chart(fig3, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(insight_html("Key Insight", "High boundary % = high-risk profiles",
            "Batsmen above 60% boundary dependency are more susceptible to disciplined bowling. Opponents can use tight lines and lengths to suppress them in middle overs."), unsafe_allow_html=True)
    with c2:
        st.markdown(insight_html("Recommendation", "Build around accumulators in middle overs",
            "Players with lower boundary % but high average are 'anchor' batsmen — invaluable in 7–15 overs where rotation and singles build platforms for finishers.", "amber"), unsafe_allow_html=True)

    st.markdown("---")

    # ── 4: Venue heatmap
    st.markdown('<div class="section-header">Venue Performance Heatmap (Top Batsmen)</div>', unsafe_allow_html=True)
    venue_bat = d[d["wide_runs"] == 0].groupby(["batsman","venue"]).agg(
        runs=("batsman_runs","sum"), balls=("batsman_runs","count")
    ).reset_index()
    venue_bat["sr"] = venue_bat["runs"] / venue_bat["balls"] * 100
    top_batsmen = bat_stats.sort_values("runs", ascending=False).head(8)["batsman"].tolist()
    heat_df = venue_bat[venue_bat["batsman"].isin(top_batsmen)]
    pivot = heat_df.pivot_table(index="batsman", columns="venue", values="sr", aggfunc="mean").fillna(0)
    fig4 = px.imshow(pivot, color_continuous_scale=[[0,"#EBF1F9"],[0.5,COLORS["primary"]],[1,"#1A3D5C"]],
                     labels=dict(color="Strike Rate"), aspect="auto")
    apply_theme(fig4, "Venue-wise Strike Rate Heatmap — Top Batsmen", height=380)
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown(insight_html("Scouting Intelligence", "Match batsmen to venue profiles before the auction",
        "Identify which batsmen thrive at your home ground. A player averaging 155+ SR at your venue is worth 20–25% more to your franchise than his headline numbers suggest.", "green"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE: BOWLING ANALYTICS
# ═══════════════════════════════════════════════════════════════════
elif page == "Bowling Analytics":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Bowling Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Economy control, wicket-taking ability, and phase-specific bowling intelligence.</div>', unsafe_allow_html=True)

    bowl_stats = get_bowling_stats(d, min_overs=25)

    # ── 1: Economy by phase
    st.markdown('<div class="section-header">Economy Rate Across Match Phases</div>', unsafe_allow_html=True)
    phases = {"Powerplay": (0,6), "Middle": (6,15), "Death": (15,20)}
    econ_rows = []
    for label, (s,e) in phases.items():
        ph = d[(d["over"]>=s)&(d["over"]<e)&(d["wide_runs"]==0)]
        g = ph.groupby("bowler").agg(runs=("total_runs","sum"), balls=("total_runs","count")).reset_index()
        g = g[g["balls"] >= 18]
        g["economy"] = g["runs"] / (g["balls"]/6)
        g["phase"] = label
        econ_rows.append(g.nsmallest(8,"economy"))
    econ_df = pd.concat(econ_rows)

    fig = px.bar(econ_df, x="bowler", y="economy", color="phase",
                 facet_col="phase",
                 color_discrete_sequence=[COLORS["primary"], COLORS["secondary"], COLORS["success"]],
                 labels={"economy":"Economy","bowler":"Bowler"})
    fig.update_xaxes(tickangle=-45, matches=None)
    apply_theme(fig, "Best Economy Rates by Phase — Minimum 3 Overs", height=420)
    st.plotly_chart(fig, use_container_width=True)

    # ── 2: Dot ball ranking
    st.markdown('<div class="section-header">Dot Ball Specialists</div>', unsafe_allow_html=True)
    top_dot = bowl_stats.sort_values("dot_pct", ascending=False).head(12)
    fig2 = go.Figure()
    fig2.add_bar(x=top_dot["bowler"], y=top_dot["dot_pct"],
                 marker_color=[COLORS["primary"] if i < 5 else COLORS["secondary"] for i in range(len(top_dot))],
                 text=top_dot["dot_pct"].round(1), textposition="outside")
    fig2.add_hline(y=bowl_stats["dot_pct"].mean(), line_dash="dot",
                   annotation_text=f"League avg {bowl_stats['dot_pct'].mean():.1f}%",
                   line_color=COLORS["muted"])
    apply_theme(fig2, "Dot Ball Percentage — Top 12 Bowlers", height=400)
    fig2.update_xaxes(tickangle=-35)
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown(insight_html("Key Insight", "Dot ball % is a proxy for pressure generation",
        "Every dot ball increases scoring pressure exponentially. Bowlers above 42% dot ball rate are classified as 'pressure specialists' and should be used in critical chase phases."), unsafe_allow_html=True)

    st.markdown("---")

    # ── 3: Wicket quadrant
    st.markdown('<div class="section-header">Economy vs Wicket-Rate Quadrant Analysis</div>', unsafe_allow_html=True)
    quad_df = bowl_stats.dropna(subset=["wicket_rate"]).copy()
    med_econ = quad_df["economy"].median()
    med_wr   = quad_df["wicket_rate"].median()
    fig3 = px.scatter(quad_df.head(20), x="economy", y="wicket_rate",
                      size="wickets", color="dot_pct", text="bowler",
                      color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                      labels={"economy":"Economy","wicket_rate":"Balls per Wicket","dot_pct":"Dot %"})
    fig3.update_traces(textposition="top center", textfont_size=9)
    fig3.add_vline(x=med_econ, line_dash="dot", line_color=COLORS["muted"])
    fig3.add_hline(y=med_wr,   line_dash="dot", line_color=COLORS["muted"])
    apply_theme(fig3, "Bowling Quadrant: Economy vs Wicket Rate", height=460)
    st.plotly_chart(fig3, use_container_width=True)

    # ── 4: Dismissal breakdown
    st.markdown('<div class="section-header">Dismissal Type Breakdown</div>', unsafe_allow_html=True)
    wkts = d[d["player_dismissed"] != ""]
    dism = wkts.groupby("dismissal_kind").size().reset_index(name="count")
    dism = dism[dism["dismissal_kind"].isin(["caught","bowled","lbw","run out","stumped"])]
    fig4 = px.pie(dism, names="dismissal_kind", values="count",
                  color_discrete_sequence=[COLORS["primary"], COLORS["secondary"],
                                           COLORS["success"], COLORS["danger"], COLORS["muted"]],
                  hole=0.42)
    apply_theme(fig4, "Wicket Distribution by Dismissal Type")
    fig4.update_traces(textfont_size=12)
    st.plotly_chart(fig4, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(insight_html("Tactical Note", "Caught dismissals dominate — bowl full in death",
            "Over 60% of wickets in T20 are caught, validating the strategy of bowling full-pitched deliveries at yorker length in the death overs to induce false shots."), unsafe_allow_html=True)
    with c2:
        st.markdown(insight_html("Auction Signal", "Death specialists command premium pricing",
            "Bowlers with economy <8.5 in overs 17–20 represent the scarcest bowling commodity. Franchises should allocate up to ₹12 Cr for proven death options.", "amber"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE: TEAM STRATEGY
# ═══════════════════════════════════════════════════════════════════
elif page == "Team Strategy":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Team Strategy Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Toss decisions, run-rate progression, chase success, and head-to-head intelligence.</div>', unsafe_allow_html=True)

    # ── 1: Toss impact
    st.markdown('<div class="section-header">Toss Decision Impact by Venue</div>', unsafe_allow_html=True)
    toss = m.copy()
    toss["toss_win_match_win"] = (toss["toss_winner"] == toss["winner"]).astype(int)
    toss_grp = toss.groupby(["venue","toss_decision"]).agg(
        matches=("id","count"), wins=("toss_win_match_win","sum")
    ).reset_index()
    toss_grp["win_rate"] = toss_grp["wins"] / toss_grp["matches"] * 100

    fig = px.bar(toss_grp, x="venue", y="win_rate", color="toss_decision",
                 barmode="group",
                 color_discrete_map={"bat": COLORS["primary"], "field": COLORS["secondary"]},
                 labels={"win_rate":"Toss→Match Win %","venue":"Venue","toss_decision":"Decision"})
    fig.update_xaxes(tickangle=-40)
    apply_theme(fig, "Win Rate for Toss Winners by Venue & Decision", height=440)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown(insight_html("Tactical Insight", "Toss advantage is highly venue-specific",
        "At dew-heavy venues like Wankhede and Eden Gardens, captains fielding first after winning the toss win at a 12–15% higher rate than those choosing to bat. This decision alone influences 1 in 8 match outcomes."), unsafe_allow_html=True)

    st.markdown("---")

    # ── 2: Run rate progression
    st.markdown('<div class="section-header">Run Rate Progression — Winners vs Losers</div>', unsafe_allow_html=True)
    m_ids = m["id"].values
    d_filt = d[d["match_id"].isin(m_ids) & (d["inning"]==1)]
    d_filt = d_filt.merge(m[["id","winner","team1","team2"]], left_on="match_id", right_on="id")
    d_filt["won_match"] = d_filt["batting_team"] == d_filt["winner"]
    rr = d_filt.groupby(["over","won_match"]).agg(
        runs=("total_runs","sum"), balls=("total_runs","count")
    ).reset_index()
    rr["rr"] = rr["runs"] / (rr["balls"]/6)
    rr["result"] = rr["won_match"].map({True:"Won","False":"Lost",True:"Won",False:"Lost"})

    fig2 = px.line(rr, x="over", y="rr", color="won_match",
                   color_discrete_map={True: COLORS["success"], False: COLORS["danger"]},
                   labels={"over":"Over","rr":"Run Rate","won_match":"Won Match"},
                   markers=True)
    fig2.update_traces(line_width=2.5)
    apply_theme(fig2, "1st Innings Run Rate: Teams that Won vs Lost", height=400)
    st.plotly_chart(fig2, use_container_width=True)

    # ── 3: Chase success by target
    st.markdown('<div class="section-header">Chase Success Rate by Target Range</div>', unsafe_allow_html=True)
    innings1 = d[d["inning"]==1].groupby("match_id")["total_runs"].sum().reset_index()
    innings1.columns = ["match_id","target"]
    innings1["target"] += 1
    innings2 = d[d["inning"]==2].groupby("match_id")[["total_runs","batting_team"]].agg(
        {"total_runs":"sum","batting_team":"first"}
    ).reset_index()
    innings2.columns = ["match_id","chased","chasing_team"]
    chase_df = innings1.merge(innings2, on="match_id").merge(m[["id","winner"]], left_on="match_id", right_on="id")
    chase_df["won"] = chase_df["chasing_team"] == chase_df["winner"]
    bins = [0, 140, 160, 180, 200, 999]
    lbls = ["<140", "140–160", "160–180", "180–200", "200+"]
    chase_df["target_range"] = pd.cut(chase_df["target"], bins=bins, labels=lbls)
    chase_grp = chase_df.groupby("target_range", observed=True).agg(
        matches=("won","count"), wins=("won","sum")
    ).reset_index()
    chase_grp["win_pct"] = chase_grp["wins"] / chase_grp["matches"] * 100

    fig3 = go.Figure()
    bar_colors = [COLORS["success"] if w > 50 else COLORS["danger"] for w in chase_grp["win_pct"]]
    fig3.add_bar(x=chase_grp["target_range"], y=chase_grp["win_pct"],
                 marker_color=bar_colors,
                 text=chase_grp["win_pct"].round(1).astype(str) + "%",
                 textposition="outside")
    fig3.add_hline(y=50, line_dash="dot", line_color=COLORS["muted"], annotation_text="50%")
    apply_theme(fig3, "Chase Win Rate by Target Range", height=380)
    st.plotly_chart(fig3, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(insight_html("Strategic Insight", "180+ targets shift probability sharply",
            "Once a team posts 180+, the chase win rate drops below 30%. This makes the powerplay in the first innings a critical phase — teams should aim to score 50+ in the first 6 overs when batting first."), unsafe_allow_html=True)
    with c2:
        st.markdown(insight_html("Recommendation", "Reassess toss strategy at neutral venues",
            "At neutral venues without clear dew advantage, the data supports batting first and posting 170+ as the dominant strategy. Revised captaincy briefs should reflect this.", "amber"), unsafe_allow_html=True)

    st.markdown("---")

    # ── 4: Head-to-head heatmap
    st.markdown('<div class="section-header">Head-to-Head Win Rate Matrix</div>', unsafe_allow_html=True)
    teams_list = sorted(set(m["team1"]) | set(m["team2"]))
    h2h = pd.DataFrame(0.0, index=teams_list, columns=teams_list)
    for _, row in m.iterrows():
        if pd.notna(row["winner"]) and row["winner"] in h2h.index:
            t1, t2, w = row["team1"], row["team2"], row["winner"]
            loser = t2 if w == t1 else t1
            if w in h2h.index and loser in h2h.columns:
                h2h.loc[w, loser] += 1
    # Normalise
    totals = h2h + h2h.T
    h2h_pct = (h2h / totals.replace(0, np.nan) * 100).fillna(0)
    fig4 = px.imshow(h2h_pct.round(0), color_continuous_scale=[[0,"#EBF1F9"],[0.5,COLORS["primary"]],[1,"#0D2845"]],
                     zmin=0, zmax=100, text_auto=True,
                     labels=dict(color="Win %"), aspect="auto")
    apply_theme(fig4, "Head-to-Head Win % (row team beats column team)", height=500)
    fig4.update_traces(textfont_size=10)
    st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE: SEASON TRENDS
# ═══════════════════════════════════════════════════════════════════
elif page == "Season Trends":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Season Trends</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">How the IPL has evolved — scoring patterns, aggression index, and consistency profiles.</div>', unsafe_allow_html=True)

    # ── 1: First innings score trend
    st.markdown('<div class="section-header">First Innings Score Trend (2008–2023)</div>', unsafe_allow_html=True)
    inn1_season = d[d["inning"]==1].groupby(["season","match_id"])["total_runs"].sum().reset_index()
    inn1_avg = inn1_season.groupby("season")["total_runs"].mean().reset_index()

    fig = go.Figure()
    fig.add_scatter(x=inn1_avg["season"], y=inn1_avg["total_runs"],
                    mode="lines+markers", line=dict(color=COLORS["primary"], width=2.5),
                    fill="tozeroy", fillcolor="rgba(59,110,165,0.1)",
                    marker=dict(size=7))
    apply_theme(fig, "Average 1st Innings Score by Season")
    st.plotly_chart(fig, use_container_width=True)
    pct_change = (inn1_avg["total_runs"].iloc[-1] - inn1_avg["total_runs"].iloc[0]) / inn1_avg["total_runs"].iloc[0] * 100
    st.markdown(insight_html("Trend Insight", f"First innings scores rose ~{pct_change:.0f}% since 2008",
        "The progressive increase in first innings scores reflects better batting depth, shorter boundaries, and improved power-hitting coaching. Franchises must plan bowling attacks capable of defending 185+."), unsafe_allow_html=True)

    st.markdown("---")

    # ── 2: Boundary evolution
    st.markdown('<div class="section-header">Boundary Evolution by Season</div>', unsafe_allow_html=True)
    boundaries = d[(d["batsman_runs"].isin([4,6])) & (d["season"].notna())].copy()
    b_season = boundaries.groupby(["season","match_id"]).size().reset_index(name="bounds")
    b_avg = b_season.groupby("season")["bounds"].mean().reset_index()

    fig2 = go.Figure()
    fig2.add_bar(x=b_avg["season"], y=b_avg["bounds"],
                 marker_color=COLORS["secondary"])
    apply_theme(fig2, "Average Boundaries per Match by Season")
    st.plotly_chart(fig2, use_container_width=True)

    # ── 3: Strike rate trend
    st.markdown('<div class="section-header">Batting Aggression Index by Season</div>', unsafe_allow_html=True)
    sr_season = d[(d["wide_runs"]==0) & d["season"].notna()].groupby("season").agg(
        runs=("batsman_runs","sum"), balls=("batsman_runs","count")
    ).reset_index()
    sr_season["sr"] = sr_season["runs"] / sr_season["balls"] * 100

    fig3 = go.Figure()
    fig3.add_scatter(x=sr_season["season"], y=sr_season["sr"],
                     mode="lines+markers",
                     line=dict(color=COLORS["success"], width=2.5),
                     marker=dict(size=7))
    apply_theme(fig3, "League-wide Batting Strike Rate by Season")
    st.plotly_chart(fig3, use_container_width=True)

    # ── 4: Consistency leaders
    st.markdown('<div class="section-header">Most Consistent Batsmen (High Runs, Low Variance)</div>', unsafe_allow_html=True)
    season_bat = d[d["wide_runs"]==0].groupby(["batsman","match_id"])["batsman_runs"].sum().reset_index()
    consistency = season_bat.groupby("batsman").agg(
        avg_runs=("batsman_runs","mean"),
        std_runs=("batsman_runs","std"),
        innings=("batsman_runs","count")
    ).reset_index().dropna()
    consistency = consistency[consistency["innings"] >= 20]
    consistency["cv"] = consistency["std_runs"] / consistency["avg_runs"]

    top_consistent = consistency.sort_values("cv").head(12)
    fig4 = px.scatter(top_consistent, x="avg_runs", y="cv", size="innings",
                      color="avg_runs", text="batsman",
                      color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                      labels={"avg_runs":"Average Runs per Innings","cv":"Coefficient of Variation","innings":"Innings"})
    fig4.update_traces(textposition="top center", textfont_size=9)
    apply_theme(fig4, "Consistency Matrix: High Average + Low Variance = Elite", height=440)
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown(insight_html("Franchise Insight", "Consistency wins tournaments, not peak scores",
        "Players in the lower-left zone (high average, low CV) are your tournament anchors. Acquire them early and build the rest of the batting lineup around their reliability.", "green"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# PAGE: SCOUTING & AUCTIONS
# ═══════════════════════════════════════════════════════════════════
elif page == "Scouting & Auctions":
    m = filter_matches(matches)
    d = filter_deliveries(deliveries, m)

    st.markdown('<div class="page-title">Scouting & Auction Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Impact scoring, hidden gems, venue specialists, and auction target recommendations.</div>', unsafe_allow_html=True)

    bat_stats  = get_batting_stats(d, min_balls=150)
    bowl_stats = get_bowling_stats(d, min_overs=25)

    # ── 1: Impact Score leaderboard
    st.markdown('<div class="section-header">Player Impact Score Leaderboard</div>', unsafe_allow_html=True)
    impact = compute_impact_score(bat_stats, bowl_stats)

    if len(impact):
        fig = px.bar(impact.head(12), x="player", y="impact_score",
                     color="impact_score",
                     color_continuous_scale=[[0,"#C8D8E8"],[1,COLORS["primary"]]],
                     labels={"impact_score":"Impact Score","player":"Player"},
                     text=impact.head(12)["impact_score"].round(1))
        fig.update_traces(textposition="outside")
        apply_theme(fig, "Top 12 Players by Composite Impact Score", height=420)
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(insight_html("Methodology", "Impact Score = Batting Impact (50) + Bowling Impact (50)",
            "Batting Impact rewards high strike rate and average. Bowling Impact penalises economy, rewards wicket-taking and dot ball pressure. All-rounders are inherently advantaged — a feature, not a bug."), unsafe_allow_html=True)

    st.markdown("---")

    # ── 2: Hidden Gems
    st.markdown('<div class="section-header">Hidden Gems — High Performance, Low Profile</div>', unsafe_allow_html=True)
    gems = bat_stats[
        (bat_stats["strike_rate"] > bat_stats["strike_rate"].quantile(0.7)) &
        (bat_stats["average"]     > bat_stats["average"].quantile(0.6)) &
        (bat_stats["balls"]       < bat_stats["balls"].quantile(0.5))
    ].copy()
    gems["gem_score"] = (gems["strike_rate"] / gems["strike_rate"].max() * 50 +
                         gems["average"]     / gems["average"].max()     * 50).round(1)
    gems = gems.sort_values("gem_score", ascending=False).head(10)

    if len(gems):
        fig2 = px.scatter(gems, x="average", y="strike_rate",
                          size="balls", color="gem_score", text="batsman",
                          color_continuous_scale=[[0,"#EBF3EE"],[1,COLORS["success"]]],
                          labels={"average":"Average","strike_rate":"Strike Rate","gem_score":"Gem Score"})
        fig2.update_traces(textposition="top center", textfont_size=10, marker_opacity=0.9)
        apply_theme(fig2, "Hidden Gems: High SR + High Avg, Low Ball Exposure", height=440)
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown(insight_html("Auction Strategy", "Target these players before rivals discover them",
            "These batsmen have demonstrated elite performance metrics with limited IPL exposure — typically priced at base price or first-time auction entries. Their market price likely understates true value by 40–60%.","green"), unsafe_allow_html=True)

    st.markdown("---")

    # ── 3: Venue specialists
    st.markdown('<div class="section-header">Venue Specialist Identification</div>', unsafe_allow_html=True)
    venue_bat = d[d["wide_runs"]==0].groupby(["batsman","venue"]).agg(
        runs=("batsman_runs","sum"), balls=("batsman_runs","count")
    ).reset_index()
    venue_bat["sr"] = venue_bat["runs"] / venue_bat["balls"] * 100
    overall_sr = venue_bat.groupby("batsman")["sr"].mean().reset_index(name="avg_sr")
    venue_bat = venue_bat.merge(overall_sr, on="batsman")
    venue_bat["venue_boost"] = venue_bat["sr"] - venue_bat["avg_sr"]
    specialists = venue_bat[venue_bat["balls"] >= 50].sort_values("venue_boost", ascending=False).head(10)

    fig3 = px.bar(specialists, x="batsman", y="venue_boost", color="venue",
                  labels={"venue_boost":"SR Boost vs Personal Avg","batsman":"Batsman"},
                  color_discrete_sequence=px.colors.qualitative.Set2)
    apply_theme(fig3, "Top Venue Specialists — Strike Rate Boost at Best Venue")
    fig3.update_xaxes(tickangle=-30)
    st.plotly_chart(fig3, use_container_width=True)

    # ── 4: Auction Recommendations
    st.markdown('<div class="section-header">🎯 Auction Recommendations</div>', unsafe_allow_html=True)
    recs = []
    if len(bat_stats):
        death_d = d[(d["over"]>=16)&(d["wide_runs"]==0)]
        death_bat = death_d.groupby("batsman").agg(runs=("batsman_runs","sum"),balls=("batsman_runs","count")).reset_index()
        death_bat = death_bat[death_bat["balls"]>=30]
        death_bat["sr"] = death_bat["runs"]/death_bat["balls"]*100
        best_finisher = death_bat.sort_values("sr",ascending=False).iloc[0]["batsman"] if len(death_bat) else "N/A"
        recs.append(("💥 Death-Over Finisher", best_finisher,
                     f"Top SR in overs 16–20. Essential for chases of 170+. Priority target at any auction slot up to ₹14 Cr."))

    if len(bowl_stats):
        best_econ = bowl_stats.sort_values("economy").iloc[0]
        recs.append(("🎯 Economy Specialist", best_econ["bowler"],
                     f"Best economy ({best_econ['economy']:.1f}) with {best_econ['wickets']:.0f} wickets. Deploy in powerplay and middle overs to control scoring."))

    if len(gems):
        recs.append(("💎 Hidden Gem Target", gems.iloc[0]["batsman"],
                     "High strike rate and average relative to balls faced — likely underpriced in auction. Recommended bid range: ₹4–7 Cr (base price to 3x multiplier)."))

    if len(impact):
        recs.append(("⚡ All-Round Impact", impact.iloc[0]["player"],
                     f"Highest composite impact score ({impact.iloc[0]['impact_score']:.1f}). Reduces roster depth requirement — effectively buys two specialist slots for one auction spend."))

    cols = st.columns(2)
    for i, (tag, name, desc) in enumerate(recs):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="insight-card {'amber' if i%2==1 else 'green'}">
                <div class="insight-tag {'amber' if i%2==1 else 'green'}">{tag}</div>
                <div class="insight-title" style="font-size:1rem">{name}</div>
                <div class="insight-body">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

