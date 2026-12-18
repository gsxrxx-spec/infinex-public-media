#!/usr/bin/env python3
"""Read-only rolling coverage. A warning must never block today's approved post."""
from datetime import datetime,timedelta
from pathlib import Path
import sys,json
strict="--strict" in sys.argv
include_today="--include-today" in sys.argv
# Legacy worker imports inspect CLI mode. No publishing calls are made here.
sys.argv=[sys.argv[0],"dry_run"]
import infinex_daily as daily
import infinex_before_after as before
import infinex_reel_morning as reel
from infinex_weekly_plan import scheduled_posts,TZ
from infinex_reel_uniqueness import validate_unique
BASE=Path(__file__).resolve().parents[1]
def audit(start,days=7):
    results=[]
    previous=None
    for i in range(days):
        day=start+timedelta(days=i)
        key=day.isoformat()
        try:
            ((slot,kind),)=scheduled_posts(day)
            records=list((BASE/"records").glob(key+"_"+slot+"*.json"))
            if records:
                # A recorded post is not available future stock. If today was
                # already published, put that status in the report, not READY.
                states=[json.loads(p.read_text(encoding="utf-8")) for p in records]
                if any(s.get("status")=="PUBLISHED_VERIFIED" for s in states):
                    results.append((key,kind,"RECORDED_PUBLISHED_NOT_LIVE_CHECKED"))
                    previous=None
                    continue
                raise RuntimeError("RECORD_REQUIRES_RECONCILIATION")
            if kind=="informative":
                daily.DATE=day;daily.DAY_KEY=key;daily.SLOT=slot
                daily.MEDIA_DIR=BASE/"assets/daily"/key/slot
                daily.SLOT_TIME="09:30"
                daily.EDITORIAL_THEME=None;daily.EDITORIAL_TITLES=None
                _,m,_=daily.load_reviewed_daily(previous)
            elif kind=="before_after":
                before.DAY=day;before.DATE=key;before.SLOT=slot
                m=before.manifest();before.sources_available(m)
            elif kind=="reel":
                reel.DAY=day;reel.STAMP=key;reel.SLOT=slot
                m,_=reel.load_asset()
                validate_unique(BASE,m,key,slot)
            else:raise RuntimeError("UNKNOWN_FORMAT")
            if m.get("topic")==previous:raise RuntimeError("CONSECUTIVE_TOPICS")
            previous=m.get("topic")
            results.append((key,kind,"READY_LOCAL_QA_AND_HASH"))
        except (RuntimeError,ValueError,OSError,KeyError,TypeError) as exc:
            previous=None
            results.append((key,locals().get("kind","unknown"),"MISSING_OR_INVALID:"+str(exc)[:150]))
    return results
if __name__=="__main__":
    start=datetime.now(TZ).date()+(timedelta(days=0) if include_today else timedelta(days=1))
    results=audit(start)
    print("INFINEX_RESERVE_HORIZON",start.isoformat(),(start+timedelta(days=6)).isoformat())
    for result in results:print("INFINEX_INVENTORY",*result)
    ready=sum(r[2]=="READY_LOCAL_QA_AND_HASH" for r in results)
    print("INFINEX_EDITORIAL_COVERAGE",str(ready)+"/"+str(len(results)))
    if ready<len(results):
        print("::warning::INFINEX reserve incomplete; replenish approved future content without blocking today's valid publication")
        if strict:raise SystemExit(2)
