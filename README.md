# Foundation

The template for every new project, and the source for updating existing ones.
It gives each repository one agent workflow: a task on a private board, an OpenSpec change for each behavior change, tests first, checks that block a bad commit, a fresh review, and a pull request.

Read [decision 0001](docs/decisions/0001-spec-driven-workflow.md) for the research and the reasons.
The decisions record the history of the template before its public release. This repository starts with one commit, so a decision can name a commit or a number that is not here.

## The workflow

[`AGENTS.md`](AGENTS.md) owns the eight steps. In short:

1. **Task.** Find or create the task on the task board. Set it in progress.
2. **Size.** A behavior change is a spec change. Everything else is small.
3. **Spec.** For a spec change, `/openspec-propose`, approval, then `/openspec-apply-change`.
4. **Branch.** Never on `main`.
5. **Test first.**
6. **Verify.** `python3 tools/quality.py check`, the product checks, and a fresh review of the diff.
7. **Deliver.** Archive the change, push, open a pull request, wait for CI.
8. **Record.** Write the result in the task.

| Concern | Owner |
| --- | --- |
| What to do, and its state | The task on the task board |
| What the system must do | `openspec/specs/`, and changes in `openspec/changes/` |
| How an agent works | `AGENTS.md`. `CLAUDE.md` imports it. |
| Which checks run | `PROJECT.json` |
| What blocks a bad change | Git hooks, CI, the branch ruleset, and the Claude Code hooks. Read [the quality gates](docs/quality.md). |

The task board is your own tracker, outside the repository. `board.key` in `PROJECT.json` holds the prefix of its task IDs, such as `KEY` for `KEY-12`. The checks use the key to keep task IDs out of the repository.

## Set up a machine

Do this once on each machine.

```bash
npm install -g @fission-ai/openspec@2.0.0
brew install uv gh gitleaks
gh auth login
```

## Use the template as your own

The template names its owner and its repository. Make a copy with a new history, and change both in the copy. A fork keeps the commits of this owner, and the `commits` check of your copy rejects them.

1. Copy the files without the history: clone the repository, delete its `.git` folder, and run `git init -b main`.
2. In `PROJECT.json`, set `owner` to your name and your commit address. Set `github.owner` to your GitHub account, and `remote` and `github.url` to the repository of your copy.
3. In `.gitleaks.toml`, replace the owner's address in the allowlist of the `private-email` rule with your commit address.
4. Set up Git to sign your commits.
5. Make the first commit, and push it to the repository of your copy.

Without step 2, the new-project command stops, because the first commit does not name the owner. Without step 3, the `secrets` check reports your address in `PROJECT.json`.

## Start a new project

Run the new-project command from a clean, up-to-date clone of this template. It copies the committed template files without the template's own records, and makes the first commit as you. It removes the new directory again when a step fails.

```bash
git pull --ff-only
python3 tools/new-project.py ../<name>
cd ../<name>
gh repo create <owner>/<name> --private --source . --push
gh api -X POST repos/<owner>/<name>/rulesets --input .github/rulesets/main.json
gh repo edit <owner>/<name> --enable-squash-merge=false --enable-rebase-merge=false --delete-branch-on-merge
python3 tools/quality.py hooks-install
```

The `rulesets` command needs a public repository, or a paid GitHub plan for a private one. On a free plan, GitHub refuses it for a private repository with HTTP 403.

