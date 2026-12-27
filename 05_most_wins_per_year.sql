-- SELECT
--     strftime('%Y', tourney_date) AS year,
--     winner_id,
--     COUNT(*) AS wins
-- FROM matches
-- WHERE tourney_date >= '1968-01-01'
-- GROUP BY year, winner_id
-- ORDER BY year, wins DESC;

WITH yearly_wins AS (
    SELECT
        strftime('%Y', tourney_date) AS year,
        winner_id,
        COUNT(*) AS wins
    FROM matches
    WHERE tourney_date >= '1968-01-01'
    GROUP BY year, winner_id
),
ranked AS (
    SELECT
        year,
        winner_id,
        wins,
        RANK() OVER (PARTITION BY year ORDER BY wins DESC) AS rn
    FROM yearly_wins
)
SELECT
    r.year,
    p.first_name,
    p.last_name,
    r.wins
FROM ranked AS r
JOIN players AS p
    ON r.winner_id = p.player_id
WHERE r.rn = 1
ORDER BY r.year;