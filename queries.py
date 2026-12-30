"""The 20 predefined SQL questions from the project document."""

QUERIES = {
    "Basic": {
        "1. All records from loan_data": "SELECT * FROM loan_data",
        "2. Contract type and status of all applications":
            "SELECT SK_ID_CURR, NAME_CONTRACT_TYPE, NAME_CONTRACT_STATUS FROM loan_data",
        "3. Approved applications": "SELECT * FROM loan_data WHERE NAME_CONTRACT_STATUS = 'Approved'",
        "4. Refused applications": "SELECT * FROM loan_data WHERE NAME_CONTRACT_STATUS = 'Refused'",
        "5. Applications from Repeater clients": "SELECT * FROM loan_data WHERE NAME_CLIENT_TYPE = 'Repeater'",
    },
    "Aggregation": {
        "6. Total number of applications": "SELECT COUNT(*) AS total_applications FROM loan_data",
        "7. Total credit amount": "SELECT ROUND(SUM(AMT_CREDIT), 2) AS total_credit FROM loan_data",
        "8. Average application amount":
            "SELECT ROUND(AVG(AMT_APPLICATION), 2) AS avg_application FROM loan_data",
        "9. Applications per contract status":
            "SELECT NAME_CONTRACT_STATUS, COUNT(*) AS applications FROM loan_data "
            "GROUP BY NAME_CONTRACT_STATUS ORDER BY applications DESC",
        "10. Average annuity per contract type":
            "SELECT NAME_CONTRACT_TYPE, ROUND(AVG(AMT_ANNUITY), 2) AS avg_annuity FROM loan_data "
            "GROUP BY NAME_CONTRACT_TYPE ORDER BY avg_annuity DESC",
    },
    # The document calls this group "Join-Based"; the questions themselves need one table only.
    "Join-Based": {
        "11. Credit amount above 500,000": "SELECT * FROM loan_data WHERE AMT_CREDIT > 500000",
        "12. Down payment above 50,000": "SELECT * FROM loan_data WHERE AMT_DOWN_PAYMENT > 50000",
        "13. Applications per client type":
            "SELECT NAME_CLIENT_TYPE, COUNT(*) AS applications FROM loan_data "
            "GROUP BY NAME_CLIENT_TYPE ORDER BY applications DESC",
        "14. Average credit per contract status":
            "SELECT NAME_CONTRACT_STATUS, ROUND(AVG(AMT_CREDIT), 2) AS avg_credit FROM loan_data "
            "GROUP BY NAME_CONTRACT_STATUS ORDER BY avg_credit DESC",
        "15. Top 5 product combinations":
            "SELECT PRODUCT_COMBINATION, COUNT(*) AS applications FROM loan_data "
            "GROUP BY PRODUCT_COMBINATION ORDER BY applications DESC LIMIT 5",
    },
    "Financial Tracking": {
        "16. Total credit: approved vs refused":
            "SELECT NAME_CONTRACT_STATUS, ROUND(SUM(AMT_CREDIT), 2) AS total_credit FROM loan_data "
            "WHERE NAME_CONTRACT_STATUS IN ('Approved', 'Refused') GROUP BY NAME_CONTRACT_STATUS",
        "17. Top 3 contract types by average credit":
            "SELECT NAME_CONTRACT_TYPE, ROUND(AVG(AMT_CREDIT), 2) AS avg_credit FROM loan_data "
            "GROUP BY NAME_CONTRACT_TYPE ORDER BY avg_credit DESC LIMIT 3",
        "18. Total application amount per payment type":
            "SELECT NAME_PAYMENT_TYPE, ROUND(SUM(AMT_APPLICATION), 2) AS total_application FROM loan_data "
            "GROUP BY NAME_PAYMENT_TYPE ORDER BY total_application DESC",
        "19. Top 5 seller industries by total credit":
            "SELECT NAME_SELLER_INDUSTRY, ROUND(SUM(AMT_CREDIT), 2) AS total_credit FROM loan_data "
            "GROUP BY NAME_SELLER_INDUSTRY ORDER BY total_credit DESC LIMIT 5",
        "20. Approval percentage per contract type":
            "SELECT NAME_CONTRACT_TYPE, "
            "ROUND(100.0 * SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) / COUNT(*), 2) "
            "AS approval_pct FROM loan_data GROUP BY NAME_CONTRACT_TYPE ORDER BY approval_pct DESC",
    },
}
