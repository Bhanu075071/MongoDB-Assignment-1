# BDMA Assignment 1 — MongoDB Basics & Data Preparation
**Student:** Bhanu Pratap Singh | **Roll No.:** 075071
**Institution:** FORE School of Management, New Delhi
**Domain:** MedCare Diagnostics & Outpatient Care Network (Synthetic Data, Seed = 42071)

## Folder Contents
- `Assignment1_Report_BhanuPratapSingh_075071.docx` — Complete submission report (all rubric deliverables + embedded ER diagram + verified query outputs)
- `docs/A1_Data_Dictionary_and_Cleaning_Log.xlsx` — Multi-tab Excel workbook with Reconciliation Summary, 22-Rule Cleaning Log, and full Data Dictionary
- `scripts/generate_and_clean_a1.py` — Deterministic Python script to regenerate raw dirty data, run cleaning/validation, and reproduce all outputs
- `scripts/assignment1_mongosh_queries.js` — Runnable `mongosh` script for demo insertion, indexes, and Queries Q1–Q7
- `data/raw/*.json` — Raw dirty synthetic collections prior to cleaning (3,742 documents total)
- `data/cleaned/*.json` — Cleaned, MongoDB-ready collections (3,470 documents total)
- `outputs/cleaning_validation_log.csv` — Machine-readable cleaning audit trail
- `outputs/assignment1_query_outputs.json` — Verified query outputs matching the report

## Quick Start (MongoDB Compass / mongosh)
1. **Import cleaned collections** (either via MongoDB Compass GUI -> *Add Data* -> *Import JSON*, or via terminal):
   ```bash
   mongoimport --db medcare_bdma_a1 --collection facilities       --file data/cleaned/facilities_clean.json       --jsonArray --drop
   mongoimport --db medcare_bdma_a1 --collection doctors          --file data/cleaned/doctors_clean.json          --jsonArray --drop
   mongoimport --db medcare_bdma_a1 --collection patients         --file data/cleaned/patients_clean.json         --jsonArray --drop
   mongoimport --db medcare_bdma_a1 --collection appointments     --file data/cleaned/appointments_clean.json     --jsonArray --drop
   mongoimport --db medcare_bdma_a1 --collection insurance_claims --file data/cleaned/insurance_claims_clean.json --jsonArray --drop
   ```
2. **Execute all MongoDB commands & queries**:
   ```bash
   mongosh scripts/assignment1_mongosh_queries.js
   ```
3. *(Optional)* **Reproduce raw/clean datasets & audit logs from scratch**:
   ```bash
   python3 scripts/generate_and_clean_a1.py
   ```
