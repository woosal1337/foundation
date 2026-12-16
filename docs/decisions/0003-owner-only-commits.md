# 0003: Commits name only the owner

Date: 2026-11-12

Status: Accepted.

## Context

The user wants a strict rule: commits and history name only the owner. The first history of this template broke it twice. Claude Code added a `Co-Authored-By` trailer to each commit. GitHub's merge button made a merge commit with GitHub as the committer, and with the account email instead of the project email. Agents add such lines by default. GitHub offers no fast-forward merge: its merge, squash, and rebase methods each make GitHub the committer.

## Decision

1. `PROJECT.json` names the owner. Every commit has the owner as author and committer, is signed, carries no attribution, and has one parent.
2. `tools/check-commits.py` checks the whole history as the required `commits` check. It runs in the `commit-msg` and `pre-push` Git hooks, in the Stop hook, and in CI, which checks out the pull request head.
3. Merges are local fast-forwards: `python3 tools/quality.py merge <branch>`.
4. The ruleset drops its pull request rule, which forces GitHub's merge. It requires the `checks` job, signed commits, and linear history, and it blocks force pushes and deletion.
5. The Claude Code guard blocks `gh pr merge`, the merge APIs, hand-made commit statuses, hook bypasses, and attribution in commit, tag, and pull request text. The template and the user settings turn off Claude Code's attribution.
6. The check reads `owner` and `since` from `origin/main`, so a branch cannot exempt itself. The required check accepts only the GitHub Actions app.
7. Delete and recreate the foundation repository, with its two commits rebuilt and re-signed, so that no old commit remains on GitHub.

## Alternatives

- **Keep GitHub merges and allow GitHub as committer.** This breaks the rule on every merge.
- **Squash or rebase merges.** GitHub still becomes the committer, and the owner's signature is lost.
- **A ruleset bypass for the owner, with the pull request rule kept.** Agents push with the owner's token, so a bypass would be theirs too. Requiring the CI check on the pushed commit keeps review as the path without a bypass.
- **Rewrite `main` in place.** The pull request's hidden refs on GitHub would keep the old commits. The user chose to recreate the repository.

## Consequences

- A pull request is merged by the command, not by GitHub's button. Turn off squash and rebase merges in each repository's settings.
- A branch that falls behind `main` must be rebased, and CI must pass again.
- An adopting repository sets `quality.commits.since` to its last commit before adoption, unless its history is rewritten.
- The ruleset cannot tell an agent's push from the owner's. The CI check, the signature rule, the guard, and `AGENTS.md` keep the merge with the owner.
