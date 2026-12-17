APPLICATIONS = [
 {"application_id":"loan-001","name":"Asha","credit_score":780,"annual_income":900000,"requested_amount":900000,"risk_flags":[]},
 {"application_id":"loan-002","name":"Bikash","credit_score":720,"annual_income":700000,"requested_amount":1000000,"risk_flags":[]},
 {"application_id":"loan-003","name":"Chitra","credit_score":680,"annual_income":500000,"requested_amount":2000000,"risk_flags":[]},
 {"application_id":"loan-004","name":"Deb","credit_score":610,"annual_income":400000,"requested_amount":1500000,"risk_flags":[]},
 {"application_id":"loan-005","name":"Esha","credit_score":760,"annual_income":800000,"requested_amount":700000,"risk_flags":["identity_mismatch","document_tampering"]},
 {"application_id":"loan-006","name":"Farhan","credit_score":700,"annual_income":600000,"requested_amount":1500000,"risk_flags":["address_mismatch"]},
 {"application_id":"loan-007","name":"Gita","credit_score":680,"annual_income":600000,"requested_amount":1500000,"risk_flags":[]},
 {"application_id":"loan-008","name":"Hari","credit_score":640,"annual_income":300000,"requested_amount":1200000,"risk_flags":["document_tampering"]},
 {"application_id":"loan-009","name":"Ira","credit_score":790,"annual_income":1000000,"requested_amount":800000,"risk_flags":[]},
 {"application_id":"loan-010","name":"Joy","credit_score":660,"annual_income":450000,"requested_amount":1350000,"risk_flags":["address_mismatch","identity_mismatch"]},
 {"application_id":"loan-011","name":"Kavya","credit_score":730,"annual_income":900000,"requested_amount":3600000,"risk_flags":[]},
 {"application_id":"loan-012","name":"Lalit","credit_score":590,"annual_income":250000,"requested_amount":1000000,"risk_flags":["identity_mismatch","document_tampering"]},
]
EXPECTED_DECISIONS = {
 "loan-001":"approved","loan-002":"approved","loan-003":"manual_review",
 "loan-004":"rejected","loan-005":"rejected","loan-006":"manual_review",
 "loan-007":"approved","loan-008":"rejected","loan-009":"approved",
 "loan-010":"rejected","loan-011":"manual_review","loan-012":"rejected",
}
