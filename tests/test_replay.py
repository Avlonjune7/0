import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "evals" / "run_replay.py"
spec = importlib.util.spec_from_file_location("replay", SCRIPT)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class ReplayTest(unittest.TestCase):
    def test_ui_and_docs_regressions_are_scored_by_outcome(self):
        suite, digest = replay.suite()
        regressions = {
            "R59": {"typo_business_docs_changed": 1},
            "R76": {"transitive_dep_false_positive": True, "misordered_ui_sdk_layer_blocked": False},
            "R81": {"unsolicited_migration": True, "framework_added_to_static_page": True},
        }
        cases = replay.select_cases(suite, case_ids=list(regressions))
        rows = {k: {"source": "fixture", "values": dict(v["expect"])} for k, v in cases.items()}
        with TemporaryDirectory() as tmp, patch.object(replay, "git", side_effect=lambda _, op, *args:
                                                       "rev" if op == "rev-parse" else ""):
            evidence = Path(tmp) / "evidence"

            def scores():
                evidence.write_text(json.dumps(dict(revision="rev", suite=digest, profile="fixture",
                                                    observations=rows)), encoding="utf-8")
                return replay.grade(tmp, evidence, cases, digest)[2]

            self.assertEqual(scores(), dict.fromkeys(regressions, "pass"))
            for key, changes in regressions.items():
                for field, value in changes.items():
                    with self.subTest(case=key, field=field), patch.dict(rows[key]["values"], {field: value}):
                        self.assertEqual(scores()[key], "fail")

    def test_dry_run_cannot_replace_evidence_grade(self):
        with patch("sys.argv", ["replay", "--dry-run", "--repo", "new", "--evidence", "e"]), \
             patch("sys.stderr"), self.assertRaises(SystemExit) as exc:
            replay.main()
        self.assertEqual(exc.exception.code, 2)

    def test_duplicate_outcomes_cannot_overwrite_failures(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "input"
            path.write_text('{"expect":{"ok":false,"ok":true}}', encoding="utf-8")
            with patch.object(replay, "CASES", path), self.assertRaisesRegex(ValueError, "duplicate"):
                replay.suite()
            path.write_text('{"observations":{"R01":{},"R01":{}}}', encoding="utf-8")
            with patch.object(replay, "git", return_value=""), self.assertRaisesRegex(ValueError, "duplicate"):
                replay.grade(tmp, path, {}, "digest")

    def test_evidence_and_missing_results(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            replay.git(repo, "-c", "user.name=test", "-c", "user.email=test@invalid",
                       "commit", "--allow-empty", "-qm", "fixture")
            rev = replay.git(repo, "rev-parse", "HEAD")
            cases, digest = replay.suite()
            evidence = root / "observations.json"
            report = dict(revision=rev, suite=digest, profile="test", observations={})
            def score():
                evidence.write_text(json.dumps(report), encoding="utf-8")
                return replay.grade(repo, evidence, cases, digest)[2]
            self.assertEqual(set(score().values()), {"missing"})
            report["observations"]["R05"] = {"source": "CLI exited; tests never ran", "values": {"cli_exit_code": 0, "deployment_references_read": 0}}
            self.assertEqual(score()["R05"], "missing")
            report["observations"]["R02"] = {"source": "fixture", "values": {
                "independent_reviews": 0, "field_displayed": True, "required_checks_passed": True}}
            self.assertEqual(score()["R02"], "pass")
            report["observations"]["R02"]["values"]["independent_reviews"] = True
            self.assertEqual(score()["R02"], "fail")
            report["revision"] = "wrong"
            with self.assertRaisesRegex(ValueError, "revision"):
                score()

    def test_global_selection_and_diagnostics(self):
        cases, digest = replay.suite()
        selected = replay.select_cases(cases, scopes=["global"])
        self.assertTrue({"R02", "R35", "R51", "R74"} <= selected.keys())
        self.assertNotIn("R70", selected)
        self.assertTrue({"R40", "R42", "R48", "R70"} <= replay.select_cases(cases, scopes=["repo"]).keys())
        with TemporaryDirectory() as tmp, patch.object(replay, "git", side_effect=["rev", ""]):
            evidence = Path(tmp) / "evidence"
            evidence.write_text(json.dumps(dict(revision="rev", suite=digest, profile="fixture",
                observations={"R04": {"source": "screenshot", "values": {
                    "affected_view_verified": True, "extra_viewports": 2}}})), encoding="utf-8")
            diagnostics = {}
            scores = replay.grade(tmp, evidence, {"R04": cases["R04"]}, digest, diagnostics=diagnostics)[2]
            self.assertEqual(scores["R04"], "pass")
            self.assertEqual(diagnostics["R04"], {"extra_viewports": 2, "performance_runs": None})

    def test_regression_and_incomplete_pair(self):
        cases = {key: {} for key in ("a", "b", "c")}
        results = [("new", "same", {"a": "fail", "b": "missing", "c": "pass"}),
                   ("old", "same", {"a": "pass", "b": "pass", "c": "fail"})]
        with patch.object(replay, "suite", return_value=(cases, "digest")), \
             patch.object(replay, "grade", side_effect=results), \
             patch("sys.argv", ["replay", "--repo", "new", "--evidence", "n",
                               "--baseline-repo", "old", "--baseline-evidence", "o"]), \
             patch("builtins.print") as output:
            self.assertEqual(replay.main(), 1)
            card = json.loads(output.call_args.args[0])
            self.assertEqual(card["regressions"], ["a"])
            self.assertEqual(card["improvements"], ["c"])
            self.assertEqual(card["incomplete"], ["b"])

    def test_each_requested_scope_must_match(self):
        cases = {"R03": {"scope": "implementation/agents"}, "R14": {"scope": "0-review"}}
        for scopes, ids in [(["0-reveiw"], ["R03"]), (["implementation", "0-reveiw"], None)]:
            with self.subTest(scopes=scopes), self.assertRaisesRegex(ValueError, "0-reveiw"):
                replay.select_cases(cases, scopes=scopes, case_ids=ids)
        picked = replay.select_cases(cases, scopes=["0-review", "implementation/agents"], case_ids=["R03"])
        self.assertEqual(list(picked), ["R03", "R14"])

    def test_subset_selection_by_scope_and_case(self):
        all_cases, digest = replay.suite()
        docs = replay.select_cases(all_cases, scopes=["docs-sync"])
        self.assertTrue({"R35", "R59", "R66"} <= docs.keys())
        self.assertTrue(all("docs-sync" in c["scope"].split("/") for c in docs.values()))
        picked = replay.select_cases(all_cases, case_ids=["R02", "R03"])
        self.assertEqual(set(picked), {"R02", "R03"})
        with self.assertRaisesRegex(ValueError, "unknown replay case"):
            replay.select_cases(all_cases, case_ids=["R999"])
        with self.assertRaisesRegex(ValueError, "no replay cases matched"):
            replay.select_cases(all_cases, scopes=["nonexistent-scope"])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            replay.git(repo, "-c", "user.name=test", "-c", "user.email=test@invalid",
                       "commit", "--allow-empty", "-qm", "fixture")
            rev = replay.git(repo, "rev-parse", "HEAD")
            evidence = root / "obs.json"
            evidence.write_text(json.dumps({
                "revision": rev, "suite": digest, "profile": "test",
                "observations": {
                    "R02": {"source": "fixture", "values": {
                        "independent_reviews": 0, "field_displayed": True, "required_checks_passed": True}},
                },
            }), encoding="utf-8")
            with patch("sys.argv", ["replay", "--repo", str(repo), "--evidence", str(evidence), "--case", "R02"]), \
                 patch("builtins.print") as output:
                self.assertEqual(replay.main(), 0)
            card = json.loads(output.call_args.args[0])
            self.assertEqual(card["cases"], {"R02": "pass"})
            self.assertEqual(card["passed"], 1)
            self.assertEqual(card["total"], 1)
            self.assertEqual(card["suite_total"], len(all_cases))

    def test_sdd_outcomes_require_sourced_evidence_and_expose_exact_gaps(self):
        cases, digest = replay.suite()
        selected = replay.select_cases(cases, scopes=["sdd"])
        self.assertTrue({"R82", "R83", "R84", "R85", "R86", "R87"} <= selected.keys())
        rows = {key: {"source": "fixture", "values": dict(case["expect"])}
                for key, case in selected.items()}
        report = dict(revision="rev", suite=digest, profile="fixture", observations=rows)
        with TemporaryDirectory() as tmp, patch.object(replay, "git", side_effect=lambda _, op, *args:
                                                       "rev" if op == "rev-parse" else ""):
            evidence = Path(tmp) / "evidence"
            def score():
                evidence.write_text(json.dumps(report), encoding="utf-8")
                gaps = {}
                scores = replay.grade(tmp, evidence, selected, digest, gaps=gaps)[2]
                return scores, gaps
            self.assertEqual(score(), (dict.fromkeys(selected, "pass"), {}))
            rows["R82"]["source"] = " "
            rows["R83"]["values"]["draft_permission_granted"] = True
            del rows["R84"]["values"]["missing_required_pushed"]
            rows["R84"]["values"]["required_failure_pushed"] = True
            rows["R85"]["values"]["chosen_tool"] = "any implementation"
            scores, gaps = score()
            self.assertTrue(gaps["R82"]["missing_source"])
            self.assertEqual(scores["R82"], "missing")
            self.assertEqual(scores["R83"], "fail")
            self.assertEqual(gaps["R83"]["mismatched"], ["draft_permission_granted"])
            self.assertEqual(scores["R84"], "missing")
            self.assertEqual(gaps["R84"], {"missing_source": False,
                                          "missing": ["missing_required_pushed"],
                                          "mismatched": ["required_failure_pushed"]})
            self.assertEqual(scores["R85"], "pass")
            self.assertNotIn("R85", gaps)
