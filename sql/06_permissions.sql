-- Install after monitoring as the database object owner with CREATEROLE.
-- Create permission groups. Each teammate receives a separate login later.
DO $$
DECLARE
    role_name text;
BEGIN
    FOREACH role_name IN ARRAY ARRAY['credit_analyst', 'credit_manager', 'credit_executive', 'credit_auditor'] LOOP
        IF NOT EXISTS (
            SELECT 1
            FROM pg_roles
            WHERE rolname = role_name) THEN
        EXECUTE format('CREATE ROLE %I NOLOGIN', role_name);
    END IF;
END LOOP;
END;
$$;

CREATE SCHEMA IF NOT EXISTS credit_actions;

REVOKE ALL ON SCHEMA credit, reporting, staging, credit_actions FROM PUBLIC;

REVOKE ALL ON ALL FUNCTIONS IN SCHEMA credit, reporting FROM PUBLIC;

-- Let analysts call the approved test without direct write access to the tables.
CREATE OR REPLACE FUNCTION credit_actions.test_covenants(loan_id bigint, statement_id bigint, evaluated_on date)
    RETURNS SETOF credit.covenant_test_results
    LANGUAGE sql
    SECURITY DEFINER
    SET search_path = pg_catalog, pg_temp
    AS $$
    SELECT *
    FROM credit.test_loan_covenants(loan_id, statement_id, evaluated_on);
$$;

-- Let managers close a watchlist event through its normal database checks.
CREATE OR REPLACE FUNCTION credit_actions.close_watchlist(event_id bigint, closed_on date, reason text)
    RETURNS credit.watchlist
    LANGUAGE sql
    SECURITY DEFINER
    SET search_path = pg_catalog, pg_temp
    AS $$
    SELECT *
    FROM credit.close_watchlist_event(event_id, closed_on, reason);
$$;

REVOKE ALL ON ALL FUNCTIONS IN SCHEMA credit_actions FROM PUBLIC;

GRANT USAGE ON SCHEMA credit, reporting TO credit_analyst, credit_manager, credit_auditor;

GRANT USAGE ON SCHEMA reporting TO credit_executive;

GRANT USAGE ON SCHEMA credit_actions TO credit_analyst, credit_manager;

GRANT SELECT ON credit.borrowers, credit.loans, credit.financial_statements, credit.financial_ratios, credit.covenants, credit.covenant_test_results TO credit_analyst;

GRANT SELECT ON reporting.v_daily_monitoring, reporting.v_quarterly_covenant_results TO credit_analyst;

GRANT EXECUTE ON FUNCTION credit_actions.test_covenants(bigint, bigint, date) TO credit_analyst;

GRANT SELECT ON credit.borrowers, credit.risk_rating_history, credit.watchlist TO credit_manager;

GRANT SELECT ON reporting.v_daily_monitoring, reporting.v_watchlist, reporting.v_rating_history TO credit_manager;

GRANT EXECUTE ON FUNCTION credit_actions.close_watchlist(bigint, date, text) TO credit_manager;

GRANT SELECT ON reporting.v_weekly_maturities, reporting.v_monthly_portfolio, reporting.monthly_portfolio_ctas TO credit_executive;

GRANT SELECT ON ALL TABLES IN SCHEMA credit, reporting TO credit_auditor;
