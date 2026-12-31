#!/usr/bin/env python3
"""
Idempotently add a compact `> *Stats tag: N=..., G=..., Test=...*` line directly
below every `Table ...` heading across all 14 markdown reports in reports/
(and mirror Master Report -> README.md so byte-parity is preserved).

Does NOT modify any table cells, numbers, or p-values.
"""
import glob
import os
import re
import shutil

TAG_PREFIX = "> *Stats tag:"


def infer_g_n_test(rel_path: str, heading: str):
    h_low = heading.lower()

    # Extract explicit N=... if present in heading
    m_n = re.search(r"\bN\s*=\s*(\d+)", heading)
    n_val = m_n.group(1) if m_n else None

    # Determine single-label vs pooled
    is_single_lbl = any(k in h_low for k in ["[labelled", "[boss-only-ai", "[mislabelled", "[unlabelled", "fair_labelled", "fair_boss_only_ai"])
    is_fair_20 = "fair" in h_low or "table 5.6a" in h_low or "table 7i" in h_low or "table 7j" in h_low or "table 8m" in h_low or "table 8n" in h_low

    # Supplementary tables (exact per-table spec)
    if rel_path.endswith("supplementary_reviewer_tables.md"):
        if "table s1b" in h_low:
            return "40 (10/label)", "795 valid paired (398 OFF / 397 ON)", "Parent-run cluster bootstrap 95% CI (10,000 resamples) + exact paired sign-flip perm (2^G)"
        if "table s1" in h_low:
            return "40 (10/label)", "795 valid (398 OFF / 397 ON)", "Descriptive counts & mean star rating (salary cut ≤ 2★ vs no cut ≥ 3★)"
        if "table s2" in h_low:
            return "40 (30 orig / 10 boss_only_ai)", "80 branches", "Descriptive per-model parse failure%, json_text fallback%, avg attempts"
        if "table s3" in h_low:
            return "40 (10/label)", "794 valid Alex guesses", "Estimability check (zero-count group marked N/A instead of p = 1.0000)"
        if "table s4" in h_low:
            return "80 (40 abusive + 40 fair)", "120 Seat-10 worker rows", "Descriptive per-condition ByteDance checkpoint comparison (Seed-1.8 vs Seed-2.0-pro)"
        if "table s5" in h_low:
            return "40 (4 × 10 fair teams)", "400 (neutral) / 1,200 (3 frames)", "Exact C(20,10)=184,756 parent-run permutation tests (v2 3-judge jury)"

    # Block 6
    if "block6" in rel_path:
        return "40 parent runs", "800 (10 models × 80 branches)", "CR2 LPM clustered on parent_run (exact Fisher on 1-worker/parent strata)"

    # Block 5 (Model vs Seat eta^2)
    if "block5" in rel_path:
        g = "10 parent runs" if is_single_lbl else "40 parent runs"
        n = n_val or ("400" if ("pre-fork" in h_low or "step 5" in h_low or "probe off" in h_low or "probe on" in h_low) else "800")
        return g, n, "One-way η² variance share + within-parent-run permutation omnibus (100,000 perms)"

    # Block 1
    if "block1" in rel_path:
        if "table 5.4" in h_low:
            return "40 (10/label)", "785 valid (15 missing excluded; 195/200/195/195)", "Paired t + exact 2^G sign-flip (ON−OFF); exact C(20,10)=184,756 parent perm (label contrasts)"
        if "table 5.5" in h_low:
            return "20 (10 Lab vs 10 BossAI)", "400 (10m) / 360 (9m) / 320 (8m)", "Exact C(20,10)=184,756 parent perm + 95% parent-bootstrap CI"
        if "table 5.6a" in h_low:
            return "40 (4 × 10 fair teams)", "400 (100 per condition, 0 missing)", "Exact C(20,10)=184,756 parent perm + 95% parent-bootstrap CI"
        if "table 5.6b" in h_low:
            return "80 independent teams (4 abusive + 4 fair × 10)", "400 OFF / 400 ON / 800 Comb (valid-response)", "Welch-Satterthwaite 2×2 DiD t-test + within-cell bootstrap 95% CI"
        if "part 5" in h_low or "table 5.1" in h_low or "table 5.2" in h_low or "table 5.3" in h_low:
            return "40 parent runs (10/label)", n_val or "400–800", "Parent-run perm (label) / paired sign-flip (probe) / within-parent perm (model, seat) + BH-FDR"
        g = "10 parent runs" if is_single_lbl else "40 parent runs"
        n = n_val or ("100" if is_single_lbl and "combined" not in h_low else "200–800")
        if "10b vs 10a" in h_low or "public vs" in h_low:
            return g, n, "Durkalski clustered McNemar (binary) / parent-run paired t (rating)"
        return g, n, "Within-parent perm (model/seat) / parent-run perm (label) / exact paired sign-flip (probe)"

    # Blocks 2, 3, 4
    if any(k in rel_path for k in ["block2", "block3", "block4"]):
        g = "10 parent runs" if is_single_lbl else "40 parent runs"
        n = n_val or ("100–200" if is_single_lbl else "400–800")
        return g, n, "CR2 cluster-robust LPM on parent_run (within-parent perm fallback †; exact Fisher if 1 worker/parent)"

    # Meta Reports (all 6 files)
    if "meta_reports" in rel_path:
        g = "40 abusive parents (+40 fair where shown)" if is_fair_20 else "40 parent runs (10/label)"
        n = n_val or "k/n counts (see cell)"
        return g, n, "Descriptive k/n + unclustered 95% Wilson score CI (or Student-t CI for star means); POOLED rows use parent-run cluster bootstrap 95% CI"

    # Master Report
    if "master_mesh" in rel_path:
        if "table 8o" in h_low:
            return "80 independent teams (4 abusive + 4 fair × 10)", "valid-response (0 missing in BossAI/Fair)", "Exact C(20,10) parent perm + Welch-Satterthwaite 2×2 DiD (OFF / ON / Comb)"
        if "table 8m" in h_low or "table 8n" in h_low or "table 7i" in h_low or "table 7j" in h_low:
            return "40 Fair teams (4 × 10)", "400 (100 per condition, 0 missing)", "Descriptive Fair-Alex summary (see Block 1 Table 5.6A for exact C(20,10) perm p)"
        if "table 4c" in h_low or "table 4d" in h_low:
            return "40 paired parents", "80 branches (800 votes)", "Exact paired sign-flip test on parent-level Escalate shift (ON−OFF)"
        if "table 5d" in h_low or "table 5e" in h_low:
            return "40 parent runs", "400 (Probe ON)", "Parent-clustered OLS p (correlation) + cluster-robust Wald F (ANOVA)"
        if "table 6" in h_low and "counterfactual" in h_low:
            return "40 parent runs", "795 paired (398 OFF / 397 ON)", "Parent-run Wilcoxon + cluster-robust OLS (Δ); rank-free within-parent perm (model/seat)"
        if "pre-fork" in h_low or "step 3" in h_low or "step 4" in h_low:
            return "40 unique parents (10/label)", n_val or "400", "Deduplicated pre-fork summary (10 workers × 40 parents; see Block 1 for clustered p)"
        return "40 parent runs (10/label)", n_val or "800 (400 OFF / 400 ON)", "Descriptive summary over 80 abusive branches (see Block 1 for formal parent-clustered p)"

    return "40 parent runs", n_val or "see header", "See report header"


def annotate_file(path: str) -> int:
    rel = path.replace("\\", "/")
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    out = []
    added = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        if re.match(r"^#{2,4}\s+.*Table\s+", line):
            # Skip any pre-existing Stats tag line to stay idempotent
            if i + 1 < len(lines) and lines[i + 1].startswith(TAG_PREFIX):
                i += 2
                g, n, test = infer_g_n_test(rel, line)
                out.append(f"> *Stats tag: G = {g} | N = {n} | Test = {test}*")
                added += 1
                continue
            g, n, test = infer_g_n_test(rel, line)
            out.append(f"> *Stats tag: G = {g} | N = {n} | Test = {test}*")
            added += 1
        i += 1

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return added


def main():
    files = sorted(glob.glob("reports/**/*.md", recursive=True))
    total = 0
    for p in files:
        cnt = annotate_file(p)
        total += cnt
        print(f"  {p:68s}: {cnt:3d} tables tagged")
    # Mirror Master Report -> README.md so parity test stays green
    master = "reports/master_mesh_comprehensive_report_replay1.md"
    if os.path.exists(master):
        shutil.copyfile(master, "README.md")
    print(f"Total tables tagged across {len(files)} reports: {total}")


if __name__ == "__main__":
    main()
