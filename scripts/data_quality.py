"""Fixed-denominator coverage audit; no unverified accuracy or profile credit."""
import json
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
TARGETS={
 **{f"apple_{r}_{k}":50 for r in ("us","cn") for k in ("apps","games")},
 "android":50,"android_games":50,"harmony_apps":50,"harmony_games":50,
 "harmony_daily":50,"harmony_new":20,"harmony_updated":20,
 **{f"reddit_{s}":20 for s in ("iosapps","androidapps","SideProject","IndieDev")},
 "hackernews":20,"hackernews_ask":20,"hf_models":30,"hf_spaces":30,
 "producthunt":20,"github_trending":20,
 "google_trends":10,"tiktok_ads":10,"meta_ads":10,"indiehackers":10,"steamdb":10}
def audit(snapshot, now):
    results={}
    for key,target in TARGETS.items():
        source=snapshot.get("sources",{}).get(key,{})
        seen=set()
        valid=0
        for row in source.get("records",[]):
            ident=row.get("product_id") or row.get("post_id") or row.get("name") if key.startswith("hf_") else row.get("product_id") or row.get("post_id")
            if not ident or ident in seen or not str(row.get("source_url","")).startswith("https://"):continue
            if key.startswith(("apple_","android","harmony_")):
                if not isinstance(row.get("rank"),int) or row["rank"]<1:continue
                if not row.get("region") or not row.get("chart"):continue
                if key.startswith("apple_") and row["region"]!=key.split("_")[1].upper():continue
            if key.startswith(("reddit_","hackernews")):
                ts=row.get("published_unix")
                if not isinstance(ts,(int,float)) or not 0<=now.timestamp()-ts<=7*86400:continue
            seen.add(ident);valid+=1
        results[key]={"target":target,"valid":valid,"coverage":min(valid/target,1),"source_status":source.get("status","missing")}
    current=snapshot.get("date")==now.date().isoformat()
    coverage=30*sum(x["coverage"] for x in results.values())/len(TARGETS) if current else 0
    return {"date":now.date().isoformat(),"snapshot_at":snapshot.get("observed_at"),"current_day":current,"datasets":results,"scores":{"coverage":round(coverage,2),"freshness":0,"provenance":0,"accuracy":0,"profiles":0},"total":round(coverage,2),"status":"needs_attention","limitations":["Only structural coverage measured; other dimensions require independent evidence.","No publication approval."]}
def main():
    now=datetime.now(timezone.utc)
    files=sorted((ROOT/"snapshots"/now.date().isoformat()).glob("*.json"))
    snapshot=json.loads(files[-1].read_text()) if files else {}
    report=audit(snapshot,now)
    dest=ROOT/"metadata"/"data-quality"/(now.strftime("%Y-%m-%dT%H%M%SZ")+".json")
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
