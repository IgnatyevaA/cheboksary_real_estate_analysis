SELECT month, COUNT(*) AS records, AVG(price_per_m2) AS mean_m2, SUM(any_outlier) AS anomalies FROM listings GROUP BY month ORDER BY month;
