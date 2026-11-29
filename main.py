from datetime import date, timedelta
from blood_bridge.models import BloodUnit, Donor, EmergencyRequest
from blood_bridge.engine import BloodBridgeEngine
from blood_bridge.storage import DispatchLogger


def seed_sample_data(today: date):
    inventory = [
        BloodUnit("U-101", "O-", "CHU Oran", today - timedelta(days=38), today + timedelta(days=4)),
        BloodUnit("U-102", "A+", "CHU Oran", today - timedelta(days=15), today + timedelta(days=27)),
        BloodUnit("U-103", "B-", "EHU 1er Novembre", today - timedelta(days=20), today + timedelta(days=22)),
        BloodUnit("U-104", "O+", "CHU Mustapha", today - timedelta(days=39), today + timedelta(days=3)),
    ]

    donors = [
        Donor("D-01", "Yacine Benali", "O-", "Oran Centre", "+213-550-11-22-33", today - timedelta(days=120), True, 6),
        Donor("D-02", "Amira Khelifi", "B-", "Bir El Djir", "+213-661-44-55-66", today - timedelta(days=140), True, 4),
        Donor("D-03", "Karim Mansouri", "O-", "Bir El Djir", "+213-770-77-88-99", today - timedelta(days=45), True, 8),  # Ineligible (<90d)
        Donor("D-04", "Nadia Touati", "O-", "Es-Senia", "+213-552-99-00-11", today - timedelta(days=200), True, 3),
    ]
    return inventory, donors


def run_demo():
    today = date.today()
    inventory, donors = seed_sample_data(today)
    engine = BloodBridgeEngine(inventory, donors)
    logger = DispatchLogger()

    print("=" * 62)
    print("   BLOODBRIDGE-DZ | HOSPITAL BLOOD BANK & DISPATCH SYSTEM")
    print("=" * 62)

    # 1. Check Expiry Alerts
    expiring = engine.get_expiring_soon_alerts(threshold_days=5, ref_date=today)
    print(f"\n[1] EXPIRY RISK ALERTS ({len(expiring)} units expiring within 5 days):")
    for unit in expiring:
        print(f"    ⚠️  Unit {unit.unit_id} ({unit.blood_type}) at {unit.hospital} — {unit.days_until_expiry(today)} days left")

    # 2. Process Critical Hospital Request
    request = EmergencyRequest(
        request_id="REQ-2026-089",
        hospital="EHU 1er Novembre",
        district="Bir El Djir",
        patient_blood_type="B-",
        units_needed=3,
        urgency="CRITICAL",
    )

    print(f"\n[2] PROCESSING EMERGENCY REQUEST {request.request_id}:")
    print(f"    Hospital: {request.hospital} ({request.district}) | Blood Needed: {request.patient_blood_type} x{request.units_needed} [{request.urgency}]")

    allocated, deficit = engine.allocate_from_inventory(request, ref_date=today)
    print(f"\n    -> Allocated from Blood Banks ({len(allocated)}/{request.units_needed} units):")
    for u in allocated:
        source_tag = "Local Stock" if u.hospital == request.hospital else f"Transfer from {u.hospital}"
        print(f"       ✅ {u.unit_id} [{u.blood_type}] ({source_tag}, expires in {u.days_until_expiry(today)}d)")

    # 3. Mobilize Ranked Donors for Remaining Deficit
    ranked_donors = []
    if deficit > 0:
        ranked_donors = engine.rank_emergency_donors(request, ref_date=today)
        print(f"\n    -> Stock Deficit: {deficit} unit(s). Top Ranked Eligible Donors to Alert:")
        for d in ranked_donors:
            print(f"       🩸 {d['name']} [{d['blood_type']}] | District: {d['district']} | Score: {d['match_score']}/120 | Tel: {d['phone']}")

    # 4. Save Audit Record
    logger.record_dispatch({
        "request_id": request.request_id,
        "hospital": request.hospital,
        "blood_type": request.patient_blood_type,
        "units_allocated": [u.unit_id for u in allocated],
        "deficit_units": deficit,
        "alerted_donors": [d["donor_id"] for d in ranked_donors],
    })
    print("\n[3] Audit log saved to `dispatch_audit_log.json`.")


if __name__ == "__main__":
    run_demo()
