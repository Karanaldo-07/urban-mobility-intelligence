WITH points AS (
 SELECT name, ST_Point(x,y) AS pt FROM stations
)
SELECT a.name, COUNT(b.name) AS neighbors, ROUND(MIN(ST_Distance(a.pt,b.pt)),1) AS nearest_m
FROM points a LEFT JOIN points b ON a.name<>b.name AND ST_DWithin(a.pt,b.pt,1600)
GROUP BY a.name ORDER BY a.name
