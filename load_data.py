"""Clean the CSV files and load them into the database.

python load_data.py Loan_combined.csv
python load_data.py Loan_combined.csv --applicants application_train.csv
"""
import argparse

import numpy as np
import pandas as pd
from sqlalchemy import inspect, text

from db import get_engine

PLACEHOLDER_DAYS = [-99999, -999999, 365243]


def clean_loans(df):
    df = df.drop_duplicates().copy()
    for col in [c for c in df.columns if c.startswith("DAYS_") and c != "DAYS_DECISION"]:
        df[col] = df[col].replace(PLACEHOLDER_DAYS, np.nan)
    for col in ["AMT_ANNUITY", "SELLERPLACE_AREA", "NFLAG_INSURED_ON_APPROVAL"]:
        df[col] = df[col].replace(-1, np.nan)
    return df


def clean_applicants(df, ids):
    df = df[df["SK_ID_CURR"].isin(ids)].drop_duplicates("SK_ID_CURR")
    age = -df["DAYS_BIRTH"] / 365.25
    employed = -df["DAYS_EMPLOYED"].replace(365243, np.nan) / 365.25
    return pd.DataFrame({
        "SK_ID_CURR": df["SK_ID_CURR"],
        "TARGET": df["TARGET"],
        "GENDER": df["CODE_GENDER"],
        "FAMILY_STATUS": df["NAME_FAMILY_STATUS"],
        "AGE_GROUP": pd.cut(age, [0, 30, 40, 50, 60, 120], right=False,
                            labels=["Under 30", "30-39", "40-49", "50-59", "60+"]).astype(str),
        "INCOME": df["AMT_INCOME_TOTAL"],
        "INCOME_BAND": pd.cut(df["AMT_INCOME_TOTAL"], [0, 100000, 150000, 200000, 300000, np.inf],
                              labels=["Up to 100k", "100k-150k", "150k-200k", "200k-300k", "Above 300k"]).astype(str),
        "EDUCATION": df["NAME_EDUCATION_TYPE"].fillna("Unknown"),
        "OCCUPATION": df["OCCUPATION_TYPE"].fillna("Unknown"),
        "INCOME_TYPE": df["NAME_INCOME_TYPE"],
        "YEARS_EMPLOYED": employed.round(1),
        "CURRENT_LOAN_AMOUNT": df["AMT_CREDIT"],
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("loans")
    parser.add_argument("--applicants", help="application_train.csv (optional)")
    args = parser.parse_args()
    engine = get_engine()

    loans = clean_loans(pd.read_csv(args.loans))
    loans.to_sql("loan_data", engine, if_exists="replace", index=False, chunksize=2000)
    print(f"loan_data: {len(loans):,} rows")

    if args.applicants:
        people = clean_applicants(pd.read_csv(args.applicants), loans["SK_ID_CURR"].unique())
        if people.empty:
            raise SystemExit("No SK_ID_CURR in the applicant file matches the loan data.")
        people.to_sql("applicants", engine, if_exists="replace", index=False, chunksize=2000)
        print(f"applicants: {len(people):,} rows matched")
    elif inspect(engine).has_table("applicants"):
        with engine.begin() as conn:  # do not leave a stale applicant table behind
            conn.execute(text("DROP TABLE applicants"))

    if engine.dialect.name == "mysql":
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE loan_data MODIFY SK_ID_CURR BIGINT, ADD INDEX idx_curr (SK_ID_CURR)"))
            if args.applicants:
                conn.execute(text("ALTER TABLE applicants MODIFY SK_ID_CURR BIGINT, ADD PRIMARY KEY (SK_ID_CURR)"))


if __name__ == "__main__":
    main()
