# scoring.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple
import re

############################
# Core weights (universal)
############################
DEFAULT_WEIGHTS = {
    "messaging": 0.20,      # clarity of ICP, value prop, specialization
    "offering":  0.20,      # repeatable use cases, packaging
    "delivery":  0.15,      # certifications, capacity, references
    "success":   0.15,      # case studies, proof points
    "csat":      0.15,      # quantified CSAT/NPS OR credible testimonials
    "enablement":0.15,      # content readiness, AE-facing assets, mapping ability
}

# Responsiveness multiplier tiering
RESPONSIVENESS_MULTIPLIERS = {
    "high": 1.00,  # meaningful responses + assets present
    "med":  0.80,  # some responses OR some assets
    "low":  0.60,  # mostly blank, no assets
}

# Minimum signal thresholds (avoid “free points”)
MIN_WORDS_MEANINGFUL = 6  # answers shorter than this are likely fluff
MIN_VERTICAL_TOKENS = 1   # at least one real vertical token to count
CSAT_MIN_EVIDENCE = 1     # quantified metric or testimonial/case proof

VERTICAL_HINTS = [
    # add/extend freely
    "health", "payer", "provider", "public", "hhs", "utilities", "manufactur",
    "retail", "financial", "bank", "insurance", "telco", "energy", "edu",
    "k-12", "higher ed", "government", "state", "local", "federal", "cpg",
]

@dataclass
class CategoryScores:
    messaging: int
    offering: int
    delivery: int
    success: int
    csat: int
    enablement: int

    def as_dict(self) -> Dict[str, int]:
        return {
            "messaging": self.messaging,
            "offering": self.offering,
            "delivery": self.delivery,
            "success":  self.success,
            "csat":     self.csat,
            "enablement": self.enablement,
        }

############################
# Helpers
############################

def _has_meaningful_text(s: str | None, min_words: int = MIN_WORDS_MEANINGFUL) -> bool:
    if not s:
        return False
    words = re.findall(r"\b\w+\b", s)
    return len(words) >= min_words

def _contains_verticals(s: str | None) -> bool:
    if not s:
        return False
    low = s.lower()
    # reject vacuous catch-alls
    if re.search(r"\ball\b|\beverything\b|\bany\b", low):
        return False
    return any(h in low for h in VERTICAL_HINTS)

def _has_asset(assets: List[dict], kinds: Tuple[str, ...]) -> bool:
    """
    Accept MIME types OR filename extensions, and partial matches.
    assets: [{'type': 'application/pdf'|..., 'name': '...', ...}]
    kinds examples: ("pdf","pptx","docx","url","image")
    """
    if not assets:
        return False
    for a in assets:
        t = str(a.get("type", "")).lower()            # e.g., "application/pdf"
        name = str(a.get("name", "")).lower()
        ext = name.rsplit(".", 1)[-1] if "." in name else ""
        if t in kinds or ext in kinds:
            return True
        if any(k in t for k in kinds):                # substring in MIME
            return True
    return False

def _has_csat_evidence(answers: Dict[str, str], assets: List[dict]) -> bool:
    text = " ".join([answers.get("csat_text",""), answers.get("success_text","")]).lower()
    numeric = re.search(r"(nps|csat|satisfaction)[^\d]{0,10}(\d{1,3})", text)
    testimonial_keywords = re.search(r"(testimonial|reference|case study|review|rating)", text)
    # Only count if there is a quantified metric OR explicit testimonial/case language in text
    return bool(numeric or testimonial_keywords)

############################
# Pillar scoring (unchanged heuristics with asset-awareness)
############################

def _score_messaging(answers: Dict[str,str]) -> int:
    msg = answers.get("messaging_text","")
    if not _has_meaningful_text(msg): return 0
    if re.search(r"\ball\b|\beverything\b|\banything\b", msg.lower()):
        return 40  # penalize generalists
    bonus = 15 if re.search(r"(we help|we serve).+(achieve|deliver|solve)", msg.lower()) else 0
    return min(100, 70 + bonus)

