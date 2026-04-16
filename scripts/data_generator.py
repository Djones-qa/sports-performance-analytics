"""
Generates realistic sports performance data for
NBA-style basketball analytics.
"""
import pandas as pd
import numpy as np
from faker import Faker
import random
import sqlite3
import os

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

TEAMS = [
    "Lakers", "Celtics", "Bulls", "Warriors", "Heat",
    "Nets", "Suns", "Bucks", "76ers", "Nuggets",
    "Clippers", "Mavs", "Spurs", "Raptors", "Knicks"
]

POSITIONS = ["PG", "SG", "SF", "PF", "C"]


def generate_players(num_players: int = 75) -> pd.DataFrame:
    """Generate realistic player roster data."""
    records = []
    for i in range(1, num_players + 1):
        position = random.choice(POSITIONS)
        height_map = {"PG": 74, "SG": 76, "SF": 78, "PF": 80, "C": 83}
        base_height = height_map[position]
        records.append({
            "player_id": i,
            "name": fake.name(),
            "team": random.choice(TEAMS),
            "position": position,
            "age": random.randint(19, 38),
            "height_inches": base_height + random.randint(-2, 2),
            "weight_lbs": random.randint(180, 280),
            "years_experience": random.randint(0, 18),
            "salary_millions": round(random.uniform(1.0, 45.0), 2),
            "is_starter": random.choice([True, False]),
        })
    return pd.DataFrame(records)


def generate_game_stats(players_df: pd.DataFrame,
                        num_games: int = 82) -> pd.DataFrame:
    """Generate per-game statistics for each player."""
    records = []
    for _, player in players_df.iterrows():
        is_starter = player["is_starter"]
        position = player["position"]

        # Position-based stat tendencies
        pts_base = 18 if is_starter else 9
        reb_base = {"C": 9, "PF": 7, "SF": 5, "SG": 4, "PG": 4}[position]
        ast_base = {"PG": 7, "SG": 4, "SF": 3, "PF": 2, "C": 2}[position]

        games_played = random.randint(40, num_games)

        records.append({
            "player_id": int(player["player_id"]),
            "games_played": games_played,
            "games_started": games_played if is_starter else random.randint(0, 10),
            "minutes_per_game": round(random.uniform(12, 36) if is_starter
                                      else random.uniform(8, 22), 1),
            "points_per_game": round(max(0, np.random.normal(pts_base, 4)), 1),
            "rebounds_per_game": round(max(0, np.random.normal(reb_base, 2)), 1),
            "assists_per_game": round(max(0, np.random.normal(ast_base, 1.5)), 1),
            "steals_per_game": round(max(0, np.random.normal(1.2, 0.5)), 1),
            "blocks_per_game": round(max(0, np.random.normal(0.8, 0.4)), 1),
            "turnovers_per_game": round(max(0, np.random.normal(2.0, 0.8)), 1),
            "fg_percentage": round(random.uniform(0.38, 0.58), 3),
            "three_point_percentage": round(random.uniform(0.28, 0.42), 3),
            "ft_percentage": round(random.uniform(0.65, 0.92), 3),
            "plus_minus": round(np.random.normal(2 if is_starter else -2, 5), 1),
        })
    return pd.DataFrame(records)


def generate_team_stats(players_df: pd.DataFrame,
                        game_stats_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate player stats to team level."""
    merged = players_df.merge(game_stats_df, on="player_id")
    team_stats = merged.groupby("team").agg(
        total_players=("player_id", "count"),
        avg_points=("points_per_game", "mean"),
        avg_rebounds=("rebounds_per_game", "mean"),
        avg_assists=("assists_per_game", "mean"),
        avg_fg_pct=("fg_percentage", "mean"),
        avg_salary=("salary_millions", "mean"),
        total_payroll=("salary_millions", "sum"),
    ).reset_index()
    team_stats["avg_points"] = team_stats["avg_points"].round(2)
    team_stats["avg_rebounds"] = team_stats["avg_rebounds"].round(2)
    team_stats["avg_assists"] = team_stats["avg_assists"].round(2)
    team_stats["avg_fg_pct"] = team_stats["avg_fg_pct"].round(3)
    team_stats["avg_salary"] = team_stats["avg_salary"].round(2)
    team_stats["total_payroll"] = team_stats["total_payroll"].round(2)

    # Add simulated win/loss record
    np.random.seed(42)
    team_stats["wins"] = np.random.randint(25, 65, len(team_stats))
    team_stats["losses"] = 82 - team_stats["wins"]
    team_stats["win_pct"] = (team_stats["wins"] / 82).round(3)
    return team_stats


def save_to_sqlite(players_df: pd.DataFrame,
                   game_stats_df: pd.DataFrame,
                   team_stats_df: pd.DataFrame,
                   db_path: str = "data/sports.db"):
    """Save all DataFrames to SQLite database."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(db_path)
    players_df.to_sql("players", conn, if_exists="replace", index=False)
    game_stats_df.to_sql("game_stats", conn, if_exists="replace", index=False)
    team_stats_df.to_sql("team_stats", conn, if_exists="replace", index=False)
    conn.close()
    return db_path


def save_to_csv(players_df, game_stats_df, team_stats_df):
    """Save all DataFrames to CSV files."""
    os.makedirs("data", exist_ok=True)
    players_df.to_csv("data/players.csv", index=False)
    game_stats_df.to_csv("data/game_stats.csv", index=False)
    team_stats_df.to_csv("data/team_stats.csv", index=False)
    print("CSVs saved!")
