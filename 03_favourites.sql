-- How often does the better-ranked player win, by surface?

SELECT
    surface,
    COUNT(*) AS matches,
    SUM(CASE WHEN winner_rank < loser_rank THEN 1 ELSE 0 END) AS favourite_wins,
    ROUND(100.0 * SUM(CASE WHEN winner_rank < loser_rank THEN 1 ELSE 0 END) / COUNT(*), 1) AS favourite_win_pct
FROM matches
WHERE surface IS NOT NULL
  AND winner_rank IS NOT NULL
  AND loser_rank IS NOT NULL
GROUP BY surface
ORDER BY favourite_win_pct DESC;