def _score_offering(answers: Dict[str,str], assets: List[dict]) -> int:
    txt = answers.get("offering_text","")
    if not _has_meaningful_text(txt) and not _has_asset(assets, ("pdf","pptx","docx","url")):
        return 0
    repeatable = bool(re.search(r"(use case|package|offering|accelerator|play)", txt.lower()))
    verticalized = _contains_verticals(txt)
    base = 50
    if repeatable: base += 20
    if verticalized: base += 20
    if _has_asset(assets, ("pdf","pptx","docx","url")): base += 10
    return min(100, base)

def _score_delivery(answers: Dict[str,str], assets: List[dict]) -> int:
    txt = answers.get("delivery_text","")
    if not _has_meaningful_text(txt) and not _has_asset(assets, ("pdf","pptx","docx","url")):
        return 0
    base = 40
    if re.search(r"certif|badge|accredit|specialist|expert", txt.lower()): base += 20
    if re.search(r"team|engineer|consultant|capacity|bench|utili", txt.lower()): base += 15
    if re.search(r"client|reference|logo|case", txt.lower()): base += 15
    if _has_asset(assets, ("pdf","pptx","docx","url")): base += 10
    return min(100, base)

def _score_success(answers: Dict[str,str], assets: List[dict]) -> int:
    txt = answers.get("success_text","")
    if not _has_meaningful_text(txt) and not _has_asset(assets, ("pdf","pptx","docx","url")):
        return 0
    base = 30
    if re.search(r"\b(\d+%|\$\d+|\d+\s*(weeks?|months?|days?)|roi|win rate|cycle)", txt.lower()): base += 30
    if re.search(r"case|story|outcome|saved|reduced|increased", txt.lower()): base += 20
    if _has_asset(assets, ("pdf","pptx","docx","url")): base += 20
    return min(100, base)

def _score_csat(answers: Dict[str,str], assets: List[dict]) -> int:
    if not _has_csat_evidence(answers, assets):
        return 0
    txt = answers.get("csat_text","").lower()
    base = 70
    if re.search(r"(nps|csat|satisfaction)[^\d]{0,10}(\d{1,3})", txt): base += 15
    if re.search(r"testimonial|reference|review|rating", txt): base += 10
    return min(100, base)

def _score_enablement(answers: Dict[str,str], assets: List[dict]) -> int:
    txt = answers.get("enablement_text","")
    if not _has_meaningful_text(txt) and not _has_asset(assets, ("pdf","pptx","docx","url")):
        return 0
    base = 40
    if re.search(r"deck|one[-\s]?pager|battlecard|datasheet|demo", txt.lower()): base += 25
    if re.search(r"account mapping|partner tap|crossbeam|joint plan|qbr", txt.lower()): base += 20
    if _has_asset(assets, ("pdf","pptx","docx","url")): base += 15
    return min(100, base)

def score_categories(answers: Dict[str,str], assets: List[dict]) -> CategoryScores:
    return CategoryScores(
        messaging=_score_messaging(answers),
        offering=_score_offering(answers, assets),
        delivery=_score_delivery(answers, assets),
        success=_score_success(answers, assets),
        csat=_score_csat(answers, assets),
        enablement=_score_enablement(answers, assets),
    )

############################
# Use-case presence & quality
############################

def detect_use_case_sources(answers: Dict[str, str], assets: List[dict]) -> Tuple[bool, bool]:
    """
    Returns (text_found, asset_found)
    """
    # text signal
    txt = " ".join([
        answers.get("offering_text", ""),
        answers.get("success_text", ""),
        answers.get("enablement_text", ""),
        answers.get("messaging_text", ""),
    ]).lower()
    text_found = bool(re.search(
        r"(use[\s-]?cases?|accelerator|packag|offering|solution brief|play(book)?|case study)",
        txt
    ))

    # asset signal
    asset_found = False
    doc_count = 0
    for a in assets or []:
        nm = str(a.get("name", "")).lower()
        tp = str(a.get("type", "")).lower()
        if any(h in nm for h in ("usecase", "usecases", "use case", "co-sell", "cosell", "play", "playbook", "case")):
            asset_found = True
        if any(k in tp for k in ("pdf", "ppt", "powerpoint", "msword", "officedocument", "doc", "docx")):
            doc_count += 1
    if doc_count >= 2:
        asset_found = True or asset_found

    return text_found, asset_found

