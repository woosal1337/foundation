# 0009: A repository holds no task reference

Date: 2026-11-16

Status: Accepted. It replaces the branch name rule of decision 0005.

## Context

A private task board owns the tasks and their statuses. The template put the task ID in each branch name, in a `Task:` line of each commit, in the pull request template, in the name of each OpenSpec change, and in each decision record. A public repository then shows the private board to each reader. The owner stated on 2026-11-16 that no repository and no GitHub page shows a task.

## Decision

1. A repository and its GitHub pages hold no task ID, no task status, and no `Task:` line.
2. The link goes one way: the task records the branch, the commits, and the pull request.
3. A branch name is the kind of the change and a slug: `feat-`, `fix-`, `docs-`, `chore-`, `refactor-`, or `test-`. An OpenSpec change has a slug only.
4. The `commits` check rejects a task reference in a new commit message and in a branch name. The `secrets` check rejects one in a tracked file or its path. The Claude Code guard blocks one in a commit, a branch name, a tag, a pull request, an issue, or a release.
5. The checks find a task ID with the board key in `PROJECT.json`. The key stays there for that purpose.

## Alternatives

- **A general pattern for each ID of the form `ABC-12`.** It also matches `SHA-256`, `UTF-8`, and `ISO-8601`, so it rejects correct text.
- **No board key in the repository.** The checks then find no task ID. A key without a number names no task.
- **A check of the full history.** The commits before this decision carry `Task:` lines. The check reads only the commits that the default branch does not hold yet.

## Consequences

- A reader of a repository finds the reason of a change in the commit body, the pull request, and the decisions, not in a task.
- The commits before this decision keep their `Task:` lines until the owner rewrites the history.
- No rule finds a task ID of another board, or a task status in plain words. The review covers those.
- A project without a board key gets a notice from the `secrets` check, and no check of task IDs.
