# How the main tables connect

```mermaid
erDiagram
    borrowers ||--o{ loans : borrows
    borrowers ||--o{ financial_statements : files
    loans ||--o{ covenants : requires
    covenants ||--o{ covenant_test_results : produces
    financial_statements ||--o{ covenant_test_results : supports
    financial_statements ||--o| financial_statement_sources : preserves
    financial_statements ||--o{ loan_generation : calibrates
    loans ||--o| loan_generation : documents
    borrowers ||--o{ risk_rating_history : receives
    borrowers ||--o{ watchlist : appears_on
    covenant_test_results ||--o| watchlist : triggers
```

Read the diagram from **borrower → loan → covenant test → watchlist**. A financial statement provides the figures used in the test. The source table keeps the original filing details, and the loan generation table keeps the starting filing and seed.

The rating audit keeps a history of old and new grades. Monthly snapshots save portfolio totals. [Risk rules](risk_policy.md) · [Reports](report_queries.md)