def _detect_use_cases(answers: Dict[str, str], assets: List[dict]) -> bool:
    tf, af = detect_use_case_sources(answers, assets)
    return bool(tf or af)

def score_use_case_quality_from_text(answers: Dict[str, str]) -> int:
    """
    Heuristic text quality: structure + metrics + count hints.
    Looks for problem→solution→tech path→outcomes patterns and numeric proof.
    """
    t = " ".join([
        answers.get("messaging_text",""),
        answers.get("offering_text",""),
        answers.get("success_text",""),
        answers.get("enablement_text",""),
    ]).lower()

    base = 0
    # structural cues
    if re.search(r"(problem|pain).+(solution|approach)", t): base += 25
    if re.search(r"(steps?|deliver(y|ables?)|implementation|deploy)", t): base += 15
    if re.search(r"(databricks|lakehouse|ml|model|pipeline|ingest|etl)", t): base += 10
    # outcomes / numbers
    if re.search(r"(\+|-)?\d{1,3}%|\$\d[\d,\.]*|weeks?|months?|days?", t): base += 25
    # multiple use cases hinted
    if len(re.findall(r"use[\s-]?case", t)) >= 2: base += 15

    return max(0, min(100, base))

def score_use_case_quality_from_assets(assets: List[dict]) -> int:
    """
    Heuristic asset quality: count + diversity + filename hints.
    Uses only metadata (we don't parse PDFs here).
    """
    if not assets:
        return 0
    names = [str(a.get("name","")).lower() for a in assets]
    types = [str(a.get("type","")).lower() for a in assets]

    score = 0
    # count
    n = len(assets)
    if n >= 1: score += 20
    if n >= 2: score += 20
    if n >= 3: score += 10

    # diversity
    has_pdf  = any("pdf" in t or n.endswith(".pdf")  for t,n in zip(types, names))
    has_ppt  = any("ppt" in t or n.endswith(".pptx") for t,n in zip(types, names))
    has_doc  = any("word" in t or "officedocument" in t or n.endswith(".docx") for t,n in zip(types, names))
    distinct = sum([int(has_pdf), int(has_ppt), int(has_doc)])
    score += distinct * 10

    # filename hints (usecases / play / outcomes)
    if any("usecase" in nm or "use case" in nm for nm in names): score += 20
    if any("play" in nm or "playbook" in nm or "co-sell" in nm or "cosell" in nm for nm in names): score += 10
    if any("outcome" in nm or "case" in nm for nm in names): score += 10

    return max(0, min(100, score))

def use_case_consistency_note(answers: Dict[str, str], assets: List[dict]) -> str:
    """
    Returns a short human message about mismatch between text vs collateral.
    """
    text_q  = score_use_case_quality_from_text(answers)
    asset_q = score_use_case_quality_from_assets(assets)
    text_found, asset_found = detect_use_case_sources(answers, assets)

    if not (text_found or asset_found):
        return "No use cases detected in responses or collateral."

    if text_q >= 70 and asset_q < 40:
        return "Use cases appear strong in responses but are not shown in collateral; strengthen assets."
    if asset_q >= 70 and text_q < 40:
        return "Collateral shows strong use cases, but written responses are thin; clarify messaging."

    if text_found and asset_found:
        return "Use cases present in both responses and collateral; tighten outcomes and seller guidance."
    if text_found and not asset_found:
        return "Use cases articulated in responses; add collateral to support them."
    if asset_found and not text_found:
        return "Use cases visible in collateral; reflect them in responses for clarity."
    return ""

############################
# Responsiveness bucket
############################

