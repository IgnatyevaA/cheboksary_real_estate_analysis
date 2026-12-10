SELECT month, SUM(price_outlier) AS price_anomalies, SUM(area_outlier) AS area_anomalies, SUM(price_per_m2_outlier) AS m2_anomalies FROM listings GROUP BY month ORDER BY month;
