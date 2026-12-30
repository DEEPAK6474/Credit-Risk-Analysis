# Credit Risk Analysis – Streamlit app

## Run with MySQL
1. `pip install -r requirements.txt`
2. In MySQL: `CREATE DATABASE credit_risk;`
3. `python load_data.py Loan_combined.csv`
4. `streamlit run app.py`

The app uses `mysql+pymysql://root:root@localhost:3306/credit_risk` by default.
To use different credentials, set `DB_URL` (URL-encode symbols such as `@` as `%40`):
- Windows PowerShell: `$env:DB_URL="mysql+pymysql://USER:PASSWORD@localhost:3306/credit_risk"`
- macOS/Linux: `export DB_URL="mysql+pymysql://USER:PASSWORD@localhost:3306/credit_risk"`

## Optional applicant data
`python load_data.py Loan_combined.csv --applicants application_train.csv`

Needs `SK_ID_CURR`, `TARGET`, `DAYS_BIRTH`, `DAYS_EMPLOYED`, `AMT_INCOME_TOTAL`, `AMT_CREDIT`,
`CODE_GENDER`, `NAME_FAMILY_STATUS`, `NAME_EDUCATION_TYPE`, `OCCUPATION_TYPE`, `NAME_INCOME_TYPE`.
This enables repayment difficulty, income, age, employment, education and occupation analysis.
Only customers who also appear in the loan data are included.

## Cleaning applied by load_data.py
- Exact duplicate rows removed.
- Placeholder day values (-99999, -999999, 365243) set to NULL.
- -1 in annuity, seller area and insurance flag set to NULL.
- `XNA` / `XAP` category codes kept.
