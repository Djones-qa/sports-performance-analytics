-- Sports Performance Analytics — SQL Query Library
-- Run against data/sports.db using SQLite

-- 1. Top 10 scorers
SELECT p.name, p.team, p.position,
       g.points_per_game, g.assists_per_game,
       g.rebounds_per_game, g.fg_percentage
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
ORDER BY g.points_per_game DESC
LIMIT 10;

-- 2. Team payroll analysis
SELECT team,
       ROUND(SUM(salary_millions), 2) as total_payroll,
       COUNT(*) as roster_size,
       ROUND(AVG(salary_millions), 2) as avg_salary,
       ROUND(MAX(salary_millions), 2) as max_salary
FROM players
GROUP BY team
ORDER BY total_payroll DESC;

-- 3. Best three point shooters
SELECT p.name, p.team, p.position,
       g.three_point_percentage,
       g.fg_percentage,
       g.points_per_game
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
WHERE g.three_point_percentage > 0.37
ORDER BY g.three_point_percentage DESC
LIMIT 10;

-- 4. Average stats by position
SELECT p.position,
       COUNT(*) as player_count,
       ROUND(AVG(g.points_per_game), 2) as avg_points,
       ROUND(AVG(g.rebounds_per_game), 2) as avg_rebounds,
       ROUND(AVG(g.assists_per_game), 2) as avg_assists,
       ROUND(AVG(g.fg_percentage), 3) as avg_fg_pct,
       ROUND(AVG(p.salary_millions), 2) as avg_salary
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
GROUP BY p.position
ORDER BY avg_points DESC;

-- 5. Best value contracts (points per million)
SELECT p.name, p.team, p.position,
       p.salary_millions,
       g.points_per_game,
       ROUND(g.points_per_game / p.salary_millions, 3) as pts_per_million
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
ORDER BY pts_per_million DESC
LIMIT 10;

-- 6. High plus minus players
SELECT p.name, p.team, p.position,
       g.plus_minus, g.points_per_game,
       g.minutes_per_game
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
WHERE g.plus_minus > 5
ORDER BY g.plus_minus DESC;

-- 7. Team performance summary
SELECT t.team, t.wins, t.losses, t.win_pct,
       ROUND(t.avg_points, 2) as avg_points,
       ROUND(t.total_payroll, 2) as payroll
FROM team_stats t
ORDER BY t.wins DESC;

-- 8. Young stars under 25
SELECT p.name, p.team, p.position, p.age,
       g.points_per_game, g.assists_per_game,
       g.rebounds_per_game, p.salary_millions
FROM players p
JOIN game_stats g ON p.player_id = g.player_id
WHERE p.age < 25
ORDER BY g.points_per_game DESC
LIMIT 10;
