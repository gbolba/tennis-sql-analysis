-- Who has the most wins on clay?
SELECT
    p.first_name,
    p.last_name,
    COUNT(*) AS clay_wins
FROM matches AS m
JOIN players AS p
    ON m.winner_id = p.player_id
WHERE m.surface = 'Clay'
GROUP BY p.player_id, p.first_name, p.last_name
ORDER BY clay_wins DESC
LIMIT 20;
