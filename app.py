import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import bindparam, inspect, text

from db import get_engine
from queries import QUERIES

st.set_page_config(page_title="Credit Risk Analysis", page_icon="📊", layout="wide")


@st.cache_resource
def engine():
    return get_engine()


@st.cache_data(ttl=600, show_spinner="Running query...")
def sql(query, params=None):
    params = params or {}
    stmt = text(query)
    for key, value in params.items():
        if isinstance(value, list):
            stmt = stmt.bindparams(bindparam(key, expanding=True))
    with engine().connect() as conn:
        return pd.read_sql(stmt, conn, params=params)


if not inspect(engine()).has_table("loan_data"):
    st.error("No data loaded yet. Run: python load_data.py Loan_combined.csv")
    st.stop()
HAS_APPLICANTS = inspect(engine()).has_table("applicants")

# ---------- filters ----------
st.sidebar.title("Filters")
where, params, person_where = [], {}, []


def add_filter(label, table, column, key):
    options = sql(f"SELECT DISTINCT {column} AS v FROM {table} WHERE {column} IS NOT NULL ORDER BY v")["v"].tolist()
    chosen = st.sidebar.multiselect(label, options, placeholder="All")
    if chosen:
        params[key] = chosen
        (person_where if table == "applicants" else where).append(f"{column} IN :{key}")


if HAS_APPLICANTS:
    add_filter("Age group", "applicants", "AGE_GROUP", "age")
    add_filter("Income band", "applicants", "INCOME_BAND", "income")
    add_filter("Education", "applicants", "EDUCATION", "edu")
    add_filter("Occupation", "applicants", "OCCUPATION", "occ")
add_filter("Contract type", "loan_data", "NAME_CONTRACT_TYPE", "ctype")
add_filter("Client type", "loan_data", "NAME_CLIENT_TYPE", "client")
add_filter("Contract status", "loan_data", "NAME_CONTRACT_STATUS", "status")
st.sidebar.caption(f"Database: {engine().dialect.name}. Filters do not change the SQL Queries tab.")

if person_where:
    where.append("SK_ID_CURR IN (SELECT SK_ID_CURR FROM applicants WHERE " + " AND ".join(person_where) + ")")
W = "WHERE " + " AND ".join(where) if where else ""

RATE = "ROUND(100.0 * SUM(CASE WHEN NAME_CONTRACT_STATUS = '{}' THEN 1 ELSE 0 END) / COUNT(*), 2)"
APPROVED, REFUSED = RATE.format("Approved"), RATE.format("Refused")


def by(column, measures, limit=15):
    return sql(f"SELECT {column}, COUNT(*) AS applications, {measures} FROM loan_data {W} "
               f"GROUP BY {column} ORDER BY applications DESC LIMIT {limit}", params)


def bar(df, x, y, title, horizontal=False):
    if horizontal:
        fig = px.bar(df, x=y, y=x, orientation="h", title=title, hover_data=df.columns)
        fig.update_yaxes(categoryorder="total ascending", title=None)
    else:
        fig = px.bar(df, x=x, y=y, title=title, hover_data=df.columns)
        fig.update_xaxes(title=None)
    st.plotly_chart(fig)


st.title("📊 Credit Risk & Loan Repayment Dashboard")

kpi = sql(f"""SELECT COUNT(*) AS apps, COUNT(DISTINCT SK_ID_CURR) AS customers,
    SUM(AMT_CREDIT) AS credit, AVG(AMT_APPLICATION) AS requested, AVG(AMT_ANNUITY) AS annuity,
    {APPROVED} AS approved, {REFUSED} AS refused FROM loan_data {W}""", params).iloc[0]
if not kpi["apps"]:
    st.warning("No applications match these filters.")
    kpi = None

if kpi is not None:
    c = st.columns(4)
    c[0].metric("Applications", f"{int(kpi['apps']):,}")
    c[1].metric("Unique customers", f"{int(kpi['customers']):,}")
    c[2].metric("Approval rate", f"{float(kpi['approved']):.1f}%")
    c[3].metric("Refusal rate", f"{float(kpi['refused']):.1f}%")
    c = st.columns(4)
    c[0].metric("Total credit", f"{float(kpi['credit']) / 1e9:,.2f} bn")
    c[1].metric("Avg amount requested", f"{float(kpi['requested']):,.0f}")
    c[2].metric("Avg annuity", "n/a" if pd.isna(kpi["annuity"]) else f"{float(kpi['annuity']):,.0f}")
    if HAS_APPLICANTS:
        in_scope = f"SELECT * FROM applicants WHERE SK_ID_CURR IN (SELECT SK_ID_CURR FROM loan_data {W})"
        t = sql(f"SELECT 100.0 * AVG(TARGET) AS d FROM ({in_scope}) a", params)["d"].iloc[0]
        c[3].metric("Repayment difficulty", "n/a" if pd.isna(t) else f"{float(t):.2f}%")

tabs = st.tabs(["Overview", "Risk segments", "Loan amounts", "Applicants & repayment", "SQL queries"])

with tabs[0]:
    if kpi is not None:
        a, b = st.columns(2)
        with a:
            st.plotly_chart(px.pie(by("NAME_CONTRACT_STATUS", f"{APPROVED} AS approval_pct"),
                                   names="NAME_CONTRACT_STATUS", values="applications", hole=0.5,
                                   title="Previous application outcomes"))
            bar(by("NAME_CLIENT_TYPE", f"{REFUSED} AS refusal_pct"), "NAME_CLIENT_TYPE", "applications",
                "Applications by client type")
        with b:
            bar(by("NAME_CONTRACT_TYPE", f"{APPROVED} AS approval_pct"), "NAME_CONTRACT_TYPE", "approval_pct",
                "Approval rate by contract type (%)")
            bar(by("NAME_TYPE_SUITE", f"{REFUSED} AS refusal_pct"), "NAME_TYPE_SUITE", "applications",
                "Who accompanied the applicant")

