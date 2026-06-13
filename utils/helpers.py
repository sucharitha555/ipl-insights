"""
IPL Insights - Utility Helpers
Reusable data processing and chart theming functions
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ─── Brand Palette ───────────────────────────────────────────────
COLORS = {
    "bg":         "#F7F6F2",
    "text":       "#2C2C2A",
    "primary":    "#3B6EA5",
    "secondary":  "#C07D2B",
    "success":    "#3B6D45",
    "danger":     "#A63B3B",
    "muted":      "#8A8A85",
    "card_bg":    "#FFFFFF",
    "border":     "#E0DED8",
}

TEAM_COLORS = {
    "Mumbai Indians":               "#004BA0",
    "Chennai Super Kings":          "#F7C948",
    "Royal Challengers Bangalore":  "#CC0000",
    "Kolkata Knight Riders":        "#3A225D",
    "Delhi Capitals":               "#0078BC",
    "Rajasthan Royals":             "#E8347A",
    "Sunrisers Hyderabad":          "#F7A721",
    "Punjab Kings":                 "#A72037",
    "Lucknow Super Giants":         "#005DA0",
    "Gujarat Titans":               "#1C4581",
}


def apply_theme(fig, title="", height=420):
    fig.update_layout(
        template="simple_white",
        height=height,
        title=dict(text=title, font=dict(size=16, color=COLORS["text"], family="Inter, sans-serif"), x=0),
        font=dict(family="Inter, sans-serif", color=COLORS["text"], size=13),
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        legend=dict(bgcolor="rgba(0,0,0,0)", borderwidth=0),
        margin=dict(l=20, r=20, t=48, b=20),
    )
    fig.update_xaxes(showgrid=False, linecolor=COLORS["border"], tickfont=dict(size=12))
    fig.update_yaxes(gridcolor=COLORS["border"], linecolor="rgba(0,0,0,0)", tickfont=dict(size=12))
    return fig


def load_data(matches_path="data/matches.csv", deliveries_path="data/deliveries.csv"):
    matches    = pd.read_csv(matches_path)
    deliveries = pd.read_csv(deliveries_path)
    return matches, deliveries


def get_batting_stats(deliveries, min_balls=100):
    df = deliveries[deliveries["wide_runs"] == 0].copy()
    grp = df.groupby("batsman")
    stats = pd.DataFrame({
        "runs":       grp["batsman_runs"].sum(),
        "balls":      grp["batsman_runs"].count(),
        "fours":      grp["batsman_runs"].apply(lambda x: (x == 4).sum()),
        "sixes":      grp["batsman_runs"].apply(lambda x: (x == 6).sum()),
        "dismissals": grp["player_dismissed"].apply(lambda x: (x != "").sum()),
    })
    stats = stats[stats["balls"] >= min_balls].copy()
    stats["strike_rate"]  = (stats["runs"] / stats["balls"] * 100).round(2)
    stats["average"]      = (stats["runs"] / stats["dismissals"].replace(0, np.nan)).round(2)
    stats["boundary_pct"] = ((stats["fours"] * 4 + stats["sixes"] * 6) / stats["runs"].replace(0, np.nan) * 100).round(2)
    return stats.reset_index()


def get_bowling_stats(deliveries, min_overs=20):
    legal = deliveries[deliveries["wide_runs"] == 0].copy()
    grp = legal.groupby("bowler")
    stats = pd.DataFrame({
        "balls":      grp["total_runs"].count(),
        "runs_given": grp["total_runs"].sum(),
        "wickets":    grp["player_dismissed"].apply(lambda x: (x != "").sum()),
        "dot_balls":  grp["total_runs"].apply(lambda x: (x == 0).sum()),
    })
    stats["overs"] = stats["balls"] / 6
    stats = stats[stats["overs"] >= min_overs].copy()
    stats["economy"]     = (stats["runs_given"] / stats["overs"]).round(2)
    stats["dot_pct"]     = (stats["dot_balls"] / stats["balls"] * 100).round(2)
    stats["wicket_rate"] = (stats["balls"] / stats["wickets"].replace(0, np.nan)).round(2)
    return stats.reset_index()


def compute_impact_score(bat_stats, bowl_stats):
    bat = bat_stats[["batsman", "strike_rate", "average"]].copy()
    bat.columns = ["player", "sr", "avg"]
    bat["bat_impact"] = ((bat["sr"] / bat["sr"].max()) * 50 +
                         (bat["avg"] / bat["avg"].max()) * 50)
    bowl = bowl_stats[["bowler", "economy", "wicket_rate", "dot_pct"]].copy()
    bowl.columns = ["player", "econ", "wr", "dp"]
    bowl["bowl_impact"] = ((1 - bowl["econ"] / bowl["econ"].max()) * 40 +
                           (1 - bowl["wr"]   / bowl["wr"].fillna(bowl["wr"].max()).max()) * 40 +
                           (bowl["dp"]       / bowl["dp"].max()) * 20)
    merged = bat.merge(bowl, on="player", how="inner")
    merged["impact_score"] = (merged["bat_impact"] + merged["bowl_impact"]).round(2)
    return merged.sort_values("impact_score", ascending=False)
