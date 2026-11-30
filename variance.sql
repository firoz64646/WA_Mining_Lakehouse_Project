SELECT a.commodity,a.unit,a.quantity AS quantity_2024,b.quantity AS quantity_2025,a.value_aud AS sales_2024,b.value_aud AS sales_2025,
100.0*(b.quantity-a.quantity)/NULLIF(a.quantity,0) AS quantity_change_pct,
100.0*(b.value_aud-a.value_aud)/NULLIF(a.value_aud,0) AS sales_change_pct,
CASE WHEN abs(100.0*(b.quantity-a.quantity)/NULLIF(a.quantity,0))>=20 OR abs(100.0*(b.value_aud-a.value_aud)/NULLIF(a.value_aud,0))>=20 THEN 1 ELSE 0 END AS review_flag
FROM silver_mining a JOIN silver_mining b ON a.commodity=b.commodity AND a.unit=b.unit WHERE a.year_end=2024 AND b.year_end=2025 ORDER BY a.commodity
