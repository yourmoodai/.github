from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest


def load(relative):
    path = Path(__file__).resolve().parents[1] / "actions" / relative
    spec = spec_from_file_location(path.stem, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


impact = load("pr-impact/impact.py")
cancel = load("cancel-siblings/cancel.py")


class ImpactTest(unittest.TestCase):
    def test_all_paths_participate(self):
        policy = {"default": "workspace", "neutral": ["docs/*.md"], "suites": {"native": ["src/*"]}}
        for paths, expected in [
            (["docs/guide.md"], "none"), (["docs/guide.md", "src/lib"], "native"),
            (["unknown", "docs/renamed.md"], "workspace"), ([], "workspace"),
            (["docs/a.md"] * 3000, "workspace"),
        ]:
            with self.subTest(paths=paths[:2]):
                self.assertEqual(impact.suite_for(paths, policy), expected)


class CancellationTest(unittest.TestCase):
    def setUp(self):
        self.repository = "example/repo"
        self.workflows = {".github/workflows/test.yml": "tests"}
        self.trigger = dict(id=1, run_attempt=1, status="completed", conclusion="failure", event="push",
                            head_sha="a" * 40, path=".github/workflows/test.yml", name="tests",
                            repository={"full_name": self.repository}, head_repository={"full_name": self.repository},
                            head_branch="main")
        self.sibling = dict(self.trigger, id=2, status="in_progress", conclusion=None)

    def exercise(self, candidates, refreshed=None):
        cancelled = []
        refreshed = iter(refreshed or [self.trigger] * 4)

        def lookup(run_id):
            if run_id == 1:
                return next(refreshed)
            return next(item for item in candidates if item["id"] == run_id)

        event = {"repository": self.trigger["repository"], "workflow_run": self.trigger}
        cancel.cancel_siblings(event, self.repository, self.workflows, ["main"], "release/v",
                               lookup, lambda head: candidates, cancelled.append)
        return cancelled

    def test_only_known_siblings_of_failed_attempt(self):
        siblings = [self.sibling, dict(self.sibling, id=3, head_sha="b" * 40),
                    dict(self.sibling, id=4, head_repository={"full_name": "fork/repo"}),
                    dict(self.sibling, id=5, event="pull_request_target"),
                    dict(self.sibling, id=6, event="workflow_dispatch", head_branch="release/v3"),
                    dict(self.sibling, id=7, path=".github/workflows/publish.yml")]
        self.assertEqual(self.exercise(siblings), [2, 6])

    def test_rerun_stops_cancellation(self):
        self.assertEqual(self.exercise([self.sibling], [self.trigger, dict(self.trigger, run_attempt=2)]), [])
