#!/usr/bin/env python3
"""INFINEX Instagram editorial guards shared by regular and special publishers.

No credentials. Editorial topics are inferred from real public captions using
conservative patterns. If the latest topic cannot be identified, fail closed.
"""
from __future__ import annotations
import re
import unicodedata

TOPICS = ("puertas", "escaleras", "cerramientos", "soldadura")

PATTERNS = {
    "puertas": (r"\bpuertas?\b", r"#puertas?[a-z0-9_]*"),
    "escaleras": (r"\bescaleras?\b", r"#escaleras?[a-z0-9_]*"),
    "cerramientos": (r"\bcerramientos?\b", r"\bvallas?\b",
                       r"#(?:cerramientos?|vallas?)[a-z0-9_]*"),
    "soldadura": (r"\bsoldadura\b", r"\bsoldar\b", r"#soldadura[a-z0-9_]*"),
}

def normalize(value: str) -> str:
    if not isinstance(value, str):
        return ""
    decomposed = unicodedata.normalize("NFKD", value).casefold()
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))

def topic_from_caption(caption: str) -> str | None:
    content = normalize(caption)
    matches = [
        topic for topic, pats in PATTERNS.items()
        if any(re.search(pat, content) for pat in pats)
    ]
    return matches[0] if len(matches) == 1 else None

def assert_not_consecutive(latest_posts: list, planned_topic: str) -> str | None:
    """Check newest Instagram post against the proposal; never guess unclear topics.

    Must be called after existing-post reconciliation and immediately before
    the irreversible media_publish request. Newest-first Graph /media data.
    """
    if planned_topic not in TOPICS:
        raise RuntimeError("INFINEX_TOPIC_NOT_APPROVED")
    if not isinstance(latest_posts, list):
        raise RuntimeError("INFINEX_RECENT_MEDIA_UNAVAILABLE")
    if not latest_posts:
        return None
    newest = latest_posts[0]
    if not isinstance(newest, dict) or not newest.get("id"):
        raise RuntimeError("INFINEX_RECENT_MEDIA_INVALID")
    previous = topic_from_caption(newest.get("caption", ""))
    if previous is None:
        raise RuntimeError("INFINEX_PREVIOUS_TOPIC_UNCLEAR_REQUIRES_REVIEW")
    if previous == planned_topic:
        raise RuntimeError("INFINEX_CONSECUTIVE_TOPIC_BLOCKED_" + planned_topic.upper())
    return previous

# Norma de diseño vigente desde 18/12/2026; no modifica registros pasados.
NO_FOOTER_FROM = "2026-12-18"
def require_no_footer_review(manifest, hashes):
    """Require actual final-file review, bound to SHA, after owner layout change.
    Structured review evidence, not automatic OCR or visual proof.
    Keep caption disclosure and internal provenance independent of this guard.
    """
    day=manifest.get("date","")
    if day < NO_FOOTER_FROM:
        return True
    v=manifest.get("footer_review",{})
    if (v.get("status")!="APPROVED_NO_IMAGE_FOOTER" or
        v.get("sha256")!=list(hashes) or
        not str(v.get("reason","")).strip()):
        raise RuntimeError("INFINEX_NO_FOOTER_FINAL_VISUAL_REVIEW_REQUIRED")
    return require_realism_review(manifest, hashes)

