import copy
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "actions/pr-context"))
from context import resolve_context, validation_context


def pull_request():
    return {"state": "open", "number": 7, "html_url": "https://example.test/pull/7",
            "title": "chore: prepare release 0.2.0",
            "base": {"ref": "main", "sha": "b" * 40, "repo": {"full_name": "example/project"}},
            "head": {"ref": "release/v0.2.0", "sha": "a" * 40, "repo": {"full_name": "example/project"}}}


class ContextTests(unittest.TestCase):
    def test_manual_testing_binds_checkout_and_live_pr(self):
        pr = pull_request()
        head, base, merge = 'a' * 40, 'b' * 40, 'c' * 40
        for revision, parents in ((head, [base]), (merge, [base, head])):
            context = validation_context(pr, 'example/project', '7', head, base,
                                         revision, revision, parents)
            self.assertEqual(context['head'], head)
        for revision, checkout, parents in ((merge, head, [base, head]),
                                           (merge, merge, [head, base]),
                                           (merge, merge, [base]), ('main', 'main', [])):
            with self.assertRaises(ValueError):
                validation_context(pr, 'example/project', '7', head, base,
                                   revision, checkout, parents)
        for boundary in ('head', 'base'):
            for key, value in (('sha', 'd' * 40), ('repo', {'full_name': 'other/project'})):
                stale = copy.deepcopy(pr)
                stale[boundary][key] = value
                if boundary == 'head' and key == 'repo':
                    validation_context(stale, 'example/project', '7', head, base, merge, merge, [base, head])
                    continue
                with self.assertRaises(ValueError):
                    validation_context(stale, 'example/project', '7', head, base,
                                       merge, merge, [base, head])

    def test_generated_pr_checks_require_exact_current_head(self):
        pr = pull_request()
        event = {"inputs": {"pr_number": "7", "head_sha": "a" * 40}}
        context = resolve_context(event, "example/project", "a" * 40, lambda _: pr)
        self.assertEqual(context["title"], pr["title"])
        for boundary in ("head", "base"):
            invalid = copy.deepcopy(pr)
            invalid[boundary]["repo"]["full_name"] = "other/project"
            if boundary == 'head':
                self.assertEqual(resolve_context(event, 'example/project', 'a' * 40, lambda _: invalid)['head'], 'a' * 40)
                continue
            with self.assertRaises(ValueError):
                resolve_context(event, "example/project", "a" * 40, lambda _: invalid)
        for field, value in (("state", "closed"), ("head", {**pr["head"], "sha": "c" * 40}),
                             ("base", {**pr["base"], "ref": "other"})):
            invalid = {**pr, field: value}
            with self.assertRaises(ValueError):
                resolve_context(event, "example/project", "a" * 40, lambda _: invalid)
        with self.assertRaises(ValueError):
            resolve_context(event, "example/project", "c" * 40, lambda _: pr)

    def test_ordinary_events_keep_their_native_context(self):
        def no_lookup(_):
            self.fail("ordinary events must not query a generated PR")
        pr = pull_request()
        context = resolve_context({"pull_request": pr, "number": 7}, "example/project", "merge", no_lookup)
        self.assertEqual(context["head"], "a" * 40)
        self.assertEqual(resolve_context({"before": "before"}, "example/project", "after", no_lookup)["head"], "after")
        for event in ({}, {"inputs": {}}, {"inputs": None}):
            with self.subTest(event=event):
                self.assertEqual(resolve_context(event, "example/project", "main", no_lookup),
                                 {"base": "", "head": "main", "title": "", "pr_number": ""})
