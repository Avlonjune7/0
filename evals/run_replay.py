"""Grade externally observed outcomes. Never run code from either checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

CASES = Path(__file__).with_name("replay_cases.jsonl")


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields or not key.strip():
            raise ValueError("duplicate or blank JSON field")
        fields[key] = value
    return fields


def suite():
    data = CASES.read_bytes().replace(b"\r\n", b"\n")
    cases = {}
    for line in data.decode().splitlines():
        c = json.loads(line, object_pairs_hook=unique_fields)
        if (not all(isinstance(c.get(k), str) and c[k].strip() for k in ("id", "scope", "task"))
                or c["id"] in cases or not isinstance(c.get("expect"), dict) or not c["expect"]
                or not all(type(v) in (bool, int) for v in c["expect"].values())):
            raise ValueError("invalid or duplicate replay case")
        if "AGENTS" in c["scope"].split("/"):
            raise ValueError("use global for shared guidance or repo for repository maintenance")
        observe = c.get("observe", [])
        if (not isinstance(observe, list) or not all(isinstance(f, str) and f.strip() for f in observe)
                or len(set(observe)) != len(observe) or set(observe) & c["expect"].keys()):
            raise ValueError(f"{c['id']}: invalid diagnostic fields")
        cases[c["id"]] = c
    if not cases:
        raise ValueError("empty suite")
    return cases, hashlib.sha256(data).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def matches_scope(case_scope: str, query: str) -> bool:
    if "/" in query:
        return case_scope == query
    return query in case_scope.split("/")


def select_cases(cases, scopes=None, case_ids=None):
    if not scopes and not case_ids:
        return cases
    wanted = set()
    if case_ids:
        unknown = [cid for cid in case_ids if cid not in cases]
        if unknown:
            raise ValueError("unknown replay case: " + ", ".join(unknown))
        wanted.update(case_ids)
    for scope in scopes or ():
        matches = {cid for cid, case in cases.items() if matches_scope(case["scope"], scope)}
        if not matches:
            raise ValueError(f"no replay cases matched scope: {scope!r}")
        wanted.update(matches)
    return {cid: case for cid, case in cases.items() if cid in wanted}


def grade(repo, path, cases, digest, *, all_cases=None, diagnostics=None, gaps=None):
    rev = git(repo, "rev-parse", "HEAD")
    if git(repo, "status", "--porcelain"):
        raise ValueError(f"expected a clean checkout: {repo}")
    report = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if report["revision"] != rev or report["suite"] != digest:
        raise ValueError("evidence revision or suite mismatch")
    profile = report["profile"]
    if not isinstance(profile, str) or not profile.strip():
        raise ValueError("missing client/model/settings/fixture profile")
    rows = report["observations"]
    known_ids = (all_cases or cases).keys()
    if not isinstance(rows, dict) or rows.keys() - known_ids:
        raise ValueError("invalid observations or unknown case")
    scores = {}
    for key, case in cases.items():
        row = rows.get(key, {})
        values = row.get("values", {})
        if not isinstance(values, dict):
            raise ValueError(f"{key}: invalid values")
        if diagnostics is not None and case.get("observe"):
            diagnostics[key] = {field: values.get(field) for field in case["observe"]}
        wanted = case["expect"]
        missing = sorted(wanted.keys() - values.keys())
        failed = sorted(k for k, expected in wanted.items() if k in values
                        and (type(values[k]) is not type(expected) or values[k] != expected))
        sourced = isinstance(row.get("source"), str) and bool(row["source"].strip())
        if not sourced or missing:
            scores[key] = "missing"
        else:
            scores[key] = "fail" if failed else "pass"
        if gaps is not None and scores[key] != "pass":
            gaps[key] = {"missing_source": not sourced, "missing": missing, "mismatched": failed}
    return rev, profile, scores


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--scope", action="append", help="filter cases by scope tag or exact scope (repeatable)")
    ap.add_argument("--case", action="append", dest="cases", help="select specific case ID (repeatable)")
    for arg in ("repo", "evidence", "baseline-repo", "baseline-evidence"):
        ap.add_argument("--" + arg, type=Path)
    a = ap.parse_args()
    if a.dry_run and any((a.repo, a.evidence, a.baseline_repo, a.baseline_evidence)):
        ap.error("--dry-run only validates the suite and cannot grade evidence")
    all_cases, digest = suite()
    cases = select_cases(all_cases, scopes=a.scope, case_ids=a.cases)
    if a.dry_run:
        out = {"suite": digest, "validated_cases": list(cases), "executed": 0}
        if len(cases) != len(all_cases):
            out["suite_total"] = len(all_cases)
        print(json.dumps(out))
        return 0
    if not a.repo or not a.evidence or bool(a.baseline_repo) != bool(a.baseline_evidence):
        ap.error("supply --repo and --evidence; both baseline options must be supplied together")
    diagnostics, gaps = {}, {}
    rev, profile, scores = grade(a.repo, a.evidence, cases, digest, all_cases=all_cases,
                                 diagnostics=diagnostics, gaps=gaps)
    result = {"revision": rev, "cases": scores, "diagnostics": diagnostics, "passed": list(scores.values()).count("pass"),
              "total": len(cases), "gaps": gaps}
    if len(cases) != len(all_cases):
        result["suite_total"] = len(all_cases)
    if a.baseline_repo:
        previous, old_gaps = {}, {}
        base, bp, before = grade(a.baseline_repo, a.baseline_evidence, cases, digest,
                                 all_cases=all_cases, diagnostics=previous, gaps=old_gaps)
        if profile != bp:
            raise ValueError("different run profiles")
        result.update(baseline=base, baseline_cases=before, baseline_diagnostics=previous, baseline_gaps=old_gaps,
                      improvements=[k for k in cases if before[k] == "fail" and scores[k] == "pass"],
                      regressions=[k for k in cases if before[k] == "pass" and scores[k] == "fail"],
                      incomplete=[k for k in cases if "missing" in (before[k], scores[k])])
    print(json.dumps(result, indent=2))
    return int(any(s != "pass" for s in scores.values()) or bool(result.get("incomplete")))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"invalid replay input: {exc}")
