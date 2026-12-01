
import pandas as pd
from sqlalchemy import text

from scripts.db_connection import engine

# --------------------------------------------------
# REUSABLE QUERY EXECUTOR
# --------------------------------------------------

def execute_query(query):

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)

# --------------------------------------------------
# 1. OVERALL CLAIMS SUMMARY
# --------------------------------------------------

def get_claims_summary():

    query = """
    SELECT
        COUNT(*) AS total_claims,
        SUM(claim_amount) AS total_billed,
        COUNT(*) FILTER (
            WHERE claim_status = 'Paid'
        ) AS paid_claims,
        COUNT(*) FILTER (
            WHERE claim_status = 'Denied'
        ) AS denied_claims,
        COUNT(*) FILTER (
            WHERE claim_status = 'Pending'
        ) AS pending_claims,
        COUNT(*) FILTER (
            WHERE claim_status = 'Partially Paid'
        ) AS partially_paid_claims
    FROM claims;
    """

    return execute_query(query)

# --------------------------------------------------
# 2. DENIAL RATE BY PAYER
# --------------------------------------------------

def get_payer_denial_analysis():

    query = """
    SELECT
        p.payer_name,
        COUNT(c.claim_id) AS total_claims,
        COUNT(c.claim_id) FILTER (
            WHERE c.claim_status = 'Denied'
        ) AS denied_claims,
        ROUND(
            100.0 * COUNT(c.claim_id) FILTER (
                WHERE c.claim_status = 'Denied'
            ) / NULLIF(COUNT(c.claim_id), 0),
            2
        ) AS denial_rate
    FROM claims c
    JOIN payers p
        ON c.payer_id = p.payer_id
    GROUP BY p.payer_name
    ORDER BY denial_rate DESC;
    """

    return execute_query(query)

# --------------------------------------------------
# 3. TOP DENIAL REASONS
# --------------------------------------------------

def get_top_denial_reasons():

    query = """
    SELECT
        denial_code,
        denial_reason,
        COUNT(*) AS denial_count
    FROM denials
    GROUP BY denial_code, denial_reason
    ORDER BY denial_count DESC
    LIMIT 10;
    """

    return execute_query(query)

# --------------------------------------------------
# 4. PENDING CLAIMS
# --------------------------------------------------

def get_pending_claims():

    query = """
    SELECT
        c.claim_id,
        c.claim_amount,
        c.claim_date,
        p.payer_name,
        f.facility_name
    FROM claims c
    JOIN payers p
        ON c.payer_id = p.payer_id
    JOIN facilities f
        ON c.facility_id = f.facility_id
    WHERE c.claim_status = 'Pending'
    ORDER BY c.claim_date ASC
    LIMIT 20;
    """

    return execute_query(query)

# --------------------------------------------------
# 5. OUTSTANDING AR BY FACILITY
# --------------------------------------------------

def get_facility_outstanding_ar():

    query = """
    WITH payment_totals AS (
        SELECT
            claim_id,
            SUM(payment_amount) AS total_payments
        FROM payments
        GROUP BY claim_id
    )

    SELECT
        f.facility_name,
        COUNT(c.claim_id) AS total_claims,
        ROUND(SUM(c.claim_amount), 2) AS total_billed,
        ROUND(
            SUM(COALESCE(pt.total_payments, 0)), 2
        ) AS total_payments,
        ROUND(
            SUM(c.claim_amount - COALESCE(pt.total_payments, 0)),
            2
        ) AS outstanding_balance

    FROM claims c
    JOIN facilities f
        ON c.facility_id = f.facility_id
    LEFT JOIN payment_totals pt
        ON c.claim_id = pt.claim_id

    GROUP BY f.facility_name
    ORDER BY outstanding_balance DESC
    LIMIT 10;
    """

    return execute_query(query)

# --------------------------------------------------
# 6. DENIAL ANALYSIS BY PAYER
# --------------------------------------------------

def get_denials_by_payer():

    query = """
    SELECT
        p.payer_name,
        COUNT(d.denial_id) AS total_denials,
        ROUND(SUM(c.claim_amount), 2) AS denied_claim_amount
    FROM denials d
    JOIN claims c
        ON d.claim_id = c.claim_id
    JOIN payers p
        ON c.payer_id = p.payer_id
    GROUP BY p.payer_name
    ORDER BY total_denials DESC;
    """

    return execute_query(query)


def get_pending_claims_summary():

    query = """
    SELECT
        COUNT(*) AS total_pending_claims,
        ROUND(SUM(claim_amount), 2) AS total_pending_amount
    FROM claims
    WHERE claim_status = 'Pending';
    """

    return execute_query(query)
