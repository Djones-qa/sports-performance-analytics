"""
Sports analytics visualizations using Matplotlib and Seaborn.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

sns.set_theme(style="darkgrid")
os.makedirs("visuals", exist_ok=True)

COLORS = {
    "blue": "#1B4F8A",
    "green": "#2ECC71",
    "red": "#E74C3C",
    "orange": "#F39C12",
    "purple": "#9B59B6",
    "gray": "#95A5A6",
}


def save(fig, name):
    path = f"visuals/{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def plot_top_scorers(game_stats_df, players_df):
    """Bar chart — top 10 scorers."""
    merged = players_df.merge(game_stats_df, on="player_id")
    top = merged.nlargest(10, "points_per_game")
    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.barh(top["name"], top["points_per_game"],
                   color=COLORS["blue"], alpha=0.85)
    for bar, val in zip(bars, top["points_per_game"]):
        ax.text(val + 0.1, bar.get_y() + bar.get_height() / 2,
                f"{val}", va="center", fontsize=9, fontweight="bold")
    ax.set_title("Top 10 Scorers — Points Per Game",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Points Per Game")
    return save(fig, "01_top_scorers")


def plot_position_comparison(players_df, game_stats_df):
    """Grouped bar — avg stats by position."""
    merged = players_df.merge(game_stats_df, on="player_id")
    pos_avg = merged.groupby("position")[
        ["points_per_game", "rebounds_per_game", "assists_per_game"]
    ].mean().round(2)
    fig, ax = plt.subplots(figsize=(12, 6))
    x = range(len(pos_avg))
    w = 0.25
    ax.bar([i - w for i in x], pos_avg["points_per_game"],
           w, label="Points", color=COLORS["blue"], alpha=0.85)
    ax.bar(x, pos_avg["rebounds_per_game"],
           w, label="Rebounds", color=COLORS["green"], alpha=0.85)
    ax.bar([i + w for i in x], pos_avg["assists_per_game"],
           w, label="Assists", color=COLORS["orange"], alpha=0.85)
    ax.set_title("Average Stats by Position",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(pos_avg.index)
    ax.legend()
    return save(fig, "02_position_comparison")


def plot_salary_vs_performance(players_df, game_stats_df):
    """Scatter plot — salary vs points per game."""
    merged = players_df.merge(game_stats_df, on="player_id")
    fig, ax = plt.subplots(figsize=(12, 7))
    colors = [COLORS["blue"] if s else COLORS["gray"]
              for s in merged["is_starter"]]
    ax.scatter(merged["salary_millions"], merged["points_per_game"],
               c=colors, alpha=0.6, s=60)
    z = np.polyfit(merged["salary_millions"], merged["points_per_game"], 1)
    p = np.poly1d(z)
    x_line = np.linspace(merged["salary_millions"].min(),
                         merged["salary_millions"].max(), 100)
    ax.plot(x_line, p(x_line), "--", color=COLORS["red"],
            linewidth=2, label="Trend line")
    ax.set_title("Salary vs Points Per Game",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Salary ($ Millions)")
    ax.set_ylabel("Points Per Game")
    from matplotlib.patches import Patch
    legend = [Patch(color=COLORS["blue"], label="Starter"),
              Patch(color=COLORS["gray"], label="Bench")]
    ax.legend(handles=legend)
    return save(fig, "03_salary_vs_performance")


def plot_team_wins(team_stats_df):
    """Bar chart — team win totals."""
    sorted_df = team_stats_df.sort_values("wins", ascending=True)
    colors = [COLORS["green"] if w >= 50 else
              COLORS["orange"] if w >= 40 else
              COLORS["red"] for w in sorted_df["wins"]]
    fig, ax = plt.subplots(figsize=(12, 7))
    bars = ax.barh(sorted_df["team"], sorted_df["wins"],
                   color=colors, alpha=0.85)
    ax.axvline(x=41, color=COLORS["gray"], linestyle="--",
               linewidth=2, label=".500 mark")
    for bar, val in zip(bars, sorted_df["wins"]):
        ax.text(val + 0.3, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=9, fontweight="bold")
    ax.set_title("Team Win Totals — 82 Game Season",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Wins")
    ax.legend()
    return save(fig, "04_team_wins")


def plot_shooting_efficiency(game_stats_df, players_df):
    """Scatter — FG% vs 3PT% bubble chart."""
    merged = players_df.merge(game_stats_df, on="player_id")
    fig, ax = plt.subplots(figsize=(12, 7))
    scatter = ax.scatter(
        merged["fg_percentage"],
        merged["three_point_percentage"],
        s=merged["points_per_game"] * 15,
        c=merged["points_per_game"],
        cmap="Blues", alpha=0.7
    )
    plt.colorbar(scatter, label="Points Per Game")
    ax.set_title("Shooting Efficiency — FG% vs 3PT%\n(bubble size = points per game)",
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_xlabel("Field Goal Percentage")
    ax.set_ylabel("Three Point Percentage")
    return save(fig, "05_shooting_efficiency")


def plot_age_vs_performance(players_df, game_stats_df):
    """Line chart — average points by age."""
    merged = players_df.merge(game_stats_df, on="player_id")
    age_perf = merged.groupby("age")["points_per_game"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(age_perf["age"], age_perf["points_per_game"],
            color=COLORS["blue"], linewidth=2.5, marker="o", markersize=5)
    ax.fill_between(age_perf["age"], age_perf["points_per_game"],
                    alpha=0.15, color=COLORS["blue"])
    ax.set_title("Average Points Per Game by Player Age",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Age")
    ax.set_ylabel("Avg Points Per Game")
    return save(fig, "06_age_vs_performance")


def plot_payroll_vs_wins(team_stats_df):
    """Scatter — payroll vs wins."""
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.scatter(team_stats_df["total_payroll"], team_stats_df["wins"],
               color=COLORS["blue"], s=120, alpha=0.8)
    for _, row in team_stats_df.iterrows():
        ax.annotate(row["team"],
                    (row["total_payroll"], row["wins"]),
                    textcoords="offset points",
                    xytext=(5, 5), fontsize=8)
    z = np.polyfit(team_stats_df["total_payroll"],
                   team_stats_df["wins"], 1)
    p = np.poly1d(z)
    x_line = np.linspace(team_stats_df["total_payroll"].min(),
                         team_stats_df["total_payroll"].max(), 100)
    ax.plot(x_line, p(x_line), "--", color=COLORS["red"],
            linewidth=2, label="Trend line")
    ax.set_title("Team Payroll vs Win Total",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Total Payroll ($ Millions)")
    ax.set_ylabel("Wins")
    ax.legend()
    return save(fig, "07_payroll_vs_wins")
