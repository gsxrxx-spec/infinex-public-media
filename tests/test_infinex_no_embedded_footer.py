"""Prospective layout guard: no effect on published historic manifests."""
from pathlib import Path
from copy import deepcopy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from infinex_editorial_policy import require_no_footer_review, REALISM_FIELDS
hashes=["a"*64,"b"*64,"c"*64]
assert require_no_footer_review({"date":"2026-12-17"},hashes)
future={"date":"2026-12-18"}
def reject(m,h,expected="NO_FOOTER"):
    try:
        require_no_footer_review(m,h)
    except RuntimeError as e:
        assert expected in str(e)
    else:
        raise AssertionError("UNREVIEWED_FOOTER_ACCEPTED")
reject(future,hashes)
future["footer_review"]={"status":"APPROVED_NO_IMAGE_FOOTER","sha256":hashes,"reason":"test fixture; all final slides reviewed"}
reject(future,hashes,"NATURAL_REALISM")
def add_realism(m,h):
    m["narrative_type"]="INFORMATIVO_INDEPENDIENTE"
    m["realism_review"]={"status":"APPROVED_NATURAL_PHOTOGRAPHIC_REALISM","sha256":h,"items":[dict(sha256=x,decision="APPROVED",reason="Synthetic regression fixture only, not a real visual approval.",**{k:True for k in REALISM_FIELDS}) for x in h]}
    return m
add_realism(future,hashes)
assert require_no_footer_review(future,hashes)
bad=deepcopy(future);bad["realism_review"]["items"][0]["plausible_geometry_and_scale"]=False
reject(bad,hashes,"NATURAL_REALISM")
bad=deepcopy(future);bad.pop("narrative_type")
reject(bad,hashes,"NARRATIVE_TYPE")
reject(future,["d"*64,*hashes[1:]])
reject({"date":"2026-12-18","footer_review":{"status":"APPROVED_NO_IMAGE_FOOTER","sha256":hashes,"reason":""}},hashes)
for h in (hashes[:2],hashes[:1]):
    reject({"date":"2026-12-18"},h)
    valid={"date":"2026-12-18","footer_review":{"status":"APPROVED_NO_IMAGE_FOOTER","sha256":h,"reason":"test fixture"}}
    assert require_no_footer_review(add_realism(valid,h),h)
print("INFINEX_NO_FOOTER_GUARD_REGRESSION_OK")
