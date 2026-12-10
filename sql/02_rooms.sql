SELECT room_group, COUNT(*) AS records, AVG(price) AS mean_price, AVG(price_per_m2) AS mean_m2 FROM listings GROUP BY room_group ORDER BY records DESC;
