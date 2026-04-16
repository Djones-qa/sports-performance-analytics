"""
Main runner — generates data, runs analytics, creates visuals.
"""
from scripts.data_generator import (
    generate_players, generate_game_stats,
    generate_team_stats, save_to_sqlite, save_to_csv
)
from scripts.analytics import (
    get_top_scorers, get_efficiency_rating,
    get_value_players, get_position_averages, run_sql_queries
)
from scripts.visualizations import (
    plot_top_scorers, plot_position_comparison,
    plot_salary_vs_performance, plot_team_wins,
    plot_shooting_efficiency, plot_age_vs_performance,
    plot_payroll_vs_wins
)


def main():
    print("Generating data...")
    players = generate_players(75)
    game_stats = generate_game_stats(players)
    team_stats = generate_team_stats(players, game_stats)

    print("Saving to CSV and SQLite...")
    save_to_csv(players, game_stats, team_stats)
    save_to_sqlite(players, game_stats, team_stats)

    print("\nTop 5 Scorers:")
    print(get_top_scorers(game_stats, players, 5).to_string(index=False))

    print("\nTop 5 Value Players:")
    print(get_value_players(players, game_stats).head(5).to_string(index=False))

    print("\nPosition Averages:")
    print(get_position_averages(players, game_stats).to_string(index=False))

    print("\nRunning SQL queries...")
    results = run_sql_queries()
    for name, df in results.items():
        print(f"\n--- {name} ---")
        print(df.to_string(index=False))

    print("\nGenerating charts...")
    plot_top_scorers(game_stats, players)
    plot_position_comparison(players, game_stats)
    plot_salary_vs_performance(players, game_stats)
    plot_team_wins(team_stats)
    plot_shooting_efficiency(game_stats, players)
    plot_age_vs_performance(players, game_stats)
    plot_payroll_vs_wins(team_stats)

    print("\nDone! Check visuals/ folder for charts.")


if __name__ == "__main__":
    main()
