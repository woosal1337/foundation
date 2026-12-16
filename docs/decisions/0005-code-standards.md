# 0005: Code standards and one structure for commits and branches

Date: 2026-11-13

Status: Accepted. Decision 0009 replaces the branch name rule of point 5.

## Context

The user wants every project to follow accepted practice from its first line, in every language: a formatter and a linter, a style guide that is read before the first code, consistent code, a purpose for every part, reuse, and no dead code. The template named no tools and had no step that confirms a stack. Commit subjects and branch names had a format only by habit.

## Decision

1. `docs/standards.md` lists a default formatter, linter, type checker, unused-code tool, test runner, audit tool, and style guide for twelve languages. The list was researched on 2026-11-13 and carries its sources.
2. The defaults are a starting point. Before the first code, the agent confirms the stack with the user, reads the current official guidance, and records the choices in `docs/stack.md`.
3. `AGENTS.md` holds six strict code rules: stack first, one toolchain, purpose, reuse, no dead code, and speed by measurement.
4. The quality runner requires an `unused` check in every project.
5. Commit subjects have one format, and the commit check enforces it. Branch names carry the task ID, and the commit hook enforces that. The hook also keeps commits off the default branch.

## Alternatives

- **Pin one toolchain per language in the template.** The tools change within months. TypeScript 7 already split the linters. A dated default with a research step ages better.
- **Black as the Python formatter.** Ruff's formatter is a drop-in replacement for Black, is the more used tool now, and also lints. Black stays the runner-up.
- **Conventional Commits.** It helps when releases and changelogs are generated from commits. The projects here write changelogs by hand, and the existing history uses plain imperative subjects, as Git's own guide asks.
- **A required type check.** Shell and SQL projects have no type checker. A project with one lists it in `quality.required`.

## Consequences

- A new project spends its first step on the stack and its record, before any product code.
- Each stack needs an unused-code tool. `docs/standards.md` names one for the common stacks.
- A commit on a branch with a free name is rejected. So is a second commit on `main`.
- The defaults in `docs/standards.md` need a new research pass from time to time.
