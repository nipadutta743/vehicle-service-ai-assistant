import re


CRITICAL_PATTERNS = {
    "brake": [
        r"\bbrake(s)?\s+(are\s+)?(completely\s+)?(fail|failed|failing|failure)\b",
        r"\bbrake(s)?\s+(are\s+)?(not\s+working|stopped\s+working)\b",
        r"\bbrake\s+pedal\b.*\b(not\s+working|failed|failure|failing|soft|sinking)\b",
        r"\bbrake\s+pedal\b.*\b(no\s+response|no\s+braking)\b",
        r"\bbrake(s)?\s+.*\b(not\s+working|failed|failure|failing)\b",
        r"\bno\s+brake(s)?\b",
        r"\bbrake(s)?\s+(are\s+)?gone\b",
        r"\b(can't|cannot)\s+brake\b",
        r"\bbrake(s)?\b.*\b(fail|failed|failing|failure)\b",
        r"\bbrake\s+problem\b",
        r"\bbraking\s+problem\b",
        r"\bserious\s+brake\b",
        r"\bserious\s+braking\b",
        r"\bvehicle\s+is\s+not\s+stopping\b",
        r"\bcar\s+is\s+not\s+stopping\b",
        r"\bvehicle\s+won't\s+stop\b",
        r"\bcar\s+won't\s+stop\b",
    ],

    "steering": [
        r"\bsteering\b.*\b(failed|failing|failure|lost|not\s+working)\b",
        r"\b(can't|cannot)\s+steer\b",
        r"\bsteering\s+problem\b",
        r"\bserious\s+steering\b",
        r"\bsteering\s+wheel\b.*\b(not\s+working|failed|lost|stuck)\b",
    ],

    "tyre": [
        r"\btyre\b.*\b(blowout|burst|bursting|blown|flat|failure)\b",
        r"\btire\b.*\b(blowout|burst|bursting|blown|flat|failure)\b",
        r"\b(flat|burst|blown)\s+(tyre|tire)\b",
        r"\btyre\s+problem\b",
        r"\btire\s+problem\b",
    ],

    "fuel leak": [
        r"\bfuel\s+leak\b",
        r"\bpetrol\s+leak\b",
        r"\bdiesel\s+leak\b",
        r"\bfuel\s+is\s+leaking\b",
        r"\bpetrol\s+is\s+leaking\b",
        r"\bdiesel\s+is\s+leaking\b",
    ],

    "electrical fire": [
        r"\b(electrical\s+fire|electrical\s+smoke)\b",
        r"\bsmoke\b.*\b(wiring|wire|electrical)\b",
        r"\b(wiring|wire)\b.*\b(smoke|burning|fire)\b",
        r"\bburning\s+wire\b",
        r"\belectrical\s+problem\b.*\bfire\b",
    ],
}


def check_safety(question: str):
    text = question.lower().strip()

    matched = []

    for label, patterns in CRITICAL_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text):
                matched.append(label)
                break

    if not matched:
        return {
            "critical": False,
            "message": ""
        }

    issues = ", ".join(sorted(set(matched)))

    return {
        "critical": True,
        "message": (
            f"Critical safety symptom detected ({issues}). "
            "Stop using the vehicle if it is unsafe to operate and "
            "contact a qualified technician/service centre. "
            "This assistant will not provide dangerous step-by-step "
            "repair instructions."
        ),
    }