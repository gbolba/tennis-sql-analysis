-- SELECT
--     p.first_name,
--     p.last_name,
--     COUNT(*) AS clay_wins
-- FROM matches AS m
-- JOIN players AS p
--     ON m.winner_id = p.player_id
-- WHERE m.surface = 'Clay'
-- GROUP BY p.player_id, p.first_name, p.last_name
-- ORDER BY clay_wins DESC
-- LIMIT 20;


-- SELECT
--     p.first_name,
--     p.last_name,
--     COUNT(*) AS total_wins,
--     SUM(CASE WHEN m.surface = 'Clay' THEN 1 ELSE 0 END) AS clay,
--     SUM(CASE WHEN m.surface = 'Grass' THEN 1 ELSE 0 END) AS grass,
--     SUM(CASE WHEN m.surface = 'Hard' THEN 1 ELSE 0 END) AS hard,
--     SUM(CASE WHEN m.surface = 'Carpet' THEN 1 ELSE 0 END) AS carpet
-- FROM matches AS m
-- JOIN players AS p
--     ON m.winner_id = p.player_id
-- GROUP BY p.player_id
-- ORDER BY total_wins DESC
-- LIMIT 10;


-- SELECT
--     surface,
--     COUNT(*) AS total_matches,
--     SUM(CASE WHEN winner_rank < loser_rank THEN 1 ELSE 0 END) AS higher_ranked_wins,
--     ROUND(100.0 * SUM(CASE WHEN winner_rank < loser_rank THEN 1 ELSE 0 END) / COUNT(*), 2) AS win_pct
-- FROM matches
-- WHERE winner_rank IS NOT NULL
--   AND loser_rank IS NOT NULL
-- GROUP BY surface
-- ORDER BY win_pct DESC;

WITH clay_matches AS (
    SELECT winner_id AS player_id, 1 AS won
    FROM matches
    WHERE surface = 'Clay'

    UNION ALL

    SELECT loser_id AS player_id, 0 AS won
    FROM matches
    WHERE surface = 'Clay'
)
SELECT
    p.first_name,
    p.last_name,
    COUNT(*) AS total_matches,
    SUM(cm.won) AS wins,
    ROUND(100.0 * SUM(cm.won) / COUNT(*), 2) AS win_pct
FROM clay_matches AS cm
JOIN players AS p
    ON cm.player_id = p.player_id
GROUP BY p.player_id, p.first_name, p.last_name
HAVING COUNT(*) >= 50
ORDER BY win_pct DESC
LIMIT 10;