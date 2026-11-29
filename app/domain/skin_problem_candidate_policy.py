"""Structural candidate restrictions derived from Skin Problem Space Map V0.1.

These are conservative workflow gates, not medical diagnoses or Need acceptance.
They prevent context, descriptor, clinical-anchor, and safety/referral records
from entering the ordinary product-candidate suitability queue.
"""

PROBLEM_CANDIDATE_BLOCKERS = {
    # State descriptor, not an independent Problem.
    "P04": "PROBLEM_DESCRIPTOR_ONLY",
    # Map boundary is explicitly open; do not treat it as a reviewable match.
    "P43": "PROBLEM_BOUNDARY_OPEN",
    # Clinical anchors / clinical conditions / clinical-severity anchors.
    "P06": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P12": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P14": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P16": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P18": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P21": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P23": "PROBLEM_PARKED_EVIDENCE_BOUNDARY",
    "P26": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P27": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P28": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P29": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P30": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P31": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P32": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P34": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P35": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P36": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P37": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P38": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P39": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P40": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P41": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P42": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P44": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P45": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P46": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P47": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P48": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    # Explicit Safety / Referral signals.
    "P49": "PROBLEM_SAFETY_REFERRAL_ONLY",
    "P50": "PROBLEM_SAFETY_REFERRAL_ONLY",
    "P53": "PROBLEM_SAFETY_REFERRAL_ONLY",
    "P54": "PROBLEM_SAFETY_REFERRAL_ONLY",
    "P55": "PROBLEM_SAFETY_REFERRAL_ONLY",
    "P56": "PROBLEM_SAFETY_REFERRAL_ONLY",
    # Clinical / safety-sensitive lesion.
    "P52": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    # Clinical domain / condition family and associated conditions.
    "P57": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P58": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P59": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    "P60": "PROBLEM_CLINICAL_ANCHOR_ONLY",
    # Cross-shelf clinical/context presentation; not an ordinary Need candidate.
    "P61": "PROBLEM_CLINICAL_CONTEXT_ONLY",
    # Context / discovery-only; explicitly not Need-eligible in Map V0.1.
    "P51": "PROBLEM_CONTEXT_NOT_NEED_ELIGIBLE",
}


ROLE_CANDIDATE_BLOCKERS = {
    "context": "RELATIONSHIP_ROLE_CONTEXT_ONLY",
    "clinical_anchor": "RELATIONSHIP_ROLE_CLINICAL_ANCHOR_ONLY",
}


def candidate_blocker(problem_id: str, relationship_role: str) -> str | None:
    """Return a structural blocker for ordinary candidate review, if any."""
    normalized_problem = (problem_id or "").strip().upper()
    normalized_role = (relationship_role or "").strip().lower()
    return (
        PROBLEM_CANDIDATE_BLOCKERS.get(normalized_problem)
        or ROLE_CANDIDATE_BLOCKERS.get(normalized_role)
    )


# Empty until a source Problem Bank item has an explicit PO acceptance and
# the corresponding evidence packet is independently reviewed. This gate
# applies to ProductProblemLink pilot authorization, not candidate recording.
PRODUCT_LINK_READY_PROBLEM_IDS = frozenset()


def source_problem_readiness_blocker(problem_id: str) -> str | None:
    normalized_problem = (problem_id or "").strip().upper()
    if normalized_problem not in PRODUCT_LINK_READY_PROBLEM_IDS:
        return "PROBLEM_SOURCE_NOT_ACCEPTED"
    return None
