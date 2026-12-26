import sqlite3
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# ==============================================================================
# STEP 1: LOAD CLEANED MATCH & DELIVERY TABLES
# ==============================================================================
matches = pd.read_csv("matches_clean.csv").dropna(subset=['winner', 'toss_winner'])
deliveries = pd.read_csv("deliveries_clean.csv")

print(f"Loaded {len(matches)} decisive T20I matches and {len(deliveries):,} deliveries.")

# ==============================================================================
# STEP 2: SQL ANALYSIS (CTEs, JOINS & ROLLING WINDOW FUNCTIONS)
# ==============================================================================
conn = sqlite3.connect(":memory:")
matches.to_sql("matches_clean", conn, index=False, if_exists="replace")
deliveries.to_sql("deliveries_clean", conn, index=False, if_exists="replace")

queries = {
    "Top 10 Teams by Win Percentage (Min 50 Matches)": """
        WITH team_matches AS (
            SELECT team1 AS team, winner FROM matches_clean
            UNION ALL
            SELECT team2 AS team, winner FROM matches_clean
        )
        SELECT 
            team,
            COUNT(*) AS total_matches,
            SUM(CASE WHEN team = winner THEN 1 ELSE 0 END) AS wins,
            ROUND(100.0 * SUM(CASE WHEN team = winner THEN 1 ELSE 0 END) / COUNT(*), 2) AS win_pct
        FROM team_matches
        GROUP BY team
        HAVING COUNT(*) >= 50
        ORDER BY win_pct DESC
        LIMIT 10;
    """,
    "Toss Advantage by Decision (Bat vs. Field)": """
        SELECT 
            toss_decision,
            COUNT(*) AS total_matches,
            SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) AS toss_winner_won,
            ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) / COUNT(*), 2) AS toss_win_pct
        FROM matches_clean
        GROUP BY toss_decision;
    """,
    "Phase-Wise Run Rate & Wicket Loss": """
        SELECT 
            CASE 
                WHEN d.over BETWEEN 0 AND 5 THEN '1. Powerplay (1-6)'
                WHEN d.over BETWEEN 6 AND 14 THEN '2. Middle Overs (7-15)'
                ELSE '3. Death Overs (16-20)'
            END AS match_phase,
            COUNT(*) AS total_balls,
            ROUND(SUM(d.total_runs) * 6.0 / COUNT(*), 2) AS avg_run_rate,
            SUM(d.wickets_count) AS total_wickets
        FROM deliveries_clean d
        JOIN matches_clean m ON d.match_id = m.match_id
        WHERE d.innings IN (1, 2)
        GROUP BY match_phase
        ORDER BY match_phase;
    """,
    "Yearly Average 1st-Innings Score & 3-Year Rolling Trend": """
        WITH first_innings_scores AS (
            SELECT 
                m.match_id,
                SUBSTR(m.date, 1, 4) AS match_year,
                SUM(d.total_runs) AS innings_total
            FROM matches_clean m
            JOIN deliveries_clean d ON m.match_id = d.match_id
            WHERE d.innings = 1 AND m.date IS NOT NULL
            GROUP BY m.match_id, SUBSTR(m.date, 1, 4)
        ),
        yearly_avg AS (
            SELECT 
                match_year,
                COUNT(*) AS matches,
                ROUND(AVG(innings_total), 2) AS avg_score
            FROM first_innings_scores
            GROUP BY match_year
        )
        SELECT 
            match_year,
            matches,
            avg_score,
            ROUND(AVG(avg_score) OVER (ORDER BY match_year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3yr_avg
        FROM yearly_avg
        ORDER BY match_year;
    """
}

for title, sql in queries.items():
    print(f"\n--- {title} ---")
    print(pd.read_sql_query(sql, conn).to_string(index=False))

conn.close()

# ==============================================================================
# STEP 3: STATISTICAL HYPOTHESIS TEST (CHI-SQUARE TEST FOR TOSS BIAS)
# ==============================================================================
matches['toss_won_match'] = (matches['toss_winner'] == matches['winner']).astype(int)
contingency_table = pd.crosstab(matches['toss_decision'], matches['toss_won_match'])
chi2, p_value, dof, _ = chi2_contingency(contingency_table)

print(f"\nChi-Square Statistic: {chi2:.4f} | P-Value: {p_value:.4f}")

# ==============================================================================
# STEP 4: FEATURE ENGINEERING & LOGISTIC REGRESSION WIN-PROBABILITY MODEL
# ==============================================================================
pp_stats = deliveries[(deliveries['innings'] == 1) & (deliveries['over'] <= 5)].groupby('match_id').agg(
    pp_runs=('total_runs', 'sum'),
    pp_wickets=('wickets_count', 'sum')
).reset_index()

first_inn_total = deliveries[deliveries['innings'] == 1].groupby('match_id')['total_runs'].sum().reset_index().rename(
    columns={'total_runs': 'first_inn_score'}
)

first_inn_team = deliveries[deliveries['innings'] == 1].groupby('match_id')['batting_team'].first().reset_index().rename(
    columns={'batting_team': 'first_inn_team'}
)

model_df = (
    matches
    .merge(pp_stats, on='match_id')
    .merge(first_inn_total, on='match_id')
    .merge(first_inn_team, on='match_id')
)

model_df['first_inn_won'] = (model_df['first_inn_team'] == model_df['winner']).astype(int)
model_df['chose_bat'] = (model_df['toss_decision'] == 'bat').astype(int)

X = model_df[['chose_bat', 'pp_runs', 'pp_wickets', 'first_inn_score']]
y = model_df['first_inn_won']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = LogisticRegression()
clf.fit(X_train, y_train)
accuracy = round(accuracy_score(y_test, clf.predict(X_test)) * 100, 2)

print(f"Logistic Regression Win-Probability Model Accuracy: {accuracy}%")

# Export final BI dataset
model_df['predicted_first_inn_win_prob'] = (clf.predict_proba(X)[:, 1] * 100).round(1)
model_df.to_csv("match_summary_for_bi.csv", index=False)
