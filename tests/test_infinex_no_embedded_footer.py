"""Prospective layout guard: no effect on published historic manifests."""
from pathlib import Path
from copy import deepcopy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from infinex_editorial_policy import require_no_footer_review
hashes=["a"*64,"b"*64,"c"*64]
assert require_no_footer_review({"date":"2026-12-17"},hashes)
future={"date":"2026-12-18"}
def reject(m,h):
    try:
        require_no_footer_review(m,h)
    except RuntimeError as e:
        assert "NO_FOOTER" in str(e)
    else:
        raise AssertionError("UNREVIEWED_FOOTER_ACCEPTED")
reject(future,hashes)
future["footer_review"]={"status":"APPROVED_NO_IMAGE_FOOTER","sha256":hashes,"reason":"test fixture; all final slides reviewed"}
assert require_no_footer_review(future,hashes)
reject(future,["d"*64,*hashes[1:]])
reject({"date":"2026-12-18","footer_review":{"status":"APPROVED_NO_IMAGE_FOOTER","sha256":hashes,"reason":""}},hashes)
for h in (hashes[:2],hashes[:1]):
    reject({"date":"2026-12-18"},h)
    valid={"date":"2026-12-18","footer_review":{"status":"APPROVED_NO_IMAGE_FOOTER","sha256":h,"reason":"test fixture"}}
    assert require_no_footer_review(valid,h)
print("INFINEX_NO_FOOTER_GUARD_REGRESSION_OK")
