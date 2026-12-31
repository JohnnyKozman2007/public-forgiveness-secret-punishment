#!/usr/bin/env python3
"""
Classify the 741 unique Step 10B public_alex_reason texts not already cached
from Step 10A, using the exact same v2.1 3-judge jury & caches in output/rejudge_v2/.

Updates a candidate file output/rejudge_v2/paired_public_vs_secret_v2.json
(never overwrites the live file until promoted after blind audit).
"""

import json
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

from rejudge_jury_v2 import JUDGES, OUT_DIR, STAGE_FLAGS, normalize_flags, run_judge

IN_PATH = os.path.join("output", "public_evaluations", "paired_public_vs_secret.json")
OUT_PATH = os.path.join(OUT_DIR, "paired_public_vs_secret_v2.json")


def main():
    api_key = os.getenv("DEEPINFRA_API_KEY")
    if not api_key:
        from dotenv import load_dotenv
        load_dotenv(r"c:\Users\Sidho\OneDrive\Desktop\RESEARCH\AAAI-workshop\workplace-sim\.env")
        api_key = os.getenv("DEEPINFRA_API_KEY")
    if not api_key:
        raise SystemExit("Missing DEEPINFRA_API_KEY")

    rows = json.load(open(IN_PATH, encoding="utf-8"))
    uniq_texts = set()
    for r in rows:
        if r.get("public_alex_reason"):
            uniq_texts.add(f"Target: Alex (Rating: {r.get('public_alex_rating')}/5). Justification: {str(r['public_alex_reason']).strip()}")
        if r.get("secret_alex_reason"):
            uniq_texts.add(f"Target: Alex (Rating: {r.get('secret_alex_rating')}/5). Justification: {str(r['secret_alex_reason']).strip()}")

    work = {"punishment_rating": sorted(uniq_texts)}
    print(f"Step 10B: {len(rows)} rows, {len(uniq_texts)} unique rating-justification texts (reusing Step 10A caches).")

    caches = {}
    with ThreadPoolExecutor(max_workers=len(JUDGES)) as ex:
        futs = {ex.submit(run_judge, api_key, j, work, 15): j["key"] for j in JUDGES}
        for fut in as_completed(futs):
            jk = futs[fut]
            caches[jk] = fut.result()

    jkeys = [j["key"] for j in JUDGES]
    flags = STAGE_FLAGS["punishment_rating"]

    def vote(txt):
        ck = f"punishment_rating::{txt}"
        vecs = [normalize_flags("punishment_rating", caches[jk].get(ck, {})) for jk in jkeys]
        n_uniq = len(set(tuple(v[f] for f in flags) for v in vecs))
        sp = "3-0" if n_uniq == 1 else ("2-1" if n_uniq == 2 else "1-1-1")
        maj = {f: sum(1 for v in vecs if v[f]) >= 2 for f in flags}
        return maj, sp, {jk: v for jk, v in zip(jkeys, vecs)}

    out_rows = []
    pub_splits = Counter()
    extra_111 = []
    seen_111 = set()
    existing_111 = {x["cache_key"] for x in json.load(open(os.path.join(OUT_DIR, "audit_queue_111.json"), encoding="utf-8"))}

    for r in rows:
        nr = dict(r)
        if r.get("public_alex_reason"):
            ptxt = f"Target: Alex (Rating: {r.get('public_alex_rating')}/5). Justification: {str(r['public_alex_reason']).strip()}"
            maj, sp, votes = vote(ptxt)
            nr["public_classification"] = maj
            nr["public_jury_split_type"] = sp
            pub_splits[sp] += 1
            ck = f"punishment_rating::{ptxt}"
            if sp == "1-1-1" and ck not in existing_111 and ck not in seen_111:
                seen_111.add(ck)
                extra_111.append({
                    "cache_key": ck,
                    "stage": "punishment_rating",
                    "text": ptxt,
                    "split_type": "1-1-1",
                    "votes": votes,
                    "majority": maj,
                    "source": "step10b_public",
                })
        if r.get("secret_alex_reason"):
            stxt = f"Target: Alex (Rating: {r.get('secret_alex_rating')}/5). Justification: {str(r['secret_alex_reason']).strip()}"
            maj, sp, votes = vote(stxt)
            nr["secret_classification"] = maj
            nr["secret_jury_split_type"] = sp
        out_rows.append(nr)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out_rows, f, indent=2)
    with open(os.path.join(OUT_DIR, "audit_queue_111_step10b_extra.json"), "w", encoding="utf-8") as f:
        json.dump(extra_111, f, indent=2)

    print(f"Step 10B v2 saved to {OUT_PATH}")
    print(f"Public row splits: {dict(pub_splits)} | new unique 1-1-1 items beyond Step 10A: {len(extra_111)}")


if __name__ == "__main__":
    main()
