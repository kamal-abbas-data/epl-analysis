-- name: standings_2526
SELECT team, COUNT(*) AS played,
  SUM(CASE WHEN gf>ga THEN 3 WHEN gf=ga THEN 1 ELSE 0 END) AS points,
  SUM(gf) AS gf, SUM(ga) AS ga, SUM(gf)-SUM(ga) AS gd
FROM team_matches WHERE season='2025/26'
GROUP BY team ORDER BY points DESC, gd DESC, gf DESC LIMIT 10;
-- name: home_advantage_by_season
SELECT season, COUNT(*) AS matches,
  ROUND(100.0*SUM(FTR='H')/COUNT(*),1) AS home_win_pct,
  ROUND(100.0*SUM(FTR='D')/COUNT(*),1) AS draw_pct,
  ROUND(100.0*SUM(FTR='A')/COUNT(*),1) AS away_win_pct,
  ROUND(AVG(FTHG+FTAG),2) AS goals_per_match
FROM matches GROUP BY season ORDER BY season;
-- name: shot_conversion_top
SELECT team, SUM(shots) AS shots, SUM(gf) AS goals,
  ROUND(100.0*SUM(gf)/SUM(shots),1) AS conversion_pct
FROM team_matches GROUP BY team HAVING SUM(shots)>300
ORDER BY conversion_pct DESC LIMIT 8;
-- name: cards_per_match_by_referee
SELECT Referee, COUNT(*) AS matches,
  ROUND(AVG(HY+AY),2) AS yellows_per_match, SUM(HR+AR) AS reds
FROM matches GROUP BY Referee HAVING COUNT(*)>=15
ORDER BY yellows_per_match DESC LIMIT 8;
-- name: late_form_last_10
SELECT team, SUM(CASE WHEN gf>ga THEN 3 WHEN gf=ga THEN 1 ELSE 0 END) AS points_last_10
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY team ORDER BY d DESC) AS rn
      FROM team_matches WHERE season='2025/26')
WHERE rn<=10 GROUP BY team ORDER BY points_last_10 DESC LIMIT 5;
