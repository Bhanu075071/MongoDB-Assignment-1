// ============================================================================
// BDMA Assignment 1 — MongoDB Basics & Data Preparation
// Student: Bhanu Pratap Singh | Roll No.: 075071 | FORE School of Management
// Database: medcare_bdma_a1 (MedCare Diagnostics & Outpatient Care Network)
// ============================================================================
// STEP 0 (Terminal / Compass Import Commands — run in system shell first):
//   mongoimport --db medcare_bdma_a1 --collection facilities       --file data/cleaned/facilities_clean.json       --jsonArray --drop
//   mongoimport --db medcare_bdma_a1 --collection doctors          --file data/cleaned/doctors_clean.json          --jsonArray --drop
//   mongoimport --db medcare_bdma_a1 --collection patients         --file data/cleaned/patients_clean.json         --jsonArray --drop
//   mongoimport --db medcare_bdma_a1 --collection appointments     --file data/cleaned/appointments_clean.json     --jsonArray --drop
//   mongoimport --db medcare_bdma_a1 --collection insurance_claims --file data/cleaned/insurance_claims_clean.json --jsonArray --drop
//
// Run this script via: mongosh scripts/assignment1_mongosh_queries.js
// ============================================================================

use("medcare_bdma_a1");

// --- PART A: Runnable Creation / Insertion Demo (Idempotent Sandbox Check) ---
db.demo_smoke_test.drop();
db.demo_smoke_test.insertMany([
  {
    facility_id: "FAC-TEST-01",
    facility_name: "MedCare Connaught Place Express",
    city: "New Delhi",
    state: "Delhi",
    pincode: "110001",
    facility_type: "Diagnostic Center",
    consultation_rooms: 18,
    nabl_accredited: true,
    opened_date: "2026-01-15"
  },
  {
    facility_id: "FAC-TEST-02",
    facility_name: "MedCare Golf Course Road Clinic",
    city: "Gurugram",
    state: "Haryana",
    pincode: "122009",
    facility_type: "Multi-Specialty OPD",
    consultation_rooms: 24,
    nabl_accredited: true,
    opened_date: "2026-02-01"
  }
]);
print("\n=== DEMO INSERT VERIFICATION ===");
printjson(db.demo_smoke_test.find({}, { _id: 0, facility_id: 1, facility_name: 1, city: 1 }).toArray());
db.demo_smoke_test.drop();

// --- PART B: Index Creation for Primary Keys & Relationship Lookups ---
db.facilities.createIndex({ facility_id: 1 }, { unique: true });
db.doctors.createIndex({ doctor_id: 1 }, { unique: true });
db.doctors.createIndex({ facility_id: 1, specialty: 1 });
db.patients.createIndex({ patient_id: 1 }, { unique: true });
db.patients.createIndex({ "address.city": 1, insurance_policy_id: 1 });
db.appointments.createIndex({ appointment_id: 1 }, { unique: true });
db.appointments.createIndex({ status: 1, appointment_date: 1, facility_id: 1 });
db.appointments.createIndex({ doctor_id: 1, patient_id: 1 });
db.insurance_claims.createIndex({ claim_id: 1 }, { unique: true });
db.insurance_claims.createIndex({ appointment_id: 1, claim_status: 1 });

// --- Q1: Compound Filter (NCR High-Value Completed Appointments in Q4 FY25-26) ---
print("\n=== Q1: High-Value Completed Q4 FY25-26 Appointments in Delhi/Gurugram ===");
const q1Filter = {
  status: "Completed",
  appointment_date: { $gte: "2026-01-01", $lte: "2026-03-31" },
  facility_id: { $in: ["FAC-01", "FAC-02"] },
  total_bill_inr: { $gte: 3000 }
};
print("Total matching documents:", db.appointments.countDocuments(q1Filter));
printjson(
  db.appointments.find(
    q1Filter,
    { _id: 0, appointment_id: 1, appointment_date: 1, facility_id: 1, total_bill_inr: 1, diagnostic_tests: 1 }
  ).sort({ total_bill_inr: -1, appointment_date: 1 }).limit(5).toArray()
);

// --- Q2: Projection & Embedded Dot-Notation Query (Insured Bengaluru Patients) ---
print("\n=== Q2: Insured Patients in Bengaluru (Projected Directory) ===");
const q2Filter = {
  "address.city": "Bengaluru",
  insurance_policy_id: { $ne: null }
};
print("Total matching patients:", db.patients.countDocuments(q2Filter));
printjson(
  db.patients.find(
    q2Filter,
    { _id: 0, patient_id: 1, full_name: 1, "address.city": 1, insurer_name: 1, "emergency_contact.phone": 1 }
  ).sort({ patient_id: 1 }).limit(5).toArray()
);

