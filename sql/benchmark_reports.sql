-- Run after reporting refresh against a loaded pilot.
-- Compare the same rows and cutoff through two normal report sources.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
-- Check that the stored and live queries return the same rows before comparing speed.
DO $$
BEGIN
    IF EXISTS((
            SELECT *
            FROM reporting.v_monthly_portfolio
            EXCEPT ALL
            SELECT *
            FROM reporting.monthly_portfolio_ctas)
        UNION ALL(
            SELECT *
            FROM reporting.monthly_portfolio_ctas
            EXCEPT ALL
            SELECT *
            FROM reporting.v_monthly_portfolio)) THEN
    RAISE EXCEPTION 'Benchmark inputs differ. Refresh the stored report first.';
END IF;
END
$$;
\echo Monthly portfolio aggregation
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM reporting.v_monthly_portfolio
ORDER BY month_end;
\echo Same report from the refreshed table
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM reporting.monthly_portfolio_ctas
ORDER BY month_end;
\echo Cost of each source excludes the stored table refresh.
ROLLBACK;
