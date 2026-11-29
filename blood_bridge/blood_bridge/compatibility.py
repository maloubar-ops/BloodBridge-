from typing import List

# Clinical Red Blood Cell (RBC) Compatibility: Recipient -> Compatible Donor Types
COMPATIBLE_DONORS = {
    "O-":  ["O-"],
    "O+":  ["O-", "O+"],
    "A-":  ["O-", "A-"],
    "A+":  ["O-", "O+", "A-", "A+"],
    "B-":  ["O-", "B-"],
    "B+":  ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"],
    "AB+": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
}


def get_compatible_types(recipient_blood_type: str) -> List[str]:
    bt = recipient_blood_type.strip().upper()
    if bt not in COMPATIBLE_DONORS:
        raise ValueError(f"Invalid ABO/Rh blood type: {recipient_blood_type}")
    return COMPATIBLE_DONORS[bt]


def can_donate(donor_type: str, recipient_type: str) -> bool:
    return donor_type.strip().upper() in get_compatible_types(recipient_type)
