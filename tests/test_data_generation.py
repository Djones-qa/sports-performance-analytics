"""
Tests for data generation accuracy and integrity.
"""
import pytest
import pandas as pd
import sys, os
sys.path.insert(0, os.path.abspath("."))
from scripts.data_generator import (
    generate_players, generate_game_stats,
    generate_team_stats, save_to_sqlite, save_to_csv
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


class TestPlayerGeneration:

    def test_correct_player_count(self, players):
        assert len(players) == 75

    def test_player_ids_are_unique(self, players):
        assert players["player_id"].nunique() == 75

    def test_age_within_valid_range(self, players):
        assert players["age"].between(19, 38).all()

    def test_position_values_are_valid(self, players):
        valid = {"PG", "SG", "SF", "PF", "C"}
        assert set(players["position"].unique()).issubset(valid)

    def test_salary_is_positive(self, players):
        assert (players["salary_millions"] > 0).all()

    def test_team_values_are_valid(self, players):
        from scripts.data_generator import TEAMS
        assert set(players["team"].unique()).issubset(set(TEAMS))

    def test_no_null_values_in_players(self, players):
        assert players.isnull().sum().sum() == 0

    def test_is_starter_is_boolean(self, players):
        assert players["is_starter"].dtype == bool


class TestGameStatsGeneration:

    def test_game_stats_count_matches_players(self, players, game_stats):
        assert len(game_stats) == len(players)

    def test_fg_percentage_within_range(self, game_stats):
        assert game_stats["fg_percentage"].between(0, 1).all()

    def test_three_point_pct_within_range(self, game_stats):
        assert game_stats["three_point_percentage"].between(0, 1).all()

    def test_ft_percentage_within_range(self, game_stats):
        assert game_stats["ft_percentage"].between(0, 1).all()

    def test_points_are_non_negative(self, game_stats):
        assert (game_stats["points_per_game"] >= 0).all()

    def test_rebounds_are_non_negative(self, game_stats):
        assert (game_stats["rebounds_per_game"] >= 0).all()

    def test_games_played_within_season(self, game_stats):
        assert game_stats["games_played"].between(40, 82).all()


class TestTeamStats:

    def test_team_stats_has_all_teams(self, team_stats):
        assert len(team_stats) == 15

    def test_wins_within_valid_range(self, team_stats):
        assert team_stats["wins"].between(0, 82).all()

    def test_wins_plus_losses_equals_82(self, team_stats):
        assert ((team_stats["wins"] + team_stats["losses"]) == 82).all()

    def test_win_pct_within_range(self, team_stats):
        assert team_stats["win_pct"].between(0, 1).all()
