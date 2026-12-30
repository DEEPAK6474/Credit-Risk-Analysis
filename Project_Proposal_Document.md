# Project Proposal Document

## Credit Risk and Loan Repayment Analysis Dashboard

### 1. Project overview

This project provides an interactive dashboard for exploring historical loan applications, application outcomes, credit amounts, and (when optional applicant data is supplied) repayment difficulty. A data-cleaning notebook supports the exploratory preparation of the loan data. A Python loader cleans selected fields and loads the analysis tables into MySQL.

The dashboard is descriptive and analytical. It does not train a model, predict the outcome of a new application, or make lending decisions.

### 2. Problem statement

Loan application data contains many records and categorical and financial fields. Reviewing outcomes and comparing applicant or product segments manually makes it difficult to identify patterns efficiently. Users need a way to explore application outcomes, compare refusal and approval rates, examine loan amounts, and optionally review repayment-difficulty patterns by applicant characteristics.

### 3. Project objectives

- Combine and prepare loan data for analysis.
- Load loan application history into a relational database.
- Summarize applications, customers, credit amounts, and approval/refusal rates.
- Let users filter and compare outcomes across contract, client, product, channel, and applicant segments.
- Visualize loan amounts and, when applicant data is available, repayment difficulty.
- Provide predefined SQL queries and allow users to inspect and download query results.

### 4. Scope

#### Included

- Exploratory data inspection and cleaning in `Data_cleaning.ipynb`.
- CSV-based data ingestion using `load_data.py`.
- MySQL connection configuration through SQLAlchemy and PyMySQL.
- Interactive Streamlit dashboard with overview, risk-segment, loan-amount, applicant, and SQL-query views.
- Optional applicant attributes and repayment-difficulty analysis when a compatible applicant file is provided.

#### Excluded

- Credit scoring or machine-learning model training.
- Predictions for individual applicants or automated approval decisions.
- Production lending workflows, authentication, authorization, and audit trails.
- Real-time integration with a bank or loan origination system.

### 5. Users and stakeholders

- **Analysts / students:** explore historical application patterns and produce descriptive comparisons.
- **Project owner / administrator:** prepare input files, configure the database, and refresh the data.
- **Decision-makers:** use aggregate trends as exploratory context, not as an automated basis for individual lending decisions.

### 6. Proposed solution and architecture

1. **Input data:** loan application/history CSV files; an applicant CSV is optional.
2. **Preparation:** the notebook supports exploratory merging, inspection, missing-value handling, and outlier review. The repeatable loader applies the cleaning rules implemented in `load_data.py`.
3. **Storage:** SQLAlchemy connects to MySQL; loan records are written to `loan_data`, and optional applicant records to `applicants`.
4. **Analysis:** SQL queries calculate dashboard metrics and grouped summaries. Pandas prepares result frames.
5. **Presentation:** Streamlit renders interactive filters, metrics, Plotly charts, tables, and downloadable query results.

### 7. Functional requirements

| ID | Requirement |
| --- | --- |
| FR-01 | Load loan records from a supplied CSV file into the database. |
| FR-02 | Remove exact duplicate loan rows and normalize specified placeholder values during loading. |
| FR-03 | Show application, customer, credit, request, annuity, approval, and refusal summaries. |
| FR-04 | Filter and compare applications by available contract and client attributes. |
| FR-05 | Visualize refusal rates and application volumes across selected risk segments. |
| FR-06 | Show credit-amount distributions and comparisons by application outcome. |
| FR-07 | If applicant data is loaded, show repayment-difficulty summaries and demographic/income segments. |
| FR-08 | Display predefined SQL queries and show or download their results. |

### 8. Data and processing

The loan table uses application and credit-history fields such as customer identifiers, contract status/type, requested amount, credit amount, annuity, product combination, channel, seller industry, and repayment schedule. The optional applicant table includes a repayment target and derived age, income, education, occupation, employment, and loan fields.

The loader removes duplicate loan rows, maps selected placeholder day values and sentinel values to null, and can derive applicant groups from an optional applicant file. Applicant records are restricted to customer IDs present in the loan data. The data-cleaning notebook also contains exploratory work such as checking missing values and distributions and reviewing/capping selected monetary outliers.

Cleaning behavior in the notebook and in the repeatable loader is not identical. The loader is the process used by the application to prepare data at database-ingestion time; notebook-only transformations should not be assumed to run automatically.

### 9. Technology

- Python
- Streamlit
- Pandas and NumPy
- Plotly Express
- SQLAlchemy and PyMySQL
- MySQL
- Jupyter Notebook

### 10. Non-functional requirements

- **Usability:** provide labeled filters, charts, metrics, and tables suitable for interactive exploration.
- **Data integrity:** preserve customer identifiers and apply documented transformations consistently during loading.
- **Performance:** use database aggregation for summary queries and reasonable limits for displayed result sets.
- **Maintainability:** keep data loading, connection setup, predefined queries, and dashboard presentation in separate modules.
- **Security:** keep database credentials out of shared source code and configure them through a protected environment variable before deployment.
- **Interpretability:** distinguish application refusal rates from repayment difficulty; they represent different outcomes.

### 11. Validation and acceptance criteria

- The loader can read the expected CSV and report the number of imported rows.
- The application connects to the configured database and reports a clear message when the required loan table is missing.
- Dashboard totals and rates are calculated from the selected database records and respond to supported filters.
- Optional applicant views are available only when the applicant table has been loaded.
- Predefined queries execute and return tabular results; result downloads contain the query output.
- The interface identifies refusal rate as an application outcome and does not present it as a repayment-default rate.

### 12. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Input files have missing, malformed, or inconsistent columns. | Validate source files and required columns before loading; retain a reproducible ingestion process. |
| Notebook transformations differ from the loader transformations. | Document which transformations are applied by each workflow and consolidate approved cleaning rules where appropriate. |
| MySQL is unavailable or credentials are invalid. | Verify database connectivity and credentials before ingestion; report connection failures clearly. |
| Database credentials are exposed in source or shared files. | Use an environment variable or secret manager and avoid committing credentials. |
| Segment rates are misleading for small groups. | Use a minimum-application threshold and caution users about low-volume segments. |
| Historical patterns are mistaken for individual predictions. | State clearly that the dashboard is descriptive and does not score or approve applicants. |

### 13. Proposed implementation stages

1. Confirm source data, schema, and approved cleaning rules.
2. Configure MySQL and load the loan dataset; load applicant data if available.
3. Validate row counts, key fields, and summary calculations.
4. Use the dashboard to review filters, charts, segment comparisons, and SQL downloads.
5. Document limitations and prepare a demonstration or handoff.

### 14. Current status and future work

The Streamlit dashboard, CSV loader, MySQL connection module, and predefined SQL query catalog are implemented. The loan dataset was previously loaded with 49,896 rows. Applicant analysis is optional and depends on a matching applicant dataset.

Potential future work includes reconciling notebook and loader cleaning rules, adding input-schema validation, moving credentials to protected configuration, and—only if explicitly required—developing and independently validating a predictive model. Predictive modeling is not part of the current application.
