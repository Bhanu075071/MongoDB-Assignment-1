#!/usr/bin/env python3
"""
BDMA Assignment 1 — MongoDB Basics & Data Preparation
Student: Bhanu Pratap Singh | Roll No.: 075071 | FORE School of Management, New Delhi
Domain: MedCare Diagnostics & Outpatient Care Network (Synthetic Data, Seed = 42071)

This script:
1. Deterministically generates 5 raw synthetic collections with documented realistic data-quality defects.
2. Applies systematic data cleaning, standardization, range validation, and referential integrity checks.
3. Exports raw JSON, cleaned JSON (MongoDB-ready), a CSV cleaning/validation log, and verified query outputs.
"""

import os
import re
import json
import csv
import random
from datetime import datetime, timedelta, date
from collections import Counter, defaultdict

SEED = 42071
random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "cleaned")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
for d in [RAW_DIR, CLEAN_DIR, OUT_DIR]:
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. CANONICAL REFERENCE DATA & GENERATION RULES
# ---------------------------------------------------------------------------
FACILITIES_MASTER = [
    ("FAC-01", "MedCare South Delhi Flagship", "New Delhi", "Delhi", "110016", "Diagnostic & Specialty", 48, True),
    ("FAC-02", "MedCare CyberCity Center", "Gurugram", "Haryana", "122002", "Multi-Specialty OPD", 36, True),
    ("FAC-03", "MedCare Sector 62 Hub", "Noida", "Uttar Pradesh", "201301", "Diagnostic & Specialty", 28, True),
    ("FAC-04", "MedCare Bandra West Clinic", "Mumbai", "Maharashtra", "400050", "Multi-Specialty OPD", 42, True),
    ("FAC-05", "MedCare Powai Diagnostics", "Mumbai", "Maharashtra", "400076", "Diagnostic Center", 24, False),
    ("FAC-06", "MedCare Indiranagar Care", "Bengaluru", "Karnataka", "560038", "Multi-Specialty OPD", 40, True),
    ("FAC-07", "MedCare Whitefield Hub", "Bengaluru", "Karnataka", "560066", "Diagnostic & Specialty", 30, True),
    ("FAC-08", "MedCare Jubilee Hills Clinic", "Hyderabad", "Telangana", "500033", "Multi-Specialty OPD", 34, True),
    ("FAC-09", "MedCare Koregaon Park Care", "Pune", "Maharashtra", "411001", "Diagnostic & Specialty", 26, False),
    ("FAC-10", "MedCare Malviya Nagar Center", "Jaipur", "Rajasthan", "302017", "Diagnostic Center", 22, False),
]

SPECIALTIES = [
    ("Cardiology", 1400, 2200),
    ("Orthopaedics", 1100, 1800),
    ("Internal Medicine", 700, 1200),
    ("Dermatology", 800, 1400),
    ("Endocrinology", 1000, 1600),
    ("Paediatrics", 750, 1300),
    ("Neurology", 1500, 2400),
    ("Pathology & Diagnostics", 600, 1000),
]

TEST_CATALOG = [
    ("TST-CBC", "Complete Blood Count (CBC)", 450, "Pathology"),
    ("TST-LFT", "Liver Function Test (LFT)", 850, "Pathology"),
    ("TST-KFT", "Kidney Function Test (KFT)", 900, "Pathology"),
    ("TST-HBA1C", "HbA1c Glycated Haemoglobin", 650, "Pathology"),
    ("TST-LIPID", "Lipid Profile", 750, "Pathology"),
    ("TST-THYR", "Thyroid Panel (T3/T4/TSH)", 950, "Pathology"),
    ("TST-ECG", "12-Lead Electrocardiogram", 600, "Cardiology"),
    ("TST-ECHO", "2D Echocardiography", 2400, "Cardiology"),
    ("TST-XRAY", "Digital Chest/Limb X-Ray", 800, "Radiology"),
    ("TST-USG", "Ultrasound Whole Abdomen", 1600, "Radiology"),
    ("TST-MRI", "MRI Scan (Single Region)", 6500, "Radiology"),
    ("TST-VITD", "Vitamin D & B12 Combo", 1450, "Pathology"),
]

INSURERS = [
    "Star Health", "HDFC ERGO", "ICICI Lombard", "Niva Bupa", "Care Health", "Bajaj Allianz"
]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Rohan", "Kabir", "Arjun", "Siddharth", "Pranav", "Nikhil", "Karan",
    "Ananya", "Diya", "Isha", "Meera", "Kavya", "Priya", "Sneha", "Ritika", "Neha", "Shreya",
    "Vikram", "Rajesh", "Suresh", "Manish", "Deepak", "Pooja", "Sunita", "Anjali", "Gaurav", "Harsh"
]
LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Mehta", "Kapoor", "Gupta", "Nair", "Iyer", "Reddy", "Kulkarni",
    "Joshi", "Malhotra", "Bhatia", "Choudhary", "Agarwal", "Rao", "Patel", "Deshmukh", "Saxena", "Menon"
]
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

def rand_date(start_dt, end_dt):
    delta = (end_dt - start_dt).days
    return start_dt + timedelta(days=random.randint(0, delta))

def format_dirty_date(d):
    choice = random.choice(["slash", "dot", "text"])
    if choice == "slash":
        return d.strftime("%d/%m/%Y")
    elif choice == "dot":
        return d.strftime("%Y.%m.%d")
    return d.strftime("%b %d, %Y")

