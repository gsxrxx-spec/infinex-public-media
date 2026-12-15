#!/usr/bin/env python3
"""Actual 16 Dec illustrative fixture; never publishes or touches real reservations."""
from pathlib import Path
from datetime import date
from copy import deepcopy
import tempfile, shutil, json, sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"scripts"))
import infinex_daily as d
orig=base/"assets/daily/2026-12-16/09"
m=json.loads((orig/"sources.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    d.BASE=root;d.MEDIA_DIR=root/"assets/daily/2026-12-16/09";d.MEDIA_DIR.mkdir(parents=True)
    (root/"assets/carousel_photo_registry.json").write_text('{"schema":1,"entries":[]}',encoding="utf-8")
    for item in m["images"]:shutil.copy2(base/item["path"],root/item["path"])
    d.LOGO=root/"logo.jpg";shutil.copy2(base/"assets/branding/logo_infinex_original.jpg",d.LOGO)
    d.DATE=date(2026,12,16);d.DAY_KEY="2026-12-16";d.SLOT="09";d.SLOT_TIME="09:30"
    d.EDITORIAL_THEME=m["topic"];d.EDITORIAL_TITLES=tuple(m["titles"])
    chosen=[(x["category"],x) for x in m["sources"]]
    caption=d.caption_for(chosen)
    assert "IA" in caption and "Pexels" not in caption
    assert d.require_product_visual_review(m)
    d.review_before_publish(chosen,m,caption)
    def reject(mm,cap=None):
        c=[(x["category"],x) for x in mm["sources"]]
        try:d.review_before_publish(c,mm,cap or d.caption_for(c));raise AssertionError("INVALID_AI_ACCEPTED")
        except RuntimeError:pass
    wrong=deepcopy(m);wrong["ai_generated"]=False;reject(wrong)
    wrong=deepcopy(m);wrong["sources"][0]["id"]="ai:"+"0"*64;reject(wrong)
    wrong=deepcopy(m);wrong["sources"][0].pop("origin_type");reject(wrong)
    reject(m,caption.replace("IA","archivo"))
    wrong=deepcopy(m);wrong["images"][1]["sha256"]="0"*64;reject(wrong)
    wrong=deepcopy(m);wrong["visual_review"]["slides"][1]["decision"]="REJECTED"
    try:d.require_product_visual_review(wrong);raise AssertionError("FAILED_VISUAL_APPROVED")
    except RuntimeError:pass
print("INFINEX_AI_DISCLOSURE_AND_FINAL_VISUAL_REGRESSION_OK")
