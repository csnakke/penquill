"""
CVSS v3.1 base score calculator.
Reference: https://www.first.org/cvss/v3.1/specification-document
"""
import math
from typing import Optional


# Metric value mappings
_METRIC_VALUES: dict[str, dict[str, float]] = {
    # Attack Vector
    "AV": {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2},
    # Attack Complexity
    "AC": {"L": 0.77, "H": 0.44},
    # Privileges Required (no scope change)
    "PR_no_sc": {"N": 0.85, "L": 0.62, "H": 0.27},
    # Privileges Required (scope changed)
    "PR_sc": {"N": 0.85, "L": 0.68, "H": 0.50},
    # User Interaction
    "UI": {"N": 0.85, "R": 0.62},
    # Scope
    "S": {"U": 0.0, "C": 1.0},
    # Confidentiality Impact
    "C": {"N": 0.0, "L": 0.22, "H": 0.56},
    # Integrity Impact
    "I": {"N": 0.0, "L": 0.22, "H": 0.56},
    # Availability Impact
    "A": {"N": 0.0, "L": 0.22, "H": 0.56},
}

# Metric abbreviation → full name
_METRIC_NAMES: dict[str, str] = {
    "AV": "attackVector",
    "AC": "attackComplexity",
    "PR": "privilegesRequired",
    "UI": "userInteraction",
    "S": "scope",
    "C": "confidentialityImpact",
    "I": "integrityImpact",
    "A": "availabilityImpact",
}

_AV_NAMES = {"N": "Network", "A": "Adjacent", "L": "Local", "P": "Physical"}
_AC_NAMES = {"L": "Low", "H": "High"}
_PR_NAMES = {"N": "None", "L": "Low", "H": "High"}
_UI_NAMES = {"N": "None", "R": "Required"}
_S_NAMES = {"U": "Unchanged", "C": "Changed"}
_IMP_NAMES = {"N": "None", "L": "Low", "H": "High"}


def parse_vector(vector: str) -> dict:
    """Parse a CVSS v3.1 vector string into a metrics dict."""
    vector = vector.strip()
    # Accept with or without prefix
    if vector.startswith("CVSS:3.1/"):
        vector = vector[len("CVSS:3.1/"):]
    elif vector.startswith("CVSS:3.0/"):
        vector = vector[len("CVSS:3.0/"):]

    parts = vector.split("/")
    raw: dict[str, str] = {}
    for part in parts:
        if ":" not in part:
            raise ValueError(f"Invalid metric component: {part!r}")
        key, val = part.split(":", 1)
        raw[key] = val

    required = {"AV", "AC", "PR", "UI", "S", "C", "I", "A"}
    missing = required - set(raw.keys())
    if missing:
        raise ValueError(f"Missing required CVSS metrics: {missing}")

    # Validate values
    valid_values: dict[str, set] = {
        "AV": {"N", "A", "L", "P"},
        "AC": {"L", "H"},
        "PR": {"N", "L", "H"},
        "UI": {"N", "R"},
        "S": {"U", "C"},
        "C": {"N", "L", "H"},
        "I": {"N", "L", "H"},
        "A": {"N", "L", "H"},
    }
    for key, val in raw.items():
        if key in valid_values and val not in valid_values[key]:
            raise ValueError(f"Invalid value {val!r} for metric {key!r}")

    return {
        "AV": raw["AV"],
        "AC": raw["AC"],
        "PR": raw["PR"],
        "UI": raw["UI"],
        "S": raw["S"],
        "C": raw["C"],
        "I": raw["I"],
        "A": raw["A"],
        "attackVector": _AV_NAMES.get(raw["AV"], raw["AV"]),
        "attackComplexity": _AC_NAMES.get(raw["AC"], raw["AC"]),
        "privilegesRequired": _PR_NAMES.get(raw["PR"], raw["PR"]),
        "userInteraction": _UI_NAMES.get(raw["UI"], raw["UI"]),
        "scope": _S_NAMES.get(raw["S"], raw["S"]),
        "confidentialityImpact": _IMP_NAMES.get(raw["C"], raw["C"]),
        "integrityImpact": _IMP_NAMES.get(raw["I"], raw["I"]),
        "availabilityImpact": _IMP_NAMES.get(raw["A"], raw["A"]),
    }


def calculate_score(metrics: dict) -> float:
    """
    Calculate CVSS v3.1 base score from a parsed metrics dict.
    Implements the official formula from the CVSS 3.1 specification.
    """
    av = metrics["AV"]
    ac = metrics["AC"]
    pr = metrics["PR"]
    ui = metrics["UI"]
    s = metrics["S"]
    c = metrics["C"]
    i = metrics["I"]
    a = metrics["A"]

    scope_changed = s == "C"

    # Exploitability sub-score
    av_val = _METRIC_VALUES["AV"][av]
    ac_val = _METRIC_VALUES["AC"][ac]
    pr_val = _METRIC_VALUES["PR_sc"][pr] if scope_changed else _METRIC_VALUES["PR_no_sc"][pr]
    ui_val = _METRIC_VALUES["UI"][ui]

    exploitability = 8.22 * av_val * ac_val * pr_val * ui_val

    # Impact sub-score
    c_val = _METRIC_VALUES["C"][c]
    i_val = _METRIC_VALUES["I"][i]
    a_val = _METRIC_VALUES["A"][a]

    iss_base = 1.0 - ((1.0 - c_val) * (1.0 - i_val) * (1.0 - a_val))

    if scope_changed:
        impact = 7.52 * (iss_base - 0.029) - 3.25 * pow(iss_base - 0.02, 15.0)
    else:
        impact = 6.42 * iss_base

    if impact <= 0.0:
        return 0.0

    if scope_changed:
        base_score = min(1.08 * (impact + exploitability), 10.0)
    else:
        base_score = min(impact + exploitability, 10.0)

    # Round up to 1 decimal place (CVSS spec uses "roundup" function)
    return _roundup(base_score)


def _roundup(value: float) -> float:
    """CVSS 3.1 Roundup function — rounds up to nearest 0.1."""
    int_input = round(value * 100000)
    if int_input % 10000 == 0:
        return int_input / 100000
    return math.floor(int_input / 10000) / 10.0


def score_to_severity(score: float) -> str:
    """Convert a CVSS numeric score to a severity label."""
    if score == 0.0:
        return "none"
    elif score < 4.0:
        return "low"
    elif score < 7.0:
        return "medium"
    elif score < 9.0:
        return "high"
    else:
        return "critical"