with tabs[1]:
    if kpi is not None:
        st.info("Refusal rate is the share of previous applications the lender refused. "
                "It is a credit risk indicator, not a measure of repayment difficulty.")
        segments = {"Product combination": "PRODUCT_COMBINATION", "Channel": "CHANNEL_TYPE",
                    "Seller industry": "NAME_SELLER_INDUSTRY", "Yield group": "NAME_YIELD_GROUP",
                    "Cash loan purpose": "NAME_CASH_LOAN_PURPOSE", "Client type": "NAME_CLIENT_TYPE",
                    "Number of instalments": "CNT_PAYMENT"}
        label = st.selectbox("Compare segments by", list(segments))
        minimum = st.slider("Minimum applications per segment", 10, 1000, 100, 10)
        col = segments[label]
        seg = sql(f"SELECT {col}, COUNT(*) AS applications, {REFUSED} AS refusal_pct, {APPROVED} AS approval_pct "
                  f"FROM loan_data {W} GROUP BY {col} HAVING COUNT(*) >= {int(minimum)} "
                  f"ORDER BY refusal_pct DESC", params)
        seg[col] = seg[col].astype(str)
        bar(seg.head(15), col, "refusal_pct", f"Highest refusal rates by {label.lower()} (%)", horizontal=True)
        st.dataframe(seg, hide_index=True)
        st.caption("XNA and XAP are the dataset's codes for not available and not applicable.")
        bar(sql(f"SELECT CODE_REJECT_REASON, COUNT(*) AS applications FROM loan_data "
                f"{W + ' AND' if W else 'WHERE'} NAME_CONTRACT_STATUS = 'Refused' "
                f"GROUP BY CODE_REJECT_REASON ORDER BY applications DESC", params),
            "CODE_REJECT_REASON", "applications", "Reject reasons (refused applications)")

with tabs[2]:
    if kpi is not None:
        amounts = sql(f"SELECT NAME_CONTRACT_STATUS, NAME_CONTRACT_TYPE, AMT_APPLICATION, AMT_CREDIT, "
                      f"AMT_ANNUITY FROM loan_data {W}", params)
        nonzero = amounts[amounts["AMT_CREDIT"] > 0]
        st.plotly_chart(px.histogram(nonzero, x="AMT_CREDIT", nbins=60, title="Credit amount (above zero)"))
        a, b = st.columns(2)
        with a:
            st.plotly_chart(px.box(nonzero, x="NAME_CONTRACT_STATUS", y="AMT_CREDIT", title="Credit by outcome"))
        with b:
            sample = nonzero.sample(min(len(nonzero), 4000), random_state=1)
            st.plotly_chart(px.scatter(sample, x="AMT_APPLICATION", y="AMT_CREDIT", color="NAME_CONTRACT_TYPE",
                                       opacity=0.5, title="Requested vs credit (sample of up to 4,000)"))
        bar(by("WEEKDAY_APPR_PROCESS_START", "ROUND(AVG(AMT_CREDIT), 0) AS avg_credit"),
            "WEEKDAY_APPR_PROCESS_START", "avg_credit", "Average credit by application weekday")

with tabs[3]:
    if not HAS_APPLICANTS:
        st.warning("The loaded data has no repayment difficulty flag, age, income, employment, education or "
                   "occupation. To enable this tab and those filters, load an applicant file:\n\n"
                   "`python load_data.py Loan_combined.csv --applicants application_train.csv`")
    elif kpi is not None:
        people = sql(f"SELECT * FROM applicants WHERE SK_ID_CURR IN (SELECT SK_ID_CURR FROM loan_data {W})", params)
        if people.empty:
            st.warning("No matching applicant records.")
        else:
            dist = people["TARGET"].map({0: "No difficulty", 1: "Difficulty"}).value_counts().reset_index()
            st.plotly_chart(px.pie(dist, names="TARGET", values="count", hole=0.5,
                                   title="Repayment difficulty distribution"))
            label = st.selectbox("Difficulty rate by", ["INCOME_BAND", "AGE_GROUP", "EDUCATION", "OCCUPATION",
                                                        "INCOME_TYPE", "GENDER", "FAMILY_STATUS"])
            seg = (people.groupby(label)
                   .agg(customers=("SK_ID_CURR", "size"), difficulty_pct=("TARGET", "mean"),
                        avg_income=("INCOME", "mean"), avg_loan=("CURRENT_LOAN_AMOUNT", "mean"),
                        avg_years_employed=("YEARS_EMPLOYED", "mean"))
                   .reset_index())
            seg["difficulty_pct"] *= 100
            seg = seg.round(2).sort_values("difficulty_pct", ascending=False)
            bar(seg, label, "difficulty_pct", "Repayment difficulty rate (%)", horizontal=True)
            st.dataframe(seg, hide_index=True)
            st.caption("Treat rates for segments with few customers with caution.")

with tabs[4]:
    group = st.selectbox("Category", list(QUERIES))
    name = st.selectbox("Query", list(QUERIES[group]))
    query = QUERIES[group][name]
    st.code(query, language="sql")
    if st.button("Run query", type="primary"):
        result = sql(query)
        st.write(f"{len(result):,} rows")
        if result.empty:
            st.info("The query ran and returned no rows.")
        else:
            st.dataframe(result.head(1000), hide_index=True)
            if len(result) > 1000:
                st.caption("Showing the first 1,000 rows. The download has all of them.")
            st.download_button("Download CSV", result.to_csv(index=False), "query_result.csv", "text/csv")
