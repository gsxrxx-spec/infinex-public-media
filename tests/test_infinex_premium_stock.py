#!/usr/bin/env python3
"""Regression: the stock selector excludes used sources and prioritizes premium, even when exhausted.
Current daily readiness is decided by the actual manifest and visual review, not November's stock count.
"""
from datetime import date
from pathlib import Path
from unittest.mock import patch
import sys,json
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
import infinex_daily as daily
from infinex_carousel_quality import used_photos
stock=json.loads((BASE/"assets/photo_library.json").read_text(encoding="utf-8"))
used,_,_,_=used_photos(BASE)
for day,topic,group in [(date(2026,11,23),"escaleras","structures"),(date(2026,11,27),"soldadura","welding")]:
    daily.DATE=day;daily.SLOT="09";daily.EDITORIAL_THEME=None
    assert daily.topic_for_slot()==topic
    candidates=daily.photo_candidates(topic)
    ids=[str(p["id"]) for _,p in candidates]
    assert len(set(ids))==len(ids) and not set(ids)&used
    standard=False
    for cat,p in candidates:
        assert cat==group
        assert p["page"].startswith("https://www.pexels.com/photo/")
        assert p["page"].rstrip("/").endswith("-"+str(p["id"]))
        if not p.get("curated_premium"):standard=True
        else:assert not standard
    # Deliberately deplete the real bank in a mock; published media cannot be reused.
    with patch.object(daily,"used_photos",return_value=({str(p["id"]) for p in stock[group]},set(),set(),set())):
        assert daily.photo_candidates(topic)==[]
        try:daily.photo_selection();raise AssertionError("EXHAUSTED_BANK_ACCEPTED")
        except RuntimeError as exc:assert "EDITORIAL_NEEDS_MORE_NEW_PHOTOS" in str(exc)
    print("INFINEX_STOCK_NO_REUSE_AND_PREMIUM_ORDER_OK",topic,len(candidates))
