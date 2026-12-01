
from scripts.analytics_queries import (
    get_claims_summary,
    get_payer_denial_analysis,
    get_top_denial_reasons,
    get_pending_claims,
    get_facility_outstanding_ar,
    get_denials_by_payer
)

print("\n========== CLAIMS SUMMARY ==========")
print(get_claims_summary())

print("\n========== PAYER DENIAL ANALYSIS ==========")
print(get_payer_denial_analysis())

print("\n========== TOP DENIAL REASONS ==========")
print(get_top_denial_reasons())

print("\n========== PENDING CLAIMS ==========")
print(get_pending_claims())

print("\n========== FACILITY OUTSTANDING AR ==========")
print(get_facility_outstanding_ar())

print("\n========== DENIALS BY PAYER ==========")
print(get_denials_by_payer())