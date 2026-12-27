# ATP tennis analysis with SQL

Five questions about men's professional tennis, answered with SQL on about 199,000 ATP matches from 1968 to June 2026.

I follow tennis and know the players, so I could check whether each result made sense.

## Questions and answers

| # | Question | Answer | SQL used |
|---|---|---|---|
| 1 | [Who has the most wins on clay?](01_clay_wins.sql) | Guillermo Vilas (668), then Manuel Orantes (575) and Rafael Nadal (488) | JOIN, GROUP BY |
| 2 | [How do the top winners split by surface?](02_wins_by_surface.sql) | Jimmy Connors leads overall (1,279). 71% of Vilas' wins were on clay; Federer has the most hard-court wins of the ten (794) | CASE |
| 3 | [How often does the better-ranked player win?](03_favourites.sql) | About 2 times out of 3 on every surface (65.5% on clay, 66.2% on carpet) | CASE, percentages |
| 4 | [Who has the best win rate on clay?](04_clay_win_pct.sql) | Rafael Nadal: 90.2% in 541 matches (minimum 100 matches) | CTE, UNION ALL, HAVING |
| 5 | [Who won the most matches each year?](05_most_wins_per_year.sql) | For example Vilas in 1977 (131) and Federer in 2006 (92). Ties are kept: 1971 has three players on 85 | CTEs, RANK() window function |

## Data

SQLite database with three tables:

| Table | Rows | Content |
|---|---|---|
| `matches` | 199,389 | ATP matches since 1968 |
| `players` | 66,912 | Name, country, date of birth, playing hand |
| `rankings` | 2,388,782 | Rankings since 2000 (not used in these queries yet) |

## Limits of the data

- Matches before 1968 are missing, so careers that started earlier (Ken Rosewall, Manuel Santana) are incomplete.
- Some older matches have no surface. For example, Connors' wins by surface add up to 1,247, not 1,279.
- Matches before August 1973 have no player ranking, so they are not in question 3.
- Walkovers are counted as matches.
- 2026 is not a full season: the data ends with Roland Garros.

## Run it

```
pip install pandas
python load_tennis.py
```

The script downloads the data and creates `tennis.db`. Open it in [DB Browser for SQLite](https://sqlitebrowser.org/) and run the `.sql` files.

## Next steps

- Power BI dashboard
- Model that predicts the winner of a match

## Credits

Data by [Jeff Sackmann / Tennis Abstract](https://github.com/JeffSackmann), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), from this [archive on Hugging Face](https://huggingface.co/datasets/Aneeshers/tennis-sackmann-archive). For non-commercial use only.

Built with AI assistance. I completed the queries, ran them and checked the results.