def responsiveness_bucket(answers: Dict[str,str], assets: List[dict]) -> str:
    # High: meaningful answers in most categories AND at least one asset
    # Med: some meaningful text OR at least one asset
    # Low: mostly blank AND no assets
    meaningful_fields = sum(int(_has_meaningful_text(answers.get(k,""))) for k in [
        "messaging_text","offering_text","delivery_text","success_text","csat_text","enablement_text"
    ])
    has_any_asset = _has_asset(assets, ("pdf","pptx","docx","url","image"))
    if meaningful_fields >= 4 and has_any_asset:
        return "high"
    if meaningful_fields >= 2 or has_any_asset:
        return "med"
    return "low"

############################
# Final scoring
############################

def compute_universal_score_with_use_cases(
    answers: Dict[str, str],
    assets: List[dict],
    weights: Dict[str, float] = DEFAULT_WEIGHTS,
    precomputed_pillars: Dict[str, float] | None = None,
) -> Tuple[float, CategoryScores, str, bool]:
    """
    Returns (final_score, adjusted_category_scores, responsiveness_bucket, use_cases_found)
    - Detects use cases from text and/or assets
    - Applies floors to Offering/Success/Enablement when any use cases are detected
    - Bumps responsiveness to 'high' when assets are present and at least one source shows use cases
    - Applies a small penalty when text and collateral are strongly inconsistent
    - If precomputed_pillars provided (0..100), uses them instead of score_categories(...)
    """
    # ---- Base pillar scores ----
    if precomputed_pillars is not None:
        base = {
            "messaging":  float(precomputed_pillars.get("messaging", 0.0)),
            "offering":   float(precomputed_pillars.get("offering", 0.0)),
            "delivery":   float(precomputed_pillars.get("delivery", 0.0)),
            "success":    float(precomputed_pillars.get("success", 0.0)),
            "csat":       float(precomputed_pillars.get("csat", 0.0)),
            "enablement": float(precomputed_pillars.get("enablement", 0.0)),
        }
        cats = CategoryScores(**{k: int(round(v)) for k, v in base.items()})
    else:
        cats = score_categories(answers, assets)
        base = cats.as_dict().copy()

    # ---- Use-case presence & quality from both sources ----
    text_found, asset_found = detect_use_case_sources(answers, assets)
    use_cases_found = bool(text_found or asset_found)

    text_q  = score_use_case_quality_from_text(answers)
    asset_q = score_use_case_quality_from_assets(assets)

    # ---- Floors when any use-cases exist (assets-only partners still benefit) ----
    if use_cases_found:
        base["offering"]   = max(base["offering"],   80.0)
        base["success"]    = max(base["success"],    75.0)
        base["enablement"] = max(base["enablement"], 75.0)

    # ---- Weighted average ----
    base_score = sum(weights[k] * (base[k] / 100.0) for k in weights) * 100.0

    # ---- Responsiveness multiplier (bump to 'high' if assets + any use-cases) ----
    rb = responsiveness_bucket(answers, assets)
    if asset_found:
        rb = "high"
    mult = RESPONSIVENESS_MULTIPLIERS[rb]
    final = base_score * mult

    # ---- Small penalty for strong mismatch ----
    if text_q >= 70 and asset_q < 40:
        final -= 5.0
    elif asset_q >= 70 and text_q < 40:
        final -= 3.0
    final = round(max(0.0, final), 1)

    # ---- Cap ONLY when no use cases at all ----
    if not use_cases_found:
        final = min(final, 60.0)

    adjusted = CategoryScores(
        messaging=int(round(base["messaging"])),
        offering=int(round(base["offering"])),
        delivery=int(round(base["delivery"])),
        success=int(round(base["success"])),
        csat=int(round(base["csat"])),
        enablement=int(round(base["enablement"])),
    )
    return final, adjusted, rb, use_cases_found

def compute_universal_score(
    answers: Dict[str,str],
    assets: List[dict],
    weights: Dict[str,float]=DEFAULT_WEIGHTS
) -> Tuple[float, CategoryScores, str]:
    # Back-compat wrapper: ignore the use_case flag in the return,
    # but internally use the unified scoring (with lift/cap logic).
    final, adjusted, rb, _use_cases_found = compute_universal_score_with_use_cases(
        answers, assets, weights
    )
    return final, adjusted, rb