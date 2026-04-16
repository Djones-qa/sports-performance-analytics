"""
Tests for analytics calculations accuracy.
"""
import pytest
import pandas as pd
import sys, os
sys.path.insert(0, os.path.abspath("."))
from scripts.data_generator import (
    generate_players, generate_game_stats,
    generate_team_stats, save_to_sqlite
)
from scripts.analytics import (
    get_top_scorers, get_efficiency_rating,
    get_value_players, get_position_averages,
    run_sql_queries
)


@pytest.fixture(scope="module")
def players():
    return generate_players(75)


@pytest.fixture(scope="module")
def game_stats(players):
    return generate_game_stats(players)


@pytest.fixture(scope="module")
def team_stats(players, game_stats):
    return generate_team_stats(players, game_stats)


@pytest.fixture(scope="module")
def db(players, game_stats, team_stats):
    save_to_sqlite(players, game_stats, team_stats)
    return "data/sports.db"


class TestTopScorers:

    def test_returns_correct_count(self, game_stats, players):
        result = get_top_scorers(game_stats, players, 10)
        assert len(result) == 10

    def test_sorted_by_points_descending(self, game_stats, players):
        result = get_top_scorers(game_stats, players, 10)
        pts = result["points_per_game"].tolist()
        assert pts == sorted(pts, reverse=True)

    def test_has_required_columns(self, game_stats, players):
        result = get_top_scorers(game_stats, players, 5)
        required = ["name", "team", "position",
                    "points_per_game", "fg_percentage"]
        for col in required:
            assert col in result.columns


class TestEfficiencyRating:

    def test_per_column_exists(self, game_stats, players):
        result = get_efficiency_rating(game_stats, players)
        assert "per" in result.columns

    def test_per_values_are_positive(self, game_stats, players):
        result = get_efficiency_rating(game_stats, players)
        assert (result["per"] >= 0).all()

    def test_sorted_by_per_descending(self, game_stats, players):
        result = get_efficiency_rating(game_stats, players)
        per = result["per"].tolist()
        assert per == sorted(per, reverse=True)


class TestValuePlayers:

    def test_returns_10_players(self, players, game_stats):
        result = get_value_players(players, game_stats)
        assert len(result) == 10

    def test_value_score_is_positive(self, players, game_stats):
        result = get_value_players(players, game_stats)
        assert (result["value_score"] > 0).all()

    def test_has_salary_column(self, players, game_stats):
        result = get_value_players(players, game_stats)
        assert "salary_millions" in result.columns


class TestPositionAverages:

    def test_returns_5_positions(self, players, game_stats):
        result = get_position_averages(players, game_stats)
        assert len(result) == 5

    def test_avg_points_is_positive(self, players, game_stats):
        result = get_position_averages(players, game_stats)
        assert (result["avg_points"] > 0).all()


class TestSQLQueries:

    def test_sql_returns_all_query_keys(self, db):
        results = run_sql_queries(db)
        expected = ["top_5_scorers", "team_payroll",
                    "best_shooters", "position_stats",
                    "high_value_contracts"]
        for key in expected:
            assert key in results

    def test_top_scorers_returns_5_rows(self, db):
        results = run_sql_queries(db)
        assert len(results["top_5_scorers"]) == 5

    def test_team_payroll_returns_all_teams(self, db):
        results = run_sql_queries(db)
        assert len(results["team_payroll"]) == 15

    def test_position_stats_returns_5_positions(self, db):
        results = run_sql_queries(db)
        assert len(results["position_stats"]) == 5
