from datetime import date
from typing import Dict, List, Tuple
from .models import BloodUnit, Donor, EmergencyRequest
from .compatibility import get_compatible_types


class BloodBridgeEngine:
    def __init__(self, inventory: List[BloodUnit], donors: List[Donor]):
        self.inventory = inventory
        self.donors = donors

    def get_expiring_soon_alerts(self, threshold_days: int = 5, ref_date: date = None) -> List[BloodUnit]:
        """Returns valid units expiring within `threshold_days` to prevent hospital waste."""
        ref = ref_date or date.today()
        alerts = [
            u for u in self.inventory
            if not u.is_expired(ref) and u.days_until_expiry(ref) <= threshold_days
        ]
        return sorted(alerts, key=lambda u: u.expiry_date)

    def allocate_from_inventory(self, request: EmergencyRequest, ref_date: date = None) -> Tuple[List[BloodUnit], int]:
        """
        Allocates compatible blood units using FIFO (oldest non-expired stock first),
        prioritizing the requesting hospital before inter-hospital transfers.
        """
        ref = ref_date or date.today()
        compatible_types = get_compatible_types(request.patient_blood_type)

        candidates = [
            u for u in self.inventory
            if u.blood_type in compatible_types and not u.is_expired(ref)
        ]

        # Sort by: 1) Same hospital first, 2) Exact blood type match, 3) Earliest expiry (FIFO)
        candidates.sort(
            key=lambda u: (
                0 if u.hospital == request.hospital else 1,
                0 if u.blood_type == request.patient_blood_type else 1,
                u.expiry_date,
            )
        )

        allocated = candidates[: request.units_needed]
        allocated_ids = {u.unit_id for u in allocated}
        self.inventory = [u for u in self.inventory if u.unit_id not in allocated_ids]

        deficit = max(0, request.units_needed - len(allocated))
        return allocated, deficit

    def rank_emergency_donors(self, request: EmergencyRequest, ref_date: date = None) -> List[Dict]:
        """
        Scores and ranks eligible donors when hospital stock is insufficient.
        Scoring factors:
          +50 pts: Same district as hospital (fast arrival)
          +30 pts: Exact blood type match (preserves universal O- stock)
          +20 pts: Verified medical profile
          +2 pts per past completed donation (up to +20 pts)
        """
        ref = ref_date or date.today()
        compatible_types = get_compatible_types(request.patient_blood_type)
        ranked = []

        for donor in self.donors:
            if donor.blood_type not in compatible_types or not donor.is_eligible(ref):
                continue

            score = 0
            if donor.district.lower() == request.district.lower():
                score += 50
            if donor.blood_type == request.patient_blood_type:
                score += 30
            if donor.verified:
                score += 20
            score += min(donor.completed_donations * 2, 20)

            ranked.append({
                "donor_id": donor.donor_id,
                "name": donor.full_name,
                "blood_type": donor.blood_type,
                "district": donor.district,
                "phone": donor.phone,
                "match_score": score,
            })

        return sorted(ranked, key=lambda d: d["match_score"], reverse=True)
