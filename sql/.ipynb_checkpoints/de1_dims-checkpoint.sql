
CREATE TABLE dim_date AS
SELECT CAST(to_char(d, 'YYYYMMDD') AS INT) AS date_key,
       d::date                              AS full_date,
       EXTRACT(isodow FROM d)::smallint     AS day_of_week,
       EXTRACT(isodow FROM d) IN (6, 7)     AS is_weekend,
       EXTRACT(month FROM d)::smallint      AS month,
       to_char(d, 'Mon')                    AS month_name,
       EXTRACT(year FROM d)::smallint       AS year
FROM generate_series(DATE '2023-01-01', DATE '2026-12-31', INTERVAL '1 day') AS g(d);
ALTER TABLE dim_date ADD PRIMARY KEY (date_key);

CREATE TABLE dim_payment (payment_key SMALLINT PRIMARY KEY, description TEXT NOT NULL);
INSERT INTO dim_payment VALUES (0,'Flex fare'),(1,'Credit card'),(2,'Cash'),(3,'No charge'),
                               (4,'Dispute'),(5,'Unknown'),(6,'Voided trip');