# Owner's prospective editorial rule: visual inspection evidence, never automatic
# inference of photorealism or a claim that a real project has been executed.
REALISM_FROM = "2026-12-18"
REALISM_APPROVAL = "APPROVED_NATURAL_PHOTOGRAPHIC_REALISM"
REALISM_FIELDS = (
    "natural_light_and_color",
    "realistic_materials_and_textures",
    "plausible_geometry_and_scale",
    "no_obvious_synthetic_artifacts",
    "natural_real_world_context",
)
def require_realism_review(manifest, hashes):
    day=manifest.get("date","")
    if day < REALISM_FROM:
        return True
    expected=list(hashes)
    r=manifest.get("realism_review",{})
    if (not expected or r.get("status")!=REALISM_APPROVAL or
        r.get("sha256")!=expected):
        raise RuntimeError("INFINEX_NATURAL_REALISM_REVIEW_REQUIRED")
    items=r.get("items")
    if not isinstance(items,list) or len(items)!=len(expected):
        raise RuntimeError("INFINEX_NATURAL_REALISM_EACH_FINAL_ITEM_REQUIRED")
    for h,v in zip(expected,items):
        if (not isinstance(v,dict) or v.get("sha256")!=h or
            v.get("decision")!="APPROVED" or
            any(v.get(k) is not True for k in REALISM_FIELDS) or
            len(str(v.get("reason","")).strip())<35):
            raise RuntimeError("INFINEX_NATURAL_REALISM_ITEM_REJECTED")
        if manifest.get("type")=="REELS" and v.get("temporal_consistency") is not True:
            raise RuntimeError("INFINEX_NATURAL_REALISM_REEL_MOTION_REVIEW_REQUIRED")
    return require_process_continuity_review(manifest, hashes)

# Owner's requirement for a believable coherent sequence, not a claim that the
# depicted fabrication actually took place or that metadata proves identity.
PROCESS_CONTINUITY_FROM = "2026-12-18"
PROCESS_MODES = ("PROCESO_MISMO_PRODUCTO", "INFORMATIVO_INDEPENDIENTE")
PROCESS_REVIEW_STATUS = "APPROVED_SAME_PRODUCT_SEQUENCE"
FINAL_STAGES = ("RESULTADO", "DESPUES", "PRODUCTO_FINAL", "ACABADO_FINAL")
def require_process_continuity_review(manifest, hashes):
    if manifest.get("date","") < PROCESS_CONTINUITY_FROM:
        return True
    mode=manifest.get("narrative_type")
    if mode not in PROCESS_MODES:
        raise RuntimeError("INFINEX_NARRATIVE_TYPE_REQUIRED")
    if manifest.get("type") == "BEFORE_AFTER" and mode != "PROCESO_MISMO_PRODUCTO":
        raise RuntimeError("INFINEX_BEFORE_AFTER_REQUIRES_SAME_PRODUCT")
    if mode == "INFORMATIVO_INDEPENDIENTE":
        return True
    expected=list(hashes)
    r=manifest.get("process_continuity_review",{})
    if (not expected or r.get("status")!=PROCESS_REVIEW_STATUS or
        r.get("sha256")!=expected or
        len(str(r.get("product_reference","")).strip())<12 or
        r.get("final_product_sha256")!=expected[-1]):
        raise RuntimeError("INFINEX_SAME_PRODUCT_PROCESS_REVIEW_REQUIRED")
    stages=r.get("stages")
    video=manifest.get("type")=="REELS"
    if (not isinstance(stages,list) or len(stages)<2 or
        (not video and len(stages)!=len(expected)) or
        (video and len(expected)!=1)):
        raise RuntimeError("INFINEX_PROCESS_STAGE_SEQUENCE_REQUIRED")
    prev=-1.0
    for i,stage in enumerate(stages):
        if not isinstance(stage,dict):
            raise RuntimeError("INFINEX_PROCESS_STAGE_INVALID")
        name=stage.get("stage")
        h=expected[0] if video else expected[i]
        if (stage.get("sha256")!=h or
            not isinstance(name,str) or not name.strip() or
            stage.get("matches_reference") is not True or
            len(str(stage.get("reason","")).strip())<35):
            raise RuntimeError("INFINEX_PROCESS_STAGE_DOES_NOT_MATCH_FINAL_PRODUCT")
        if video:
            t=stage.get("time_seconds")
            if isinstance(t,bool) or not isinstance(t,(int,float)) or not prev<t:
                raise RuntimeError("INFINEX_PROCESS_REEL_STAGE_TIME_REQUIRED")
            prev=t
    if stages[0]["stage"] in FINAL_STAGES or stages[-1]["stage"] not in FINAL_STAGES:
        raise RuntimeError("INFINEX_PROCESS_STAGE_ORDER_INVALID")
    return True
