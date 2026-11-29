from dataclasses import dataclass, field
from datetime import date, datetime
from typing import List


@dataclass
class BloodUnit:
    unit_id: str
    blood_type: str
    hospital: str
    collected_date: date
    expiry_date: date
    volume_ml: int = 450

    def is_expired(self, ref_date: date = None) -> bool:
        ref = ref_date or date.today()
        return ref > self.expiry_date

    def days_until_expiry(self, ref_date: date = None) -> int:
        ref = ref_date or date.today()
        return (self.expiry_date - ref).days


@dataclass
class Donor:
    donor_id: str
    full_name: str
    blood_type: str
    district: str
    phone: str
    last_donation_date: date
    verified: bool = True
    completed_donations: int = 1

    def is_eligible(self, ref_date: date = None) -> bool:
        """Enforces standard 90-day medical recovery interval between donations."""
        ref = ref_date or date.today()
        return (ref - self.last_donation_date).days >= 90


@dataclass
class EmergencyRequest:
    request_id: str
    hospital: str
    district: str
    patient_blood_type: str
    units_needed: int
    urgency: str  # "CRITICAL", "HIGH", "ROUTINE"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="minutes"))
