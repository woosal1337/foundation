import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ONLY = (
    "tools/new-project.py",
    "tools/tests/test_new_project.py",
    "docs/decisions",
    "templates",
    "stacks",
    "LICENSE",
)
ADVISORIES = ".github/ISSUE_TEMPLATE/config.yml"
WORKFLOW = ".github/workflows/checks.yml"
CHECKS_STEP = "      - name: Project checks\n"
STACK_CHECKS = ("format", "lint", "types", "unused", "test")
SCAFFOLD = """
Scaffold the stack on a branch, as docs/stack.md describes.
The stack checks fail until the scaffold exists."""
USAGE = "Give the directory of the new project. Options: --public, --stack NAME."
RECORDS = (
    ("openspec/specs", ".gitkeep"),
    ("openspec/changes", "archive"),
    ("openspec/changes/archive", ".gitkeep"),
)
MARKER = "<!-- BEGIN:foundation -->"
NAME = re.compile(r"[a-z0-9][a-z0-9._-]*")
PACKAGE = re.compile(r"[a-z_][a-z0-9_]*")
AGENTS_HEAD = """# Agent guidance

Read `README.md`, `PROJECT.json`, and `docs/quality.md` before a change.
This file owns the guidance for every coding agent. `CLAUDE.md` imports it. Keep client files free of duplicate rules.

## Product contract

Describe what the product does, who uses it, and the limits it must never cross.

## Architecture

Describe the modules, the data flow, and the boundaries between them.

"""
PUBLIC = """This project is public. Before the push below, follow docs/publishing.md:
choose a license, fill the community files, and remove private details.
"""
NEXT = """Created {target} with one commit.
{notice}
Next:
  cd {target}
  gh repo create {owner}/{name} --{visibility} --source . --push
  gh api -X POST repos/{owner}/{name}/rulesets --input .github/rulesets/main.json
  gh repo edit {owner}/{name} --enable-squash-merge=false --enable-rebase-merge=false --delete-branch-on-merge
  python3 tools/quality.py hooks-install
The ruleset step needs a public repository, or a paid GitHub plan for a private one.
Then fill PROJECT.json, AGENTS.md, and README.md for the project.{scaffold}"""


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout


def remove(path):
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def copy_files(target, public, stack):
    git(ROOT, "checkout-index", "-a", "--prefix=" + str(target) + os.sep)
    templates = target / "templates"
    shutil.copy2(templates / "README.md", target / "README.md")
    if public:
        shutil.copytree(templates / "public", target, dirs_exist_ok=True)
    if stack is not None:
        apply_stack(target, stack)
    for name in TEMPLATE_ONLY:
        remove(target / name)
    for folder, keep in RECORDS:
        for child in (target / folder).iterdir():
            if child.name != keep:
                remove(child)


def apply_stack(target, name):
    folder = target / "stacks" / name
    if not (folder / "stack.json").is_file():
        known = ", ".join(sorted(path.name for path in (target / "stacks").iterdir()))
        raise ValueError("Unknown stack: " + name + ". Choose one of: " + known + ".")
    names = {"{name}": target.name, "{package}": re.sub(r"[.-]", "_", target.name)}

    def fill(text):
        for placeholder, value in names.items():
            text = text.replace(placeholder, value)
        return text

    definition = (folder / "stack.json").read_text()
    if "{package}" in definition and not PACKAGE.fullmatch(names["{package}"]):
        raise ValueError("Start the project name with a letter for this stack.")
    stack = json.loads(fill(definition))
    path = target / "PROJECT.json"
    project = json.loads(path.read_text())
    checks = []
    for check in project["quality"]["checks"]:
        if check["id"] == STACK_CHECKS[0]:
            checks.extend(stack["checks"])
        owned = check["id"] in STACK_CHECKS
        checks.append({**check, "id": "tools-" + check["id"] if owned else check["id"]})
    project["stack"] = stack["stack"]
    project["commands"] = stack["commands"]
    project["quality"]["required"] = stack["required"]
    project["quality"]["checks"] = checks
    path.write_text(json.dumps(project, indent=2) + "\n")
    workflow = target / WORKFLOW
    steps = workflow.read_text()
    if steps.count(CHECKS_STEP) != 1:
        raise ValueError("Cannot find the checks step in " + WORKFLOW)
    setup = (folder / "ci-steps.yml").read_text()
    workflow.write_text(steps.replace(CHECKS_STEP, setup + CHECKS_STEP))
    document = fill((folder / "stack.md").read_text())
    (target / "docs" / "stack.md").write_text(document)
    copy_stack_files(folder / "files", target, names["{package}"])


