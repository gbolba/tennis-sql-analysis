-- How do the top 10 winners split by surface?

SELECT
    p.first_name,
    p.last_name,
    COUNT(*) AS total_wins,
    SUM(CASE WHEN m.surface = 'Clay' THEN 1 ELSE 0 END) AS clay,
    SUM(CASE WHEN m.surface = 'Grass' THEN 1 ELSE 0 END) AS grass,
    SUM(CASE WHEN m.surface = 'Hard' THEN 1 ELSE 0 END) AS hard,
    SUM(CASE WHEN m.surface = 'Carpet' THEN 1 ELSE 0 END) AS carpet
FROM matches AS m
JOIN players AS p
    ON m.winner_id = p.player_id
GROUP BY p.player_id
ORDER BY total_wins DESC
LIMIT 10;