Add `--stack backend`, `--stack web`, or `--stack mobile` for a project with a predefined stack. The command then sets the checks and the CI steps of the stack, writes `docs/stack.md`, and adds the environment module of the stack with `.env.development`. [The environment rules](docs/environments.md) describe development and production. Scaffold the project on its first branch, as that document describes. [The code standards](docs/standards.md#predefined-stacks) list the stacks.

For a public project, add `--public` to the new-project command and to `gh repo create`. The project then starts with `CONTRIBUTING.md`, `SECURITY.md`, a code of conduct, a changelog, and issue forms. Follow [the publishing checklist](docs/publishing.md) before the first push.

Do not use GitHub's "Use this template" button or `gh repo create --template`. GitHub then writes the first commit itself, with GitHub as committer, and the `commits` check rejects it.

Then ask the agent to prepare the project:

1. Fill `PROJECT.json`: name, board key, remote, GitHub metadata, stack, and commands.
2. Rewrite `README.md`, and the **Product contract** and **Architecture** sections of `AGENTS.md`, for the project. Keep the block between the `foundation` markers.
3. Confirm the stack with the user, research it, and record it in `docs/stack.md`, as [the code standards](docs/standards.md) describe. Then run the framework's official scaffolder. Replace the `format`, `lint`, `unused`, and `test` checks with the stack's commands, and install the stack's toolchain in the `Prepare the selected toolchain` step of `.github/workflows/checks.yml`. Remove every comment the scaffolder wrote. The `source-comments` check fails until the code holds none.
4. Update the gates table in `docs/quality.md` for the project. Record the project's first decision as `docs/decisions/0001-<slug>.md`. The template's own decisions stay in the template.
5. Make the first spec with `/openspec-propose`.

## Merge a pull request

Commits name only the owner, so GitHub's merge buttons are off limits: each one makes GitHub the committer. After CI passes, merge on a clean `main`:

```bash
git switch main
python3 tools/quality.py merge <branch>
```

The command fast-forwards `main` to the branch, checks the history, and pushes `main`. GitHub marks the pull request as merged and deletes the branch. Read [Merging](docs/quality.md#merging) for the details.

## Adopt the workflow in an existing repository

Copy only the files that the repository does not have yet. Nothing is overwritten.

```bash
cd <project>
git switch -c chore-adopt-foundation
template=$(mktemp -d)
gh repo clone woosal1337/foundation "$template" -- --depth 1
rsync -a --ignore-existing --exclude .git --exclude README.md --exclude LICENSE --exclude docs/ "$template"/ ./
python3 tools/quality.py hooks-install
```

A copied `PROJECT.json` or `AGENTS.md` still describes the template. Fill it in as steps 1 and 2 of a new project describe.
Then merge by hand the files that the repository already had:

| File | Merge |
| --- | --- |
| `AGENTS.md` | Copy the block between the `foundation` markers into it. Remove the project rules that the block now covers. |
| `PROJECT.json` | Add the `owner` and `spec` keys, the `spec` check at the top of `quality.checks`, the `secrets`, `markdown`, `unused`, and `commits` checks, `quality.source_comments`, and `quality.commits`. Set `quality.commits.since` to the last commit before adoption, unless the history is rewritten. |
| `tools/check-source-comments.py` | Take the template version. Then remove the comments it reports, in this branch or in a branch of their own. |
| `.claude/settings.json` | Add the `attribution` and `hooks` entries. |
| `tools/quality.py` | Take the template version. It requires the `spec`, `secrets`, `markdown`, `unused`, and `commits` checks. |
| `.pre-commit-config.yaml`, `.github/workflows/checks.yml` | Compare. Keep the project's toolchain steps. |

Do not write specs for the whole system at once. Write a spec for a capability when the first change touches it.

## Update a project from the template

The template owns these files. Replace them from the template, then run the checks:

- The block between the `foundation` markers in `AGENTS.md`
- `tools/agent_hooks.py`, `tools/quality.py`, `tools/check-source-comments.py`, `tools/check-commits.py`, `tools/check-secrets.py`, `tools/trusted.py`, and their tests in `tools/tests/`
- `.pre-commit-config.yaml`, `.gitleaks.toml`, `.github/pull_request_template.md`, and `.github/rulesets/main.json`
- `docs/standards.md`, `docs/writing.md`, and `docs/publishing.md`
- The `attribution` and `hooks` entries in `.claude/settings.json`

After an update, run `python3 tools/quality.py hooks-install` again, so that the `commit-msg` hook is installed.

To update OpenSpec, install the new CLI, then run `openspec update` in the project. Set the new version in `spec.version` and in the `spec` check in `PROJECT.json`. Set `foundation.version` to the template's version.

The project owns everything else, also `.markdownlint-cli2.jsonc` after its first copy: add the project's vendored folders to its `ignores`.

## Change the template

Use the same workflow as any project: a task, a branch, and a pull request. Record each change to a shared rule in `docs/decisions/`.

## License

The template has the [MIT license](LICENSE). A project that starts from the template gets no license file: choose one for each project.
