T20I Match Win Probability Analytics

An end-to-end analysis of 5,747 T20 International matches using SQL, statistics and Power BI. The project asks whether winning the toss or batting first gives a team an advantage, how first-innings scores have changed since 2005, and how well early-innings performance (powerplay runs) relates to the chance of winning.

Dashboard preview

Questions
Does winning the toss give a team an advantage?
Does batting first give a team an advantage?
How have first-innings scores changed from 2005 to 2025?
How does the win probability of the team batting first change with its powerplay runs?
Key findings
Metric	Result
Matches analysed	5,747
Average first-innings score	137.09
Batting-first win rate	49.99%
Toss-winner win rate	50.74%
Neither the toss nor batting first gives a clear advantage. Both win rates sit very close to 50%. With roughly 5,700 matches, the 95% margin of error on a win rate is about 1.3 percentage points, so a gap of 0.74 points is within what chance alone can produce.
Predicted win probability for the team batting first rises as its powerplay runs rise. The right end of that chart is less reliable, because very high powerplay totals are rare.
Average first-innings scores are lower in recent years than in the early years of the data. This should not be read as batting getting weaker (see Limitations).
What the project includes
Data cleaning of the raw match data, completed before analysis.
SQL analysis of match results, toss decisions, venues, teams and first-innings scores.
Statistical hypothesis testing on toss and batting-order effects.
A basic win-probability model using powerplay runs and match information.
A one-page Power BI dashboard that brings the results together.
Dashboard
KPI cards: matches, average first-innings score, batting-first win %, toss-winner win %
Charts: matches won by team, average first-innings score by year, average predicted win probability by powerplay runs
Slicers: first-innings team and venue, so any team or ground can be explored
Limitations
Small samples in the early years. The first few years of the data have few matches, so their yearly averages are unreliable.
The mix of teams changed. Many associate nations began playing T20Is over time, so a falling average score can reflect who is playing, not how well teams bat.
The model is basic. It does not include factors such as pitch, weather or player quality.
Association is not causation. A high powerplay score and a win can both come from a strong batting side.
Author

Farhin Baig, B.Sc. Statistics (2027), Institute of Science, Nagpur GitHub: farhin-stats