def stack_file_names(files, package):
    return {
        source: str(source.relative_to(files)).replace("{package}", package)
        for source in sorted(files.rglob("*"))
        if source.is_file()
    }


def copy_stack_files(files, target, package):
    for source, name in stack_file_names(files, package).items():
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(source.read_text().replace("{package}", package))
        shutil.copymode(source, destination)


def reset_identity(target, public):
    name = target.name
    path = target / "PROJECT.json"
    project = json.loads(path.read_text())
    owner = project["github"]["owner"]
    github = {
        key: value for key, value in project["github"].items() if key != "template"
    }
    project["name"] = name
    project["board"] = {"key": ""}
    project["remote"] = "git@github.com:" + owner + "/" + name + ".git"
    project["github"] = {
        **github,
        "url": "https://github.com/" + owner + "/" + name,
        "description": "",
        "topics": [],
        "visibility": "public" if public else "private",
    }
    path.write_text(json.dumps(project, indent=2) + "\n")
    agents = target / "AGENTS.md"
    shared = agents.read_text()
    agents.write_text(AGENTS_HEAD + shared[shared.index(MARKER) :])
    replacements = [(target / "README.md", "{name}", name)]
    if public:
        replacements.append((target / ADVISORIES, "{owner}/{name}", owner + "/" + name))
    for file, old, new in replacements:
        file.write_text(file.read_text().replace(old, new))
    return owner


def create(target, public, stack):
    copy_files(target, public, stack)
    owner = reset_identity(target, public)
    git(target, "init", "-q", "-b", "main")
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", "Start from the foundation template")
    checked = subprocess.run(
        [sys.executable, "tools/check-commits.py"],
        cwd=target,
        check=False,
        capture_output=True,
        text=True,
    )
    if checked.returncode:
        raise ValueError(checked.stderr.strip())
    return owner


def main():
    public = "--public" in sys.argv[1:]
    paths = [argument for argument in sys.argv[1:] if argument != "--public"]
    stack = None
    if "--stack" in paths:
        at = paths.index("--stack")
        stack = "".join(paths[at + 1 : at + 2])
        del paths[at : at + 2]
    if len(paths) != 1 or paths[0].startswith("-") or stack == "":
        raise ValueError(USAGE)
    target = Path(os.path.abspath(Path(paths[0]).expanduser()))
    if not NAME.fullmatch(target.name):
        raise ValueError(
            "Use lowercase letters, digits, dots, and dashes in the project name."
        )
    if target.resolve().is_relative_to(ROOT):
        raise ValueError("Create the project outside the template.")
    if target.exists() and any(target.iterdir()):
        raise ValueError("The directory is not empty: " + str(target))
    leftovers = [target] if not target.exists() else None
    try:
        owner = create(target, public, stack)
    except (ValueError, OSError, subprocess.CalledProcessError):
        for path in leftovers or list(target.iterdir()):
            remove(path)
        raise
    visibility = "public" if public else "private"
    notice = PUBLIC if public else ""
    print(
        NEXT.format(
            target=target,
            owner=owner,
            name=target.name,
            visibility=visibility,
            notice=notice,
            scaffold=SCAFFOLD if stack else "",
        )
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        reason = getattr(error, "stderr", None) or str(error)
        print("New project failed: " + reason.strip(), file=sys.stderr)
        sys.exit(1)
