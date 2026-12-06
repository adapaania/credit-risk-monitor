-- Run as the isolated test database administrator after installing 06_permissions.sql.
-- Any intentional test mutation is rolled back.
BEGIN;
-- Switch identities to test the privileges of each group.
SET LOCAL ROLE credit_analyst;
SELECT count(*)
FROM reporting.v_daily_monitoring;
SELECT count(*)
FROM credit_actions.test_covenants((
        SELECT loan_id
        FROM reporting.v_daily_monitoring
        WHERE cik = 50863),(
        SELECT statement_id
        FROM reporting.v_daily_monitoring
        WHERE cik = 50863),(
        SELECT filed_on
        FROM reporting.v_daily_monitoring
    WHERE cik = 50863));
DO $$
BEGIN
    IF has_table_privilege('credit.financial_statement_sources', 'SELECT') OR has_table_privilege('credit.financial_statements', 'UPDATE') OR has_function_privilege('credit_actions.close_watchlist(bigint,date,text)', 'EXECUTE') THEN
        RAISE EXCEPTION 'Analyst has excess privileges';
    END IF;
END
$$;
RESET ROLE;
SET LOCAL ROLE credit_manager;
SELECT (credit_actions.close_watchlist((
            SELECT min(watchlist_id)
            FROM credit.watchlist
            WHERE closed_on IS NULL), CURRENT_DATE, 'Permission test rolled back')).closure_reason;
DO $$
BEGIN
    IF has_table_privilege('credit.rating_audit', 'UPDATE') OR has_table_privilege('credit.watchlist', 'UPDATE') OR has_function_privilege('credit_actions.test_covenants(bigint,bigint,date)', 'EXECUTE') THEN
        RAISE EXCEPTION 'Manager has excess privileges';
    END IF;
END
$$;
RESET ROLE;
SET LOCAL ROLE credit_executive;
SELECT count(*)
FROM reporting.v_monthly_portfolio;
DO $$
BEGIN
    IF has_schema_privilege('credit', 'USAGE') OR has_table_privilege('reporting.v_daily_monitoring', 'SELECT') OR has_schema_privilege('credit_actions', 'USAGE') THEN
        RAISE EXCEPTION 'Executive has excess privileges';
    END IF;
END
$$;
RESET ROLE;
SET LOCAL ROLE credit_auditor;
SELECT count(*)
FROM credit.financial_statement_sources;
SELECT count(*)
FROM credit.rating_audit;
DO $$
BEGIN
    IF has_table_privilege('credit.rating_audit', 'DELETE') OR has_table_privilege('credit.financial_statements', 'INSERT') OR has_function_privilege('reporting.refresh_reports(date)', 'EXECUTE') OR has_schema_privilege('credit_actions', 'USAGE') THEN
        RAISE EXCEPTION 'Auditor has excess privileges';
    END IF;
END
$$;
ROLLBACK;