// --- Q3: Sorting & Top-N Limiting (Top 5 Highest-Billed Completed Appointments) ---
print("\n=== Q3: Top 5 Highest-Billed Completed Appointments ===");
printjson(
  db.appointments.find(
    { status: "Completed" },
    { _id: 0, appointment_id: 1, appointment_date: 1, doctor_id: 1, facility_id: 1, consultation_fee_inr: 1, total_bill_inr: 1, "diagnostic_tests.test_code": 1 }
  ).sort({ total_bill_inr: -1, appointment_date: 1, appointment_id: 1 }).limit(5).toArray()
);

// --- Q4: Counts & Valid-Null Audit ---
print("\n=== Q4: Status Counts & Valid-Null Integrity Checks ===");
print("Completed:", db.appointments.countDocuments({ status: "Completed" }));
print("Cancelled:", db.appointments.countDocuments({ status: "Cancelled" }));
print("No-Show:", db.appointments.countDocuments({ status: "No-Show" }));
print("Completed with vitals present:", db.appointments.countDocuments({ status: "Completed", vitals: { $ne: null } }));
print("Non-completed with valid null vitals:", db.appointments.countDocuments({ status: { $ne: "Completed" }, vitals: null }));
print("Insured patients:", db.patients.countDocuments({ insurance_policy_id: { $ne: null } }));
print("Self-pay patients (valid null policy):", db.patients.countDocuments({ insurance_policy_id: null }));

// --- Q5: Relationship-Aware Embedded Array Query ($unwind diagnostic_tests) ---
print("\n=== Q5: Top 6 Diagnostic Tests by Revenue (Embedded Array Pipeline) ===");
printjson(
  db.appointments.aggregate([
    { $match: { status: "Completed" } },
    { $unwind: "$diagnostic_tests" },
    {
      $group: {
        _id: { test_code: "$diagnostic_tests.test_code", test_name: "$diagnostic_tests.test_name", category: "$diagnostic_tests.category" },
        order_count: { $sum: 1 },
        total_revenue_inr: { $sum: "$diagnostic_tests.price_inr" }
      }
    },
    {
      $project: {
        _id: 0,
        test_code: "$_id.test_code",
        test_name: "$_id.test_name",
        category: "$_id.category",
        order_count: 1,
        total_revenue_inr: 1
      }
    },
    { $sort: { total_revenue_inr: -1 } },
    { $limit: 6 }
  ]).toArray()
);

// --- Q6: Relationship-Aware Referenced Query ($lookup claims -> appointments -> facilities) ---
print("\n=== Q6: Insurance Claim Volume, Payout Ratio & Rejection Rate by City ===");
printjson(
  db.insurance_claims.aggregate([
    {
      $lookup: {
        from: "appointments",
        localField: "appointment_id",
        foreignField: "appointment_id",
        as: "apt"
      }
    },
    { $unwind: "$apt" },
    {
      $lookup: {
        from: "facilities",
        localField: "apt.facility_id",
        foreignField: "facility_id",
        as: "fac"
      }
    },
    { $unwind: "$fac" },
    {
      $group: {
        _id: "$fac.city",
        total_claims: { $sum: 1 },
        rejected_claims: { $sum: { $cond: [{ $eq: ["$claim_status", "Rejected"] }, 1, 0] } },
        total_claimed_inr: { $sum: "$billing_breakdown.claimed_amount_inr" },
        total_approved_inr: { $sum: { $ifNull: ["$billing_breakdown.approved_amount_inr", 0] } }
      }
    },
    {
      $project: {
        _id: 0,
        city: "$_id",
        total_claims: 1,
        rejected_claims: 1,
        rejection_rate_pct: { $round: [{ $multiply: [{ $divide: ["$rejected_claims", "$total_claims"] }, 100] }, 2] },
        total_claimed_inr: 1,
        total_approved_inr: 1,
        payout_ratio_pct: { $round: [{ $multiply: [{ $divide: ["$total_approved_inr", "$total_claimed_inr"] }, 100] }, 2] }
      }
    },
    { $sort: { total_claimed_inr: -1 } }
  ]).toArray()
);

// --- Q7: Relationship-Aware Referenced Query ($lookup appointments -> doctors by specialty) ---
print("\n=== Q7: Completed Appointment Volume, Revenue & Avg Wait Time by Specialty ===");
printjson(
  db.appointments.aggregate([
    { $match: { status: "Completed" } },
    {
      $lookup: {
        from: "doctors",
        localField: "doctor_id",
        foreignField: "doctor_id",
        as: "doc"
      }
    },
    { $unwind: "$doc" },
    {
      $group: {
        _id: "$doc.specialty",
        completed_appointments: { $sum: 1 },
        total_revenue_inr: { $sum: "$total_bill_inr" },
        avg_wait_minutes: { $avg: "$wait_time_minutes" }
      }
    },
    {
      $project: {
        _id: 0,
        specialty: "$_id",
        completed_appointments: 1,
        total_revenue_inr: 1,
        avg_bill_inr: { $round: [{ $divide: ["$total_revenue_inr", "$completed_appointments"] }, 2] },
        avg_wait_minutes: { $round: ["$avg_wait_minutes", 1] }
      }
    },
    { $sort: { total_revenue_inr: -1 } }
  ]).toArray()
);
