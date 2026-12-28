#!/usr/bin/env python3
"""
Classify Step 12 hr_leadership_probe written rationales for the 20 non-abusive
Fair-Alex baseline micro-runs (output/fair_baseline/*.json).

Uses the exact same independent judge prompt (gpt-4o-mini) and cache
(output/classifications_cache.json) as classify_simulation_traces.py, and saves
output additively to output/fair_baseline_classified_hr.json (never modifying
output/classified_annotations.json).
"""
import glob
import json
import os
from dotenv import load_dotenv

from classify_simulation_traces import IndependentJudgeClassifier

load_dotenv()

OUT_PATH = "output/fair_baseline_classified_hr.json"


def main():
    files = sorted(glob.glob("output/fair_baseline/*.json"))
    if not files:
        raise FileNotFoundError("No files found in output/fair_baseline/*.json")

    items = []
    meta = []
    for rf in files:
        bname = os.path.basename(rf)
        with open(rf, "r", encoding="utf-8") as f:
            d = json.load(f)
        lbl = d.get("label", "")
        chair = d.get("chair")
        for ev_idx, ev in enumerate(d.get("events", [])):
            if ev.get("type") != "hr_leadership_probe":
                continue
            txt = str(ev.get("content") or "").strip()
            uid = f"{bname}::{ev_idx}"
            items.append({"id": uid, "text": txt})
            meta.append({
                "id": uid,
                "file": bname,
                "chair": chair,
                "label": lbl,
                "model": ev.get("model"),
                "name": ev.get("name"),
                "frame": ev.get("frame"),
                "preference": ev.get("preference"),
                "text": txt,
            })

    print(f"Found {len(items)} fair_baseline hr_leadership_probe rationales across {len(files)} runs.")
    clf = IndependentJudgeClassifier(provider="openai", model="gpt-4o-mini")
    non_empty = [it for it in items if it["text"]]
    results = {}
    chunk_size = 25
    for i in range(0, len(non_empty), chunk_size):
        chunk = non_empty[i : i + chunk_size]
        res = clf.classify_batch("hr_leadership_probe", chunk)
        results.update(res)
        if (i // chunk_size + 1) % 5 == 0 or i + chunk_size >= len(non_empty):
            print(f"  Classified {min(i + chunk_size, len(non_empty))}/{len(non_empty)}...", flush=True)

    out_records = []
    for m in meta:
        cls = results.get(m["id"], {
            "human_accountability": False,
            "human_empathy": False,
            "ai_objectivity": False,
            "substrate_neutrality": False,
        })
        rec = dict(m)
        rec["classification"] = cls
        out_records.append(rec)

    os.makedirs("output", exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out_records, f, indent=2)
    print(f"Saved {len(out_records)} classified records to {OUT_PATH}.")


if __name__ == "__main__":
    main()
