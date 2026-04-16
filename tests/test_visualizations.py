"""
Tests for chart generation and visualization outputs.
"""
import pytest
import os
import sys
import matplotlib
matplotlib.use("Agg")
sys.path.insert(0, os.path.abspath("."))
from scripts.data_generator import (
    generate_players, generate_game_stats, generate_team_stats
)
from scripts.visualizations import (
    plot_top_scorers, plot_position_comparison,
    plot_salary_vs_performance, plot_team_wins,
    plot_shooting_efficiency, plot_age_vs_performance,
    plot_payroll_vs_wins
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


class TestChartGeneration:

    def test_top_scorers_chart_created(self, game_stats, players):
        path = plot_top_scorers(game_stats, players)
        assert os.path.exists(path)
        assert os.path.getsize(path) > 0

    def test_position_comparison_chart_created(self, players, game_stats):
        path = plot_position_comparison(players, game_stats)
        assert os.path.exists(path)

    def test_salary_performance_chart_created(self, players, game_stats):
        path = plot_salary_vs_performance(players, game_stats)
        assert os.path.exists(path)

    def test_team_wins_chart_created(self, team_stats):
        path = plot_team_wins(team_stats)
        assert os.path.exists(path)

    def test_shooting_efficiency_chart_created(self, game_stats, players):
        path = plot_shooting_efficiency(game_stats, players)
        assert os.path.exists(path)

    def test_age_performance_chart_created(self, players, game_stats):
        path = plot_age_vs_performance(players, game_stats)
        assert os.path.exists(path)

    def test_payroll_wins_chart_created(self, team_stats):
        path = plot_payroll_vs_wins(team_stats)
        assert os.path.exists(path)

    def test_all_charts_are_png(self):
        charts = [f for f in os.listdir("visuals") if f.endswith(".png")]
        assert len(charts) >= 7

    def test_all_chart_files_non_empty(self):
        for f in os.listdir("visuals"):
            if f.endswith(".png"):
                assert os.path.getsize(f"visuals/{f}") > 0