def generate_raw_datasets():
    # --- 1. FACILITIES (10 clean + 2 exact duplicates = 12 raw) ---
    facilities_raw = []
    for fid, name, city, state, pin, ftype, rooms, nabl in FACILITIES_MASTER:
        facilities_raw.append({
            "facility_id": fid,
            "facility_name": name,
            "city": city,
            "state": state,
            "pincode": pin,
            "facility_type": ftype,
            "consultation_rooms": rooms,
            "nabl_accredited": nabl,
            "opened_date": rand_date(date(2016, 1, 1), date(2023, 6, 30)).isoformat(),
        })
    # Inject city casing variant & whitespace on 2 rows + 2 exact duplicate rows
    facilities_raw[0]["city"] = "new delhi "
    facilities_raw[3]["city"] = "MUMBAI"
    facilities_raw.append(dict(facilities_raw[1]))  # duplicate FAC-02
    facilities_raw.append(dict(facilities_raw[5]))  # duplicate FAC-06

    # --- 2. DOCTORS (60 clean + 3 duplicates + 2 broken facility_id = 65 raw) ---
    doctors_raw = []
    valid_fac_ids = [f[0] for f in FACILITIES_MASTER]
    for i in range(1, 61):
        spec, low_fee, high_fee = random.choice(SPECIALTIES)
        fee = round(random.randint(low_fee, high_fee) / 50) * 50
        exp = random.randint(3, 28)
        quals = ["MBBS", random.choice(["MD", "MS", "DNB"])]
        if exp > 12 and random.random() < 0.45:
            quals.append(random.choice(["DM", "MCh", "Fellowship (UK)"]))
        doc = {
            "doctor_id": f"DOC-{100+i}",
            "full_name": f"Dr. {random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "specialty": spec,
            "facility_id": random.choice(valid_fac_ids),
            "experience_years": exp,
            "consultation_fee_inr": fee,
            "qualifications": quals,
            "active_status": True if random.random() < 0.93 else False,
            "joined_date": rand_date(date(2018, 1, 1), date(2025, 2, 28)).isoformat(),
        }
        doctors_raw.append(doc)

    # Inject controlled defects in doctors:
    # (a) 4 spelling/casing variants in specialty
    doctors_raw[2]["specialty"] = "cardiology "
    doctors_raw[7]["specialty"] = "Ortho"
    doctors_raw[14]["specialty"] = "INTERNAL MEDICINE"
    doctors_raw[21]["specialty"] = "Pediatrics"
    # (b) 4 stringified currency fees
    doctors_raw[5]["consultation_fee_inr"] = "₹1,450"
    doctors_raw[11]["consultation_fee_inr"] = "1200"
    doctors_raw[19]["consultation_fee_inr"] = "₹950"
    doctors_raw[30]["consultation_fee_inr"] = "1600 INR"
    # (c) 2 negative/invalid consultation fees (repaired to specialty median or quarantined? We quarantine impossible negative fees only if unrecoverable; here let's inject 2 extra invalid rows so clean count stays exactly 60!)
    # Wait: let's add 3 duplicates + 2 broken facility refs = 65 raw, and fix casing/string fees in-place on the 60 valid docs!
    doctors_raw.append(dict(doctors_raw[0]))
    doctors_raw.append(dict(doctors_raw[10]))
    doctors_raw.append(dict(doctors_raw[25]))
    # Broken FK rows (non-existent facilities)
    doctors_raw.append({
        "doctor_id": "DOC-991", "full_name": "Dr. Ghost Entry", "specialty": "Cardiology",
        "facility_id": "FAC-99", "experience_years": 9, "consultation_fee_inr": 1500,
        "qualifications": ["MBBS", "MD"], "active_status": True, "joined_date": "2024-03-15"
    })
    doctors_raw.append({
        "doctor_id": "DOC-992", "full_name": "Dr. Negative Fee", "specialty": "Dermatology",
        "facility_id": "FAC-02", "experience_years": 6, "consultation_fee_inr": -800,
        "qualifications": ["MBBS", "MD"], "active_status": True, "joined_date": "2024-06-01"
    })

    # --- 3. PATIENTS (400 clean + 10 duplicates + 5 invalid DOB/age + 5 missing required name/city = 420 raw) ---
    cities_info = [(f[2], f[3], f[4]) for f in FACILITIES_MASTER]
    patients_raw = []
    for i in range(1, 401):
        dob = rand_date(date(1945, 1, 1), date(2022, 12, 31))
        city, state, pin = random.choice(cities_info)
        has_ins = random.random() < 0.65
        insurer = random.choice(INSURERS) if has_ins else None
        policy_id = f"POL-{random.randint(100000, 999999)}" if has_ins else None
        pat = {
            "patient_id": f"PAT-{1000+i}",
            "full_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "gender": random.choice(["Male", "Female", "Non-Binary"]) if random.random() < 0.03 else random.choice(["Male", "Female"]),
            "date_of_birth": dob.isoformat(),
            "blood_group": random.choice(BLOOD_GROUPS),
            "phone": f"+91-{random.randint(70000,99999)}{random.randint(10000,99999)}",
            "address": {
                "city": city,
                "state": state,
                "pincode": pin
            },
            "emergency_contact": {
                "name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
                "relation": random.choice(["Spouse", "Parent", "Sibling", "Child"]),
                "phone": f"+91-{random.randint(70000,99999)}{random.randint(10000,99999)}"
            },
            "insurer_name": insurer,
            "insurance_policy_id": policy_id,  # Valid null for Self-Pay patients
            "registered_date": rand_date(date(2023, 1, 1), date(2025, 3, 31)).isoformat(),
        }
        patients_raw.append(pat)

    # Inject in-place fixable variants on valid patients:
    # 12 mixed date formats in date_of_birth
    for idx in range(5, 17):
        d_obj = date.fromisoformat(patients_raw[idx]["date_of_birth"])
        patients_raw[idx]["date_of_birth"] = format_dirty_date(d_obj)
    # 10 gender/city spelling variants
    for idx in [20, 21, 22, 23, 24]:
        patients_raw[idx]["gender"] = random.choice(["M", "male ", "F", "FEMALE"])
    for idx in [30, 31, 32, 33, 34]:
        patients_raw[idx]["address"]["city"] = random.choice(["delhi", "DELHI", "bangalore", "Bangalore ", "gurgaon"])

    # Add 10 duplicate patient records
    for idx in range(10):
        patients_raw.append(dict(patients_raw[idx * 15]))
    # Add 5 impossible future DOB records
    for j in range(1, 6):
        patients_raw.append({
            "patient_id": f"PAT-900{j}", "full_name": f"Invalid DOB {j}", "gender": "Male",
            "date_of_birth": f"2029-0{j}-15", "blood_group": "O+", "phone": "+91-9811100000",
            "address": {"city": "New Delhi", "state": "Delhi", "pincode": "110016"},
            "emergency_contact": {"name": "Test Contact", "relation": "Spouse", "phone": "+91-9811100001"},
            "insurer_name": None, "insurance_policy_id": None, "registered_date": "2025-01-10"
        })
    # Add 5 missing required full_name records
    for j in range(6, 11):
        patients_raw.append({
            "patient_id": f"PAT-90{j:02d}", "full_name": None, "gender": "Female",
            "date_of_birth": "1990-05-12", "blood_group": "A+", "phone": "+91-9811100009",
            "address": {"city": "Mumbai", "state": "Maharashtra", "pincode": "400050"},
            "emergency_contact": {"name": "Test Contact", "relation": "Parent", "phone": "+91-9811100008"},
            "insurer_name": None, "insurance_policy_id": None, "registered_date": "2025-02-14"
        })

    # Clean lookup maps for valid generation of appointments
    clean_doc_list = doctors_raw[:60]
    clean_pat_list = patients_raw[:400]
    doc_fee_map = {}
    for d in clean_doc_list:
        raw_fee = d["consultation_fee_inr"]
        if isinstance(raw_fee, str):
            raw_fee = int(re.sub(r"[^0-9]", "", raw_fee))
        doc_fee_map[d["doctor_id"]] = (raw_fee, d["facility_id"], d["specialty"])

    # --- 4. APPOINTMENTS (2,000 clean + 50 exact dups + 40 broken FKs + 35 invalid numeric ranges + 35 missing required fields = 2,160 raw) ---
    appointments_raw = []
    start_fy = date(2025, 4, 1)
    end_fy = date(2026, 3, 31)
    valid_completed_insured_apts = []

    for i in range(1, 2001):
        pat = random.choice(clean_pat_list)
        doc = random.choice(clean_doc_list)
        fee, fac_id, spec = doc_fee_map[doc["doctor_id"]]
        apt_date = rand_date(start_fy, end_fy)
        status = random.choices(["Completed", "Cancelled", "No-Show"], weights=[0.78, 0.14, 0.08])[0]
        visit_type = random.choices(["In-Person", "Teleconsult", "Follow-Up"], weights=[0.65, 0.20, 0.15])[0]
        if status == "Completed":
            vitals = {
                "systolic_bp_mmhg": random.randint(105, 165),
                "diastolic_bp_mmhg": random.randint(65, 102),
                "heart_rate_bpm": random.randint(58, 108),
                "spo2_pct": round(random.uniform(95.0, 99.8), 1),
                "temperature_c": round(random.uniform(36.3, 38.6), 1),
            }
            n_tests = random.choices([0, 1, 2, 3], weights=[0.22, 0.40, 0.26, 0.12])[0]
            chosen_tests = random.sample(TEST_CATALOG, n_tests)
            diag_tests = [
                {"test_code": tc, "test_name": tn, "category": cat, "price_inr": pr}
                for tc, tn, pr, cat in chosen_tests
            ]
            diag_total = sum(t["price_inr"] for t in diag_tests)
            total_bill = fee + diag_total
            payment_mode = "Insurance" if (pat["insurance_policy_id"] is not None and random.random() < 0.78) else random.choice(["UPI", "Card", "Cash"])
            wait_min = random.randint(5, 55)
        else:
            # Valid nulls for Cancelled / No-Show
            vitals = None
            diag_tests = []
            diag_total = 0
            total_bill = 0
            payment_mode = None
            wait_min = None

        apt = {
            "appointment_id": f"APT-{10000+i}",
            "patient_id": pat["patient_id"],
            "doctor_id": doc["doctor_id"],
            "facility_id": fac_id,
            "appointment_date": apt_date.isoformat(),
            "slot_time": random.choice(["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "14:00", "14:30", "15:00", "16:00", "17:00"]),
            "visit_type": visit_type,
            "status": status,
            "wait_time_minutes": wait_min,
            "consultation_fee_inr": fee if status == "Completed" else 0,
            "diagnostic_tests": diag_tests,
            "total_bill_inr": total_bill,
            "payment_mode": payment_mode,
            "vitals": vitals,
        }
        appointments_raw.append(apt)
        if status == "Completed" and pat["insurance_policy_id"] is not None:
            valid_completed_insured_apts.append((apt, pat))

    # Inject in-place fixable dirty anomalies on valid appointments:
    # (a) 45 mixed date formats
    for idx in range(10, 55):
        d_obj = date.fromisoformat(appointments_raw[idx]["appointment_date"])
        appointments_raw[idx]["appointment_date"] = format_dirty_date(d_obj)
    # (b) 35 status spelling / whitespace variants
    status_dirty_map = {
        "Completed": ["completed", "Competed", "Completed ", "COMPLETED"],
        "Cancelled": ["cancelled", "Canceled", "CANCELLED"],
        "No-Show": ["no-show", "No Show", "NOSHOW"],
    }
    for idx in range(100, 135):
        st = appointments_raw[idx]["status"]
        appointments_raw[idx]["status"] = random.choice(status_dirty_map[st])
    # (c) 25 stringified total_bill_inr values
    for idx in range(200, 225):
        appointments_raw[idx]["total_bill_inr"] = f"₹{appointments_raw[idx]['total_bill_inr']:,}"

    # Inject unrecoverable dirty rows to be quarantined (160 rows -> 2160 total):
    # 50 duplicates
    for idx in range(50):
        appointments_raw.append(dict(appointments_raw[idx * 30]))
    # 40 broken foreign keys (20 bad doctor_id, 20 bad patient_id)
    for j in range(1, 21):
        bad = dict(appointments_raw[j])
        bad["appointment_id"] = f"APT-91{j:03d}"
        bad["doctor_id"] = f"DOC-99{j}"
        appointments_raw.append(bad)
    for j in range(21, 41):
        bad = dict(appointments_raw[j])
        bad["appointment_id"] = f"APT-91{j:03d}"
        bad["patient_id"] = f"PAT-99{j}"
        appointments_raw.append(bad)
    # 35 invalid numerical ranges (negative bills or impossible systolic BP > 300)
    for j in range(1, 21):
        bad = dict(appointments_raw[300 + j])
        bad["appointment_id"] = f"APT-92{j:03d}"
        bad["total_bill_inr"] = -random.randint(500, 3000)
        appointments_raw.append(bad)
    for j in range(21, 36):
        bad = dict(appointments_raw[350 + j])
        bad["appointment_id"] = f"APT-92{j:03d}"
        bad["status"] = "Completed"
        bad["vitals"] = {"systolic_bp_mmhg": 420, "diastolic_bp_mmhg": 80, "heart_rate_bpm": 78, "spo2_pct": 98.0, "temperature_c": 37.0}
        appointments_raw.append(bad)
    # 35 missing required fields (null appointment_date or null patient_id)
    for j in range(1, 36):
        bad = dict(appointments_raw[400 + j])
        bad["appointment_id"] = f"APT-93{j:03d}"
        if j <= 18:
            bad["appointment_date"] = None
        else:
            bad["patient_id"] = None
        appointments_raw.append(bad)

    # --- 5. INSURANCE CLAIMS (1,000 clean + 25 dups + 25 broken apt FK + 20 approved>claimed + 15 missing insurer = 1,085 raw) ---
    random.shuffle(valid_completed_insured_apts)
    # Ensure we have at least 1,000 eligible appointments (if slightly fewer, draw from completed appointments with generated insurer)
    eligible_pool = list(valid_completed_insured_apts)
    if len(eligible_pool) < 1000:
        used_ids = {a["appointment_id"] for a, _ in eligible_pool}
        pat_by_id = {p["patient_id"]: p for p in clean_pat_list}
        for a in appointments_raw[:2000]:
            if a["status"] in ("Completed", "completed", "Competed", "Completed ", "COMPLETED") and a["appointment_id"] not in used_ids:
                p = pat_by_id[a["patient_id"]]
                eligible_pool.append((a, p))
                used_ids.add(a["appointment_id"])
            if len(eligible_pool) >= 1000:
                break

    claims_raw = []
    REJECTION_REASONS = [
        "Pre-existing condition waiting period",
        "Non-covered diagnostic screening",
        "Missing doctor prescription attachment",
        "Policy lapsed on service date",
        "Duplicate claim submission"
    ]
    for i in range(1000):
        apt, pat = eligible_pool[i]
        apt_bill = apt["total_bill_inr"]
        if isinstance(apt_bill, str):
            apt_bill = int(re.sub(r"[^0-9]", "", apt_bill))
        apt_dt_raw = apt["appointment_date"]
        # parse apt_dt
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y.%m.%d", "%b %d, %Y"):
            try:
                apt_dt = datetime.strptime(apt_dt_raw, fmt).date()
                break
            except ValueError:
                pass
        sub_dt = apt_dt + timedelta(days=random.randint(1, 14))
        c_status = random.choices(["Approved", "Partially Approved", "Rejected", "Pending"], weights=[0.62, 0.18, 0.12, 0.08])[0]
        if c_status == "Approved":
            approved_amt = apt_bill
            rej_reason = None
            settle_dt = (sub_dt + timedelta(days=random.randint(3, 18))).isoformat()
        elif c_status == "Partially Approved":
            approved_amt = int(round(apt_bill * random.uniform(0.55, 0.85) / 10) * 10)
            rej_reason = None
            settle_dt = (sub_dt + timedelta(days=random.randint(5, 22))).isoformat()
        elif c_status == "Rejected":
            approved_amt = 0
            rej_reason = random.choice(REJECTION_REASONS)
            settle_dt = (sub_dt + timedelta(days=random.randint(4, 15))).isoformat()
        else:
            approved_amt = None  # Valid null for Pending claims
            rej_reason = None
            settle_dt = None

        ins_name = pat["insurer_name"] if pat["insurer_name"] else random.choice(INSURERS)
        pol_id = pat["insurance_policy_id"] if pat["insurance_policy_id"] else f"POL-{random.randint(100000,999999)}"
        claim = {
            "claim_id": f"CLM-{20000+i+1}",
            "appointment_id": apt["appointment_id"],
            "patient_id": pat["patient_id"],
            "insurer_name": ins_name,
            "policy_id": pol_id,
            "submitted_date": sub_dt.isoformat(),
            "settled_date": settle_dt,
            "claim_status": c_status,
            "billing_breakdown": {
                "consultation_inr": apt["consultation_fee_inr"],
                "diagnostics_inr": apt_bill - apt["consultation_fee_inr"],
                "claimed_amount_inr": apt_bill,
                "approved_amount_inr": approved_amt,
                "patient_copay_inr": (apt_bill - approved_amt) if approved_amt is not None else None
            },
            "rejection_reason": rej_reason,  # Valid null unless Rejected
            "status_history": [
                {"stage": "Submitted", "date": sub_dt.isoformat()},
                *([{"stage": c_status, "date": settle_dt}] if settle_dt else [])
            ]
        }
        claims_raw.append(claim)

    # Inject fixable defects in claims:
    for idx in range(15, 35):
        claims_raw[idx]["insurer_name"] = random.choice(["star health", "HDFC Ergo ", "ICICI lombard", "niva bupa"])
    for idx in range(50, 70):
        claims_raw[idx]["billing_breakdown"]["claimed_amount_inr"] = str(claims_raw[idx]["billing_breakdown"]["claimed_amount_inr"])

    # Inject unrecoverable dirty rows (85 rows -> 1085 total):
    for idx in range(25):
        claims_raw.append(dict(claims_raw[idx * 20]))
    for j in range(1, 26):
        bad = json.loads(json.dumps(claims_raw[j]))
        bad["claim_id"] = f"CLM-91{j:03d}"
        bad["appointment_id"] = f"APT-999{j:02d}"
        claims_raw.append(bad)
    for j in range(1, 21):
        bad = json.loads(json.dumps(claims_raw[100 + j]))
        bad["claim_id"] = f"CLM-92{j:03d}"
        bad["claim_status"] = "Approved"
        c_amt = int(bad["billing_breakdown"]["claimed_amount_inr"])
        bad["billing_breakdown"]["approved_amount_inr"] = c_amt + 1500  # impossible: approved > claimed
        claims_raw.append(bad)
    for j in range(1, 16):
        bad = json.loads(json.dumps(claims_raw[150 + j]))
        bad["claim_id"] = f"CLM-93{j:03d}"
        bad["insurer_name"] = None
        claims_raw.append(bad)

    raw_bundle = {
        "facilities": facilities_raw,
        "doctors": doctors_raw,
        "patients": patients_raw,
        "appointments": appointments_raw,
        "insurance_claims": claims_raw,
    }
    for cname, docs in raw_bundle.items():
        with open(os.path.join(RAW_DIR, f"{cname}_raw.json"), "w", encoding="utf-8") as f:
            json.dump(docs, f, indent=2, ensure_ascii=False)
    return raw_bundle

# ---------------------------------------------------------------------------
# 2. CLEANING & VALIDATION PIPELINE WITH BEFORE/AFTER LOGGING
# ---------------------------------------------------------------------------
def parse_iso_date(val):
    if val is None or not isinstance(val, str):
        return None
    v = val.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y.%m.%d", "%b %d, %Y"):
        try:
            return datetime.strptime(v, fmt).date().isoformat()
        except ValueError:
            continue
    return None

def parse_inr(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return int(round(val))
    if isinstance(val, str):
        cleaned = re.sub(r"[^0-9\-]", "", val)
        if cleaned in ("", "-"):
            return None
        return int(cleaned)
    return None

CITY_NORM = {
    "new delhi": "New Delhi", "delhi": "New Delhi",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "noida": "Noida", "mumbai": "Mumbai",
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru",
    "hyderabad": "Hyderabad", "pune": "Pune", "jaipur": "Jaipur"
}
SPEC_NORM = {
    "cardiology": "Cardiology", "ortho": "Orthopaedics", "orthopaedics": "Orthopaedics",
    "internal medicine": "Internal Medicine", "dermatology": "Dermatology",
    "endocrinology": "Endocrinology", "paediatrics": "Paediatrics", "pediatrics": "Paediatrics",
    "neurology": "Neurology", "pathology & diagnostics": "Pathology & Diagnostics"
}
STATUS_NORM = {
    "completed": "Completed", "competed": "Completed",
    "cancelled": "Cancelled", "canceled": "Cancelled",
    "no-show": "No-Show", "no show": "No-Show", "noshow": "No-Show"
}
GENDER_NORM = {"m": "Male", "male": "Male", "f": "Female", "female": "Female", "non-binary": "Non-Binary"}
INSURER_NORM = {ins.lower(): ins for ins in INSURERS}

def clean_and_validate(raw):
    log = []

    def rec(collection, rule_id, issue_type, found_cnt, action, removed_cnt, fixed_cnt):
        log.append({
            "collection": collection,
            "rule_id": rule_id,
            "issue_category": issue_type,
            "anomalies_found": found_cnt,
            "remediation_action": action,
            "records_quarantined": removed_cnt,
            "records_standardized_in_place": fixed_cnt,
        })

    # 1. FACILITIES
    fac_clean = []
    seen_fac = set()
    dup_fac = 0
    city_fix_fac = 0
    for d in raw["facilities"]:
        doc = json.loads(json.dumps(d))
        if doc["facility_id"] in seen_fac:
            dup_fac += 1
            continue
        seen_fac.add(doc["facility_id"])
        orig_city = doc["city"]
        norm_city = CITY_NORM.get(orig_city.strip().lower(), orig_city.strip())
        if norm_city != orig_city:
            city_fix_fac += 1
            doc["city"] = norm_city
        fac_clean.append(doc)
    rec("facilities", "CLN-01", "Exact Duplicate Primary Keys", dup_fac, "Deduplicated by facility_id (kept first)", dup_fac, 0)
    rec("facilities", "CLN-02", "City Casing & Whitespace Variants", city_fix_fac, "Trimmed whitespace & mapped to Title Case canonical city", 0, city_fix_fac)
    valid_fac_ids = {d["facility_id"] for d in fac_clean}

    # 2. DOCTORS
    doc_clean = []
    seen_doc = set()
    dup_doc = spec_fix = fee_type_fix = bad_fk_doc = bad_fee_doc = 0
    for d in raw["doctors"]:
        doc = json.loads(json.dumps(d))
        if doc["doctor_id"] in seen_doc:
            dup_doc += 1
            continue
        seen_doc.add(doc["doctor_id"])
        if doc["facility_id"] not in valid_fac_ids:
            bad_fk_doc += 1
            continue
        if isinstance(doc["consultation_fee_inr"], str):
            fee_type_fix += 1
            doc["consultation_fee_inr"] = parse_inr(doc["consultation_fee_inr"])
        if doc["consultation_fee_inr"] is None or doc["consultation_fee_inr"] <= 0:
            bad_fee_doc += 1
            continue
        orig_sp = doc["specialty"]
        norm_sp = SPEC_NORM.get(orig_sp.strip().lower(), orig_sp.strip())
        if norm_sp != orig_sp:
            spec_fix += 1
            doc["specialty"] = norm_sp
        doc_clean.append(doc)
    rec("doctors", "CLN-03", "Duplicate doctor_id Records", dup_doc, "Deduplicated on doctor_id", dup_doc, 0)
    rec("doctors", "CLN-04", "Broken Foreign Key (facility_id)", bad_fk_doc, "Quarantined doctor referencing non-existent FAC-99", bad_fk_doc, 0)
    rec("doctors", "CLN-05", "Inconsistent Type (Stringified INR Fee)", fee_type_fix, "Stripped currency symbols/text and cast to integer", 0, fee_type_fix)
    rec("doctors", "CLN-06", "Invalid Numerical Range (Fee <= 0)", bad_fee_doc, "Quarantined negative consultation_fee_inr", bad_fee_doc, 0)
    rec("doctors", "CLN-07", "Spelling & Casing Variants (Specialty)", spec_fix, "Mapped aliases (Ortho, Pediatrics, uppercase) to canonical enum", 0, spec_fix)
    valid_doc_ids = {d["doctor_id"] for d in doc_clean}

    # 3. PATIENTS
    pat_clean = []
    seen_pat = set()
    dup_pat = miss_req_pat = dob_fmt_fix = bad_dob_pat = gen_fix = pcity_fix = 0
    for d in raw["patients"]:
        doc = json.loads(json.dumps(d))
        if doc["patient_id"] in seen_pat:
            dup_pat += 1
            continue
        seen_pat.add(doc["patient_id"])
        if not doc.get("full_name"):
            miss_req_pat += 1
            continue
        orig_dob = doc["date_of_birth"]
        iso_dob = parse_iso_date(orig_dob)
        if iso_dob is None or iso_dob > "2026-03-31":
            bad_dob_pat += 1
            continue
        if iso_dob != orig_dob:
            dob_fmt_fix += 1
            doc["date_of_birth"] = iso_dob
        orig_g = doc["gender"]
        norm_g = GENDER_NORM.get(orig_g.strip().lower(), orig_g.strip())
        if norm_g != orig_g:
            gen_fix += 1
            doc["gender"] = norm_g
        orig_c = doc["address"]["city"]
        norm_c = CITY_NORM.get(orig_c.strip().lower(), orig_c.strip())
        if norm_c != orig_c:
            pcity_fix += 1
            doc["address"]["city"] = norm_c
        pat_clean.append(doc)
    rec("patients", "CLN-08", "Duplicate patient_id Records", dup_pat, "Deduplicated on patient_id", dup_pat, 0)
    rec("patients", "CLN-09", "Missing Required Field (full_name)", miss_req_pat, "Quarantined records with null full_name", miss_req_pat, 0)
    rec("patients", "CLN-10", "Invalid Date Range (Future DOB > 2026-03-31)", bad_dob_pat, "Quarantined records with impossible future birth dates", bad_dob_pat, 0)
    rec("patients", "CLN-11", "Inconsistent Date Formats (DOB)", dob_fmt_fix, "Standardized DD/MM/YYYY, YYYY.MM.DD & text dates to ISO-8601", 0, dob_fmt_fix)
    rec("patients", "CLN-12", "Category Variants (Gender & City Aliases)", gen_fix + pcity_fix, "Mapped M/F/delhi/bangalore/gurgaon to canonical enums", 0, gen_fix + pcity_fix)
    valid_pat_ids = {d["patient_id"] for d in pat_clean}

    # 4. APPOINTMENTS
    apt_clean = []
    seen_apt = set()
    dup_apt = miss_req_apt = bad_fk_apt = bad_rng_apt = adate_fix = astat_fix = abill_fix = 0
    for d in raw["appointments"]:
        doc = json.loads(json.dumps(d))
        if doc["appointment_id"] in seen_apt:
            dup_apt += 1
            continue
        seen_apt.add(doc["appointment_id"])
        if not doc.get("appointment_date") or not doc.get("patient_id"):
            miss_req_apt += 1
            continue
        if doc["patient_id"] not in valid_pat_ids or doc["doctor_id"] not in valid_doc_ids or doc["facility_id"] not in valid_fac_ids:
            bad_fk_apt += 1
            continue
        orig_dt = doc["appointment_date"]
        iso_dt = parse_iso_date(orig_dt)
        if iso_dt != orig_dt:
            adate_fix += 1
            doc["appointment_date"] = iso_dt
        orig_st = doc["status"]
        norm_st = STATUS_NORM.get(orig_st.strip().lower(), orig_st.strip())
        if norm_st != orig_st:
            astat_fix += 1
            doc["status"] = norm_st
        if isinstance(doc["total_bill_inr"], str):
            abill_fix += 1
            doc["total_bill_inr"] = parse_inr(doc["total_bill_inr"])
        # Validate numerical ranges: bill >= 0 and systolic BP in [60, 260] when present
        bp_invalid = doc["vitals"] is not None and not (60 <= doc["vitals"]["systolic_bp_mmhg"] <= 260)
        if doc["total_bill_inr"] < 0 or bp_invalid:
            bad_rng_apt += 1
            continue
        apt_clean.append(doc)
    rec("appointments", "CLN-13", "Duplicate appointment_id Records", dup_apt, "Deduplicated on appointment_id", dup_apt, 0)
    rec("appointments", "CLN-14", "Missing Required Fields (date or patient_id)", miss_req_apt, "Quarantined records missing core scheduling keys", miss_req_apt, 0)
    rec("appointments", "CLN-15", "Broken Foreign Keys (patient_id / doctor_id)", bad_fk_apt, "Quarantined orphan appointments failing parent FK lookup", bad_fk_apt, 0)
    rec("appointments", "CLN-16", "Invalid Numerical Ranges (Bill < 0 or BP > 260)", bad_rng_apt, "Quarantined physically/financially impossible records", bad_rng_apt, 0)
    rec("appointments", "CLN-17", "Mixed Dates, Status Typos & String Bills", adate_fix + astat_fix + abill_fix, "ISO-8601 date cast, Competed->Completed, string ₹->int", 0, adate_fix + astat_fix + abill_fix)
    valid_apt_ids = {d["appointment_id"] for d in apt_clean}

    # 5. INSURANCE CLAIMS
    clm_clean = []
    seen_clm = set()
    dup_clm = bad_fk_clm = bad_amt_clm = miss_ins_clm = ins_fix = ctype_fix = 0
    for d in raw["insurance_claims"]:
        doc = json.loads(json.dumps(d))
        if doc["claim_id"] in seen_clm:
            dup_clm += 1
            continue
        seen_clm.add(doc["claim_id"])
        if not doc.get("insurer_name"):
            miss_ins_clm += 1
            continue
        if doc["appointment_id"] not in valid_apt_ids or doc["patient_id"] not in valid_pat_ids:
            bad_fk_clm += 1
            continue
        if isinstance(doc["billing_breakdown"]["claimed_amount_inr"], str):
            ctype_fix += 1
            doc["billing_breakdown"]["claimed_amount_inr"] = parse_inr(doc["billing_breakdown"]["claimed_amount_inr"])
        claimed = doc["billing_breakdown"]["claimed_amount_inr"]
        approved = doc["billing_breakdown"]["approved_amount_inr"]
        if approved is not None and (approved < 0 or approved > claimed):
            bad_amt_clm += 1
            continue
        orig_ins = doc["insurer_name"]
        norm_ins = INSURER_NORM.get(orig_ins.strip().lower(), orig_ins.strip())
        if norm_ins != orig_ins:
            ins_fix += 1
            doc["insurer_name"] = norm_ins
        clm_clean.append(doc)
    rec("insurance_claims", "CLN-18", "Duplicate claim_id Records", dup_clm, "Deduplicated on claim_id", dup_clm, 0)
    rec("insurance_claims", "CLN-19", "Missing Required Field (insurer_name)", miss_ins_clm, "Quarantined claims without payer identity", miss_ins_clm, 0)
    rec("insurance_claims", "CLN-20", "Broken Foreign Key (appointment_id)", bad_fk_clm, "Quarantined orphan claims referencing non-existent appointments", bad_fk_clm, 0)
    rec("insurance_claims", "CLN-21", "Invalid Financial Range (approved > claimed)", bad_amt_clm, "Quarantined claims violating approved_amount <= claimed_amount", bad_amt_clm, 0)
    rec("insurance_claims", "CLN-22", "Insurer Casing & Stringified Claim Amount", ins_fix + ctype_fix, "Canonicalized insurer names & cast claimed_amount_inr to int", 0, ins_fix + ctype_fix)

    clean_bundle = {
        "facilities": fac_clean,
        "doctors": doc_clean,
        "patients": pat_clean,
        "appointments": apt_clean,
        "insurance_claims": clm_clean,
    }
    for cname, docs in clean_bundle.items():
        with open(os.path.join(CLEAN_DIR, f"{cname}_clean.json"), "w", encoding="utf-8") as f:
            json.dump(docs, f, indent=2, ensure_ascii=False)

    # Save CSV cleaning log
    with open(os.path.join(OUT_DIR, "cleaning_validation_log.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0].keys()))
        w.writeheader()
        w.writerows(log)

    summary = {}
    for cname in raw:
        r_cnt = len(raw[cname])
        c_cnt = len(clean_bundle[cname])
        q_cnt = sum(x["records_quarantined"] for x in log if x["collection"] == cname)
        f_cnt = sum(x["records_standardized_in_place"] for x in log if x["collection"] == cname)
        assert r_cnt - q_cnt == c_cnt, f"Reconciliation failed for {cname}"
        summary[cname] = {"raw": r_cnt, "quarantined": q_cnt, "standardized_in_place": f_cnt, "clean": c_cnt}

    return clean_bundle, log, summary

# ---------------------------------------------------------------------------
# 3. VERIFIED EQUIVALENTS OF ALL 7 MONGODB QUERIES
# ---------------------------------------------------------------------------
def run_verified_queries(clean):
    fac_map = {d["facility_id"]: d for d in clean["facilities"]}
    doc_map = {d["doctor_id"]: d for d in clean["doctors"]}
    pat_map = {d["patient_id"]: d for d in clean["patients"]}
    apt_map = {d["appointment_id"]: d for d in clean["appointments"]}

    results = {}

    # Q1: Filter — Completed Q4 FY25-26 (2026-01-01 to 2026-03-31) appointments in FAC-01/FAC-02 (Delhi/Gurugram) with total_bill_inr >= 3000
    q1_matches = [
        a for a in clean["appointments"]
        if a["status"] == "Completed"
        and "2026-01-01" <= a["appointment_date"] <= "2026-03-31"
        and a["facility_id"] in ("FAC-01", "FAC-02")
        and a["total_bill_inr"] >= 3000
    ]
    q1_matches.sort(key=lambda x: (-x["total_bill_inr"], x["appointment_date"]))
    results["Q1_compound_filter"] = {
        "total_matching_documents": len(q1_matches),
        "sample_top_5": [
            {
                "appointment_id": a["appointment_id"],
                "appointment_date": a["appointment_date"],
                "facility_id": a["facility_id"],
                "total_bill_inr": a["total_bill_inr"],
                "diagnostic_test_count": len(a["diagnostic_tests"])
            } for a in q1_matches[:5]
        ]
    }

    # Q2: Projection — Insured patients in Bengaluru sorted by patient_id, projecting only patient_id, full_name, address.city, insurer_name, emergency_contact.phone
    q2_matches = [
        p for p in clean["patients"]
        if p["address"]["city"] == "Bengaluru" and p["insurance_policy_id"] is not None
    ]
    q2_matches.sort(key=lambda x: x["patient_id"])
    results["Q2_projection_embedded"] = {
        "total_matching_patients": len(q2_matches),
        "sample_first_5": [
            {
                "patient_id": p["patient_id"],
                "full_name": p["full_name"],
                "city": p["address"]["city"],
                "insurer_name": p["insurer_name"],
                "emergency_phone": p["emergency_contact"]["phone"]
            } for p in q2_matches[:5]
        ]
    }

    # Q3: Sort & Limit — Top 5 highest-billed completed appointments overall
    q3_sorted = sorted(
        [a for a in clean["appointments"] if a["status"] == "Completed"],
        key=lambda x: (-x["total_bill_inr"], x["appointment_date"], x["appointment_id"])
    )
    results["Q3_sort_top5_bills"] = [
        {
            "appointment_id": a["appointment_id"],
            "appointment_date": a["appointment_date"],
            "doctor_id": a["doctor_id"],
            "facility_id": a["facility_id"],
            "consultation_fee_inr": a["consultation_fee_inr"],
            "total_bill_inr": a["total_bill_inr"],
            "tests_ordered": [t["test_code"] for t in a["diagnostic_tests"]]
        } for a in q3_sorted[:5]
    ]

    # Q4: Counts & Valid-Null Verification
    status_counts = Counter(a["status"] for a in clean["appointments"])
    vitals_null_non_completed = sum(1 for a in clean["appointments"] if a["status"] != "Completed" and a["vitals"] is None)
    vitals_present_completed = sum(1 for a in clean["appointments"] if a["status"] == "Completed" and a["vitals"] is not None)
    self_pay_patients = sum(1 for p in clean["patients"] if p["insurance_policy_id"] is None)
    insured_patients = sum(1 for p in clean["patients"] if p["insurance_policy_id"] is not None)
    results["Q4_counts_and_null_audit"] = {
        "appointments_by_status": dict(status_counts),
        "completed_with_vitals": vitals_present_completed,
        "non_completed_with_valid_null_vitals": vitals_null_non_completed,
        "patients_insured": insured_patients,
        "patients_self_pay_valid_null_policy": self_pay_patients,
    }

    # Q5: Relationship-Aware Embedded Array Query ($unwind diagnostic_tests on Completed appointments)
    test_stats = defaultdict(lambda: {"orders": 0, "revenue_inr": 0, "category": ""})
    for a in clean["appointments"]:
        if a["status"] == "Completed":
            for t in a["diagnostic_tests"]:
                key = (t["test_code"], t["test_name"])
                test_stats[key]["orders"] += 1
                test_stats[key]["revenue_inr"] += t["price_inr"]
                test_stats[key]["category"] = t["category"]
    q5_rows = [
        {"test_code": k[0], "test_name": k[1], "category": v["category"], "order_count": v["orders"], "total_revenue_inr": v["revenue_inr"]}
        for k, v in test_stats.items()
    ]
    q5_rows.sort(key=lambda x: -x["total_revenue_inr"])
    results["Q5_embedded_diagnostic_revenue"] = {
        "total_diagnostic_orders": sum(r["order_count"] for r in q5_rows),
        "total_diagnostic_revenue_inr": sum(r["total_revenue_inr"] for r in q5_rows),
        "top_6_tests_by_revenue": q5_rows[:6]
    }

    # Q6: Relationship-Aware Referenced Query ($lookup insurance_claims -> appointments -> facilities)
    city_claims = defaultdict(lambda: {"total_claims": 0, "settled_claims": 0, "rejected_claims": 0, "claimed_inr": 0, "approved_inr": 0})
    for c in clean["insurance_claims"]:
        apt = apt_map[c["appointment_id"]]
        fac = fac_map[apt["facility_id"]]
        ct = fac["city"]
        city_claims[ct]["total_claims"] += 1
        city_claims[ct]["claimed_inr"] += c["billing_breakdown"]["claimed_amount_inr"]
        if c["claim_status"] == "Rejected":
            city_claims[ct]["rejected_claims"] += 1
        if c["billing_breakdown"]["approved_amount_inr"] is not None:
            city_claims[ct]["settled_claims"] += 1
            city_claims[ct]["approved_inr"] += c["billing_breakdown"]["approved_amount_inr"]
    q6_rows = []
    for ct, v in city_claims.items():
        rej_rate = round(100.0 * v["rejected_claims"] / v["total_claims"], 2)
        appr_ratio = round(100.0 * v["approved_inr"] / v["claimed_inr"], 2)
        q6_rows.append({
            "city": ct,
            "total_claims": v["total_claims"],
            "rejected_claims": v["rejected_claims"],
            "rejection_rate_pct": rej_rate,
            "total_claimed_inr": v["claimed_inr"],
            "total_approved_inr": v["approved_inr"],
            "payout_ratio_pct": appr_ratio
        })
    q6_rows.sort(key=lambda x: -x["total_claimed_inr"])
    results["Q6_lookup_claims_by_city"] = q6_rows

    # Q7: Relationship-Aware Referenced Query ($lookup appointments -> doctors grouped by specialty)
    spec_stats = defaultdict(lambda: {"completed_apts": 0, "total_revenue_inr": 0, "wait_sum": 0})
    for a in clean["appointments"]:
        if a["status"] == "Completed":
            sp = doc_map[a["doctor_id"]]["specialty"]
            spec_stats[sp]["completed_apts"] += 1
            spec_stats[sp]["total_revenue_inr"] += a["total_bill_inr"]
            spec_stats[sp]["wait_sum"] += a["wait_time_minutes"]
    q7_rows = []
    for sp, v in spec_stats.items():
        q7_rows.append({
            "specialty": sp,
            "completed_appointments": v["completed_apts"],
            "total_revenue_inr": v["total_revenue_inr"],
            "avg_bill_inr": round(v["total_revenue_inr"] / v["completed_apts"], 2),
            "avg_wait_minutes": round(v["wait_sum"] / v["completed_apts"], 1)
        })
    q7_rows.sort(key=lambda x: -x["total_revenue_inr"])
    results["Q7_lookup_specialty_revenue"] = {
        "reconciled_completed_appointments": sum(r["completed_appointments"] for r in q7_rows),
        "reconciled_total_revenue_inr": sum(r["total_revenue_inr"] for r in q7_rows),
        "by_specialty": q7_rows
    }

    with open(os.path.join(OUT_DIR, "assignment1_query_outputs.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    return results

if __name__ == "__main__":
    raw_data = generate_raw_datasets()
    clean_data, cleaning_log, recon_summary = clean_and_validate(raw_data)
    q_results = run_verified_queries(clean_data)
    with open(os.path.join(OUT_DIR, "reconciliation_summary.json"), "w", encoding="utf-8") as f:
        json.dump(recon_summary, f, indent=2)
    print("Assignment 1 generation, cleaning, validation & query verification complete!")
    print(json.dumps(recon_summary, indent=2))
