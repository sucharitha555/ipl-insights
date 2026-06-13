# 🏏 IPL Insights — Franchise Analytics & Player Scouting Platform

> A professional sports analytics platform built for IPL franchises, scouting teams, broadcasters, and decision-makers. Transforms raw ball-by-ball data into strategic intelligence.

---

## Overview

IPL Insights is a full-stack data analytics project that performs end-to-end exploratory data analysis and interactive visualization on IPL historical data (2008–2023). It is designed to resemble the internal analytics tools used by franchise management, not a student-level dashboard.

---

## Project Structure

```
ipl-insights/
├── data/
│   ├── matches.csv          # 954 IPL matches (2008–2023)
│   └── deliveries.csv       # 236,000+ ball-by-ball records
├── notebooks/
│   ├── 01_batting.ipynb     # Batting analytics deep-dive
│   ├── 02_bowling.ipynb     # Bowling analytics deep-dive
│   ├── 03_team_strategy.ipynb
│   ├── 04_trends.ipynb      # Season evolution analysis
│   └── 05_scouting.ipynb    # Player scouting & auction targets
├── utils/
│   └── helpers.py           # Shared data processing & theme functions
├── app.py                   # Streamlit dashboard (6 pages)
├── requirements.txt
└── README.md
```

---

## Dashboard Pages

| Page | Description |
|------|-------------|
| **Executive Summary** | KPI cards, top strategic findings, franchise-level overview |
| **Batting Analytics** | SR vs Average quadrant, phase breakdown, boundary dependency, venue heatmaps |
| **Bowling Analytics** | Economy by phase, dot ball %, dismissal breakdown, wicket quadrant |
| **Team Strategy** | Toss impact, run-rate curves, chase success by target, H2H matrix |
| **Season Trends** | 15-year scoring evolution, boundary growth, aggression index |
| **Scouting & Auctions** | Impact scores, hidden gems, venue specialists, auction recommendations |

---

## Key Analytical Features

- **Impact Score** — composite metric combining batting (SR + Avg) and bowling (economy + dot% + wicket rate)
- **Pressure Performance** — batting in death overs and high-RRR situations
- **Venue Specialist Detection** — SR boost vs personal average at specific grounds
- **Hidden Gems** — high-performance players with limited exposure and low market price
- **Auction Recommendations** — automated franchise-style analyst reports

---

## Running the App

```bash
# Install dependencies
pip install -r requirements.txt

# Launch the Streamlit dashboard
streamlit run app.py
```

---

## Tech Stack

| Tool | Usage |
|------|-------|
| **Python 3.10+** | Core language |
| **Pandas / NumPy** | Data wrangling |
| **Plotly** | Interactive charts (simple_white theme) |
| **Streamlit** | Multi-page dashboard |
| **Matplotlib / Seaborn** | Notebook visualisations |
| **Jupyter** | Analytical notebooks |

---

## Resume Framing

> *"Built IPL Insights, a franchise analytics and player scouting platform using Python, Pandas, Plotly, and Streamlit. Analysed 236,000+ ball-by-ball records across 16 IPL seasons to generate strategic insights on batting phase performance, bowling economy control, venue-specific patterns, and auction target identification. Designed an impact scoring model to rank all-rounders and surface undervalued players for franchise decision-makers."*

---

## Visual Design

- Background: `#F7F6F2` (warm off-white)
- Primary: `#3B6EA5` (franchise blue)
- Secondary: `#C07D2B` (amber highlight)
- Success: `#3B6D45` (cricket green)
- All charts use Plotly `simple_white` template
- No neon colours — executive report aesthetic throughout

---

*Data covers IPL seasons 2008–2023. For production use, replace with official Cricsheet or Kaggle IPL datasets.*
