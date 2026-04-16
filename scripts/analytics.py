"""
Sports performance analytics — calculations and insights.
"""
import pandas as pd
import numpy as np
import sqlite3


def get_top_scorers(game_stats_df: pd.DataFrame,
                    players_df: pd.DataFrame,
                    top_n: int = 10) -> pd.DataFrame:
    """Return top N scorers with player details."""
    merged = players_df.merge(game_stats_df, on="player_id")
    return merged.nlargest(top_n, "points_per_game")[
        ["name", "team", "position", "points_per_game",
         "rebounds_per_game", "assists_per_game", "fg_percentage"]
    ].reset_index(drop=True)


def get_efficiency_rating(game_stats_df: pd.DataFrame,
                          players_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate Player Efficiency Rating (PER) simplified."""
    merged = players_df.merge(game_stats_df, on="player_id")
    merged["per"] = (
        merged["points_per_game"] +
        merged["rebounds_per_game"] +
        merged["assists_per_game"] +
        merged["steals_per_game"] +
        merged["blocks_per_game"] -
        merged["turnovers_per_game"]
    ).round(2)
    return merged[["name", "team", "position", "per",
                   "points_per_game", "minutes_per_game"]].sort_values(
        "per", ascending=False
    ).reset_index(drop=True)


def get_value_players(players_df: pd.DataFrame,
                      game_stats_df: pd.DataFrame) -> pd.DataFrame:
    """Find best value players — high performance low salary."""
    merged = players_df.merge(game_stats_df, on="player_id")
    merged["per"] = (
        merged["points_per_game"] +
        merged["rebounds_per_game"] +
        merged["assists_per_game"] -
        merged["turnovers_per_game"]
    ).round(2)
    merged["value_score"] = (
        merged["per"] / merged["salary_millions"]
    ).round(3)
    return merged.nlargest(10, "value_score")[
        ["name", "team", "position", "per",
         "salary_millions", "value_score"]
    ].reset_index(drop=True)


def get_position_averages(players_df: pd.DataFrame,
                          game_stats_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate average stats by position."""
    merged = players_df.merge(game_stats_df, on="player_id")
    return merged.groupby("position").agg(
        avg_points=("points_per_game", "mean"),
        avg_rebounds=("rebounds_per_game", "mean"),
        avg_assists=("assists_per_game", "mean"),
        avg_salary=("salary_millions", "mean"),
        player_count=("player_id", "count"),
    ).round(2).reset_index()


def run_sql_queries(db_path: str = "data/sports.db") -> dict:
    """Run business SQL queries against the SQLite database."""
    conn = sqlite3.connect(db_path)
    queries = {
        "top_5_scorers": """
            SELECT p.name, p.team, p.position,
                   g.points_per_game, g.assists_per_game,
                   g.rebounds_per_game
            FROM players p
            JOIN game_stats g ON p.player_id = g.player_id
            ORDER BY g.points_per_game DESC
            LIMIT 5
        """,
        "team_payroll": """
            SELECT team, ROUND(SUM(salary_millions), 2) as total_payroll,
                   COUNT(*) as players,
                   ROUND(AVG(salary_millions), 2) as avg_salary
            FROM players
            GROUP BY team
            ORDER BY total_payroll DESC
        """,
        "best_shooters": """
            SELECT p.name, p.team, p.position,
                   g.fg_percentage, g.three_point_percentage,
                   g.ft_percentage, g.points_per_game
            FROM players p
            JOIN game_stats g ON p.player_id = g.player_id
            WHERE g.three_point_percentage > 0.37
            ORDER BY g.three_point_percentage DESC
            LIMIT 10
        """,
        "position_stats": """
            SELECT p.position,
                   ROUND(AVG(g.points_per_game), 2) as avg_points,
                   ROUND(AVG(g.rebounds_per_game), 2) as avg_rebounds,
                   ROUND(AVG(g.assists_per_game), 2) as avg_assists,
                   COUNT(*) as player_count
            FROM players p
            JOIN game_stats g ON p.player_id = g.player_id
            GROUP BY p.position
            ORDER BY avg_points DESC
        """,
        "high_value_contracts": """
            SELECT p.name, p.team, p.position,
                   p.salary_millions,
                   g.points_per_game,
                   ROUND(g.points_per_game / p.salary_millions, 3)
                   as points_per_million
            FROM players p
            JOIN game_stats g ON p.player_id = g.player_id
            ORDER BY points_per_million DESC
            LIMIT 10
        """,
    }
    results = {}
    for name, query in queries.items():
        results[name] = pd.read_sql_query(query, conn)
    conn.close()
    return results
