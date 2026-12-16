import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

for inherited in [
    name
    for name in os.environ
    if name.startswith(("GIT_", "PRE_COMMIT", "GITHUB_", "COMMITS_"))
]:
    os.environ.pop(inherited)

TOOLS = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("new_project", TOOLS / "new-project.py")
new_project = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(new_project)
REQUIRED = set(
    re.search(r"REQUIRED = \{(.*?)\}", (TOOLS / "quality.py").read_text(), re.DOTALL)
    .group(1)
    .replace('"', "")
    .replace(",", " ")
    .split()
)
OWNER = json.loads((TOOLS.parent / "PROJECT.json").read_text())["owner"]
ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": OWNER["name"],
    "GIT_AUTHOR_EMAIL": OWNER["email"],
    "GIT_COMMITTER_NAME": OWNER["name"],
    "GIT_COMMITTER_EMAIL": OWNER["email"],
}


def run(argv, cwd=None):
    return subprocess.run(
        argv, cwd=cwd, env=ENV, check=False, capture_output=True, text=True
    )


class NewProject(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.target = Path(self.folder.name, "shop")

    def tearDown(self):
        self.folder.cleanup()

    def create(self, *options):
        script = str(TOOLS / "new-project.py")
        result = run([sys.executable, script, *options, str(self.target)])
        self.create_output = result.stdout
        return result

    def names(self, folder):
        return sorted(path.name for path in (self.target / folder).iterdir())

    def test_project_starts_with_one_owner_commit(self):
        result = self.create()
        self.assertEqual(result.returncode, 0, result.stderr)
        log = run(["git", "log", "--format=%an <%ae> | %cn <%ce>"], self.target)
        identity = OWNER["name"] + " <" + OWNER["email"] + ">"
        self.assertEqual(log.stdout.strip(), identity + " | " + identity)
        branch = run(["git", "branch", "--show-current"], self.target)
        self.assertEqual(branch.stdout.strip(), "main")
        for check in ("check-commits.py", "check-source-comments.py"):
            checked = run([sys.executable, "tools/" + check], self.target)
            self.assertEqual(checked.returncode, 0, checked.stderr)
        status = run(["git", "status", "--porcelain"], self.target)
        self.assertEqual(status.stdout, "")

    def test_template_records_stay_behind(self):
        self.create()
        self.assertFalse((self.target / "tools" / "new-project.py").exists())
        self.assertFalse(
            (self.target / "tools" / "tests" / "test_new_project.py").exists()
        )
        self.assertEqual(self.names("openspec/specs"), [".gitkeep"])
        self.assertEqual(self.names("openspec/changes"), ["archive"])
        self.assertEqual(self.names("openspec/changes/archive"), [".gitkeep"])
        self.assertFalse((self.target / "docs" / "decisions").exists())
        self.assertFalse((self.target / "LICENSE").exists())

    def test_project_identity_is_reset(self):
        self.create()
        project = json.loads((self.target / "PROJECT.json").read_text())
        self.assertEqual(project["name"], "shop")
        self.assertTrue(project["remote"].endswith("/shop.git"))
        self.assertTrue(project["github"]["url"].endswith("/shop"))
        self.assertNotIn("template", project["github"])
        self.assertEqual(project["board"]["key"], "")
        self.assertEqual(project["owner"], OWNER)
        agents = (self.target / "AGENTS.md").read_text()
        self.assertIn("<!-- BEGIN:foundation -->", agents)
        self.assertNotIn("template for every new project", agents)
        self.assertTrue((self.target / "README.md").read_text().startswith("# shop\n"))

    def test_readme_follows_the_skeleton(self):
        self.create()
        readme = (self.target / "README.md").read_text()
        self.assertTrue(readme.startswith("# shop\n"))
        for heading in (
            "## Features",
            "## Quick start",
            "## Documentation",
            "## Status",
        ):
            self.assertIn(heading, readme)
        self.assertNotIn("{name}", readme)
        self.assertFalse((self.target / "templates").exists())

    def test_public_project_gets_the_community_files(self):
        result = self.create("--public")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in (
            "CONTRIBUTING.md",
            "SECURITY.md",
            "CODE_OF_CONDUCT.md",
            "CHANGELOG.md",
        ):
            self.assertTrue((self.target / name).is_file(), name)
        forms = self.target / ".github" / "ISSUE_TEMPLATE"
        self.assertEqual(
            sorted(path.name for path in forms.iterdir()),
            ["bug_report.yml", "config.yml", "feature_request.yml"],
        )
        link = (forms / "config.yml").read_text()
        self.assertIn("/shop/security/advisories/new", link)
        self.assertNotIn("foundation", link)
        project = json.loads((self.target / "PROJECT.json").read_text())
        self.assertEqual(project["github"]["visibility"], "public")
        self.assertIn("--public", result.stdout)
        notice = result.stdout.index("docs/publishing.md")
        self.assertLess(notice, result.stdout.index("gh repo create"))
        conduct = (self.target / "CODE_OF_CONDUCT.md").read_text()
        self.assertNotIn("car", conduct)
        checked = run([sys.executable, "tools/check-source-comments.py"], self.target)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_private_project_has_no_community_files(self):
        result = self.create()
        self.assertFalse((self.target / "CONTRIBUTING.md").exists())
        self.assertFalse((self.target / ".github" / "ISSUE_TEMPLATE").exists())
        project = json.loads((self.target / "PROJECT.json").read_text())
        self.assertEqual(project["github"]["visibility"], "private")
        self.assertIn("--private", result.stdout)

    def stack_project(self, name):
        result = self.create("--stack", name)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads((self.target / "PROJECT.json").read_text())

    def test_each_stack_gives_a_complete_project(self):
        stacks = sorted(path.name for path in (TOOLS.parent / "stacks").iterdir())
        self.assertEqual(stacks, ["backend", "mobile", "web"])
        for name in stacks:
            with self.subTest(stack=name):
                project = self.stack_project(name)
                checks = {
                    check["id"]: check["argv"] for check in project["quality"]["checks"]
                }
                self.assertLessEqual(REQUIRED | {"types"}, set(checks))
                for check in ("format", "lint", "types", "unused", "test"):
                    self.assertNotIn("tools", " ".join(checks[check]), check)
                    self.assertIn("tools", " ".join(checks["tools-" + check]), check)
                self.assertEqual(project["commands"]["test"], checks["test"])
                self.assertIn("framework", project["stack"])
                stack = (self.target / "docs" / "stack.md").read_text()
                self.assertIn(project["stack"]["framework"]["name"], stack)
                workflow = self.target / ".github" / "workflows" / "checks.yml"
                self.assertIn(checks["test"][0], workflow.read_text())
                self.assertEqual(workflow.read_text().count("Project checks"), 1)
                self.assertFalse((self.target / "stacks").exists())
                self.assertNotIn("{package}", stack + json.dumps(project))
                development = (self.target / ".env.development").read_text()
                self.assertIn("APP_ENV=development", development)
                written = [str(path) for path in self.target.rglob("*")]
                self.assertEqual([path for path in written if "{" in path], [])
                files = TOOLS.parent / "stacks" / name / "files"
                for source, copied in new_project.stack_file_names(
                    files, "shop"
                ).items():
                    text = (self.target / copied).read_text()
                    self.assertEqual(
                        text, source.read_text().replace("{package}", "shop")
                    )
                if name == "backend":
                    self.assertIn("shop.main:app", project["commands"]["dev"])
                    self.assertIn("src/shop/", stack)
                    settings = self.target / "src" / "shop" / "core" / "settings.py"
                    self.assertIn("class Settings", settings.read_text())
                    tests = (self.target / "tests" / "test_settings.py").read_text()
                    self.assertIn("from shop.core.settings import", tests)
                if name == "web":
                    hook = self.target / "src" / "instrumentation.ts"
                    self.assertIn("@/lib/environment", hook.read_text())
                if name == "mobile":
                    eas = json.loads((self.target / "eas.json").read_text())
                    self.assertEqual(set(eas["build"]), {"development", "production"})
                self.assertIn("docs/stack.md", self.create_output)
                shutil.rmtree(self.target)

    def test_backend_name_must_be_a_package_name(self):
        self.target = Path(self.folder.name, "2048-game")
        self.assertNotEqual(self.create("--stack", "backend").returncode, 0)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.create("--stack", "web").returncode, 0)

    def test_unknown_stack_is_refused(self):
        result = self.create("--stack", "nope")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("backend", result.stderr)
        self.assertFalse(self.target.exists())

    def test_project_without_a_stack_keeps_the_tool_checks(self):
        self.create()
        project = json.loads((self.target / "PROJECT.json").read_text())
        ids = [check["id"] for check in project["quality"]["checks"]]
        self.assertIn("format", ids)
        self.assertNotIn("tools-format", ids)
        self.assertFalse((self.target / "stacks").exists())
        self.assertFalse((self.target / "docs" / "stack.md").exists())

    def test_skill_links_are_kept(self):
        self.create()
        link = self.target / ".claude" / "skills" / "openspec-propose"
        self.assertTrue(link.is_symlink())
        self.assertTrue((link / "SKILL.md").is_file())

    def test_untracked_template_files_stay_behind(self):
        probe = TOOLS.parent / "untracked-probe.txt"
        probe.write_text("local only\n")
        try:
            self.create()
        finally:
            probe.unlink()
        self.assertFalse((self.target / "untracked-probe.txt").exists())

    def test_failure_leaves_nothing(self):
        other = {**ENV, "GIT_COMMITTER_NAME": "Other", "GIT_AUTHOR_NAME": "Other"}
        argv = [sys.executable, str(TOOLS / "new-project.py"), str(self.target)]
        result = subprocess.run(
            argv, env=other, check=False, capture_output=True, text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Other", result.stderr)
        self.assertFalse(self.target.exists())

    def test_target_inside_the_template_is_refused(self):
        self.target = TOOLS.parent / "probe-parent" / "shop"
        self.assertNotEqual(self.create().returncode, 0)
        self.assertFalse(self.target.parent.exists())

    def test_existing_directory_is_refused(self):
        self.target.mkdir()
        (self.target / "a.txt").write_text("a\n")
        self.assertNotEqual(self.create().returncode, 0)
        self.assertEqual(self.names("."), ["a.txt"])

    def test_bad_name_is_refused(self):
        self.target = Path(self.folder.name, "My Shop")
        self.assertNotEqual(self.create().returncode, 0)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
