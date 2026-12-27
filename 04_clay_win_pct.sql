-- Who has the best win rate on clay? (minimum 100 matches)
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
    ROUND(100.0 * SUM(cm.won) / COUNT(*), 1) AS win_pct
FROM clay_matches AS cm
JOIN players AS p
    ON cm.player_id = p.player_id
GROUP BY p.player_id, p.first_name, p.last_name
HAVING COUNT(*) >= 100
ORDER BY win_pct DESC
LIMIT 10;
