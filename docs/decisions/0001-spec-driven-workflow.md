# 0001: One spec-driven workflow for every project

Date: 2026-11-12

Status: Accepted.

## Context

One person works on many repositories, both new and existing, with several coding agents: Claude Code, Codex, Cursor, and pi. A private task board already owns task state. Foundation version 1 already had the quality gates: `PROJECT.json`, `tools/quality.py`, the Git hooks, and CI.

Version 1 had no shared way to plan a change, nothing that made an agent verify before it finished, and no pull request flow.

The goal is one workflow that every agent follows in every project. It must cover the plan, the tests, the checks, the review, the pull request, and the task record. It must enforce each step instead of only describing it.

## Options

| | BMAD Method | GitHub Spec Kit | OpenSpec | Superpowers, GSD, Compound Engineering |
| --- | --- | --- | --- | --- |
| Unit of work | A product: brief, PRD, architecture, epics, stories | A feature: one `specs/NNN-name/` folder and branch | A change: a delta against living specs | A task: brainstorm, plan, execute |
| Specs after the work | Kept as documents | Spec-first: the folders pile up per feature | Spec-anchored: deltas merge into `openspec/specs/` on archive | No spec store |
| Existing repositories | Heavy | An extra guide | The main use case | Any |
| Ceremony on a small change | High | High | Low, and optional | Medium |
| Agents | Many, through an installer | 30+ integrations | 30+, with skills in `.agents/skills/` | Plugins, installed per agent |
| Release state, November 2026 | v6.12, with renamed workflows and shims that v7 removes | v1.4.0, released on November 10 | v2.0.0, released on November 11 | Active, versions not checked |

## Decision

Use OpenSpec 2.0.0 as the only spec framework. Keep the version 1 gates as the enforcement layer. Write the process discipline (test first, fresh review, verify before finishing, finish the branch) as steps in `AGENTS.md`, and enforce it with Git hooks, CI, a branch ruleset, and Claude Code hooks.

Each concern has one owner:

| Concern | Owner |
| --- | --- |
| What to do, and its state | The task on the task board |
| What the system must do | `openspec/specs/`, and changes in `openspec/changes/` |
| How an agent works | `AGENTS.md` |
| Which checks run | `PROJECT.json` |
| What blocks a bad change | Git hooks, CI, the ruleset, and `tools/agent_hooks.py` |

## Reasons

1. **The specs stay true.** OpenSpec merges each change into the main specs when it is archived. Böckeler found that most tools are only spec-first, and that they leave open how a spec is kept current over time. Spec Kit keeps one folder per feature, which drifts from the code.
2. **It fits existing repositories.** OpenSpec needs no restructure. Specs grow as changes touch each capability.
3. **Ceremony matches the size.** Böckeler saw a small bug turn into 16 acceptance criteria, "like using a sledgehammer to crack a nut." Here a small change skips the spec step, and a spec change gets one proposal.
4. **It works across agents.** `openspec init` writes skills once to `.agents/skills/`, the same convention as `~/.agents/skills/`, and links each agent's folder to them.
5. **Rules go in config, not a fork.** `openspec/config.yaml` adds the project context and a rule per artifact: the task link, tests before code, and a verification group.
6. **The spec check is deterministic.** `openspec validate --all --strict` exits non-zero on a problem, so it runs in the hooks and in CI.
7. **No service.** OpenSpec needs no API key and no MCP server, and its files are Markdown in Git.

## Alternatives

- **BMAD Method.** It simulates an agile team, which is the most ceremony of the options, and comparisons call it overkill for one developer. Its epics and stories would duplicate the task board. Versions 6.7 to 6.12 renamed its core workflows, with shims that version 7 removes. That churn works against a setup done once.
- **GitHub Spec Kit.** It is stable and backed by GitHub, and its constitution is a good idea. But the constitution would be a second owner beside `AGENTS.md`, its specs are per feature, and its fixed pipeline is heavy for small changes.
- **Superpowers, GSD, and Compound Engineering.** These are process plugins, not spec stores. Their best steps are copied into the workflow and enforced by hooks. A prompt can be ignored. A hook cannot.
- **Kiro and Tessl.** These are bound to an IDE or a platform.
- **No framework.** A plain plan file per change would work, but it gives no living specs, no validation, and no shared skills across agents.

## Consequences

- Each machine installs the OpenSpec CLI at the pinned version. The session hook reports a missing or different version.
- OpenSpec moves fast. Version 1.14.1 shipped on October 5 and version 2.0.0 on November 11, and 2.0.0 removed the `/opsx:*` commands. 2.0.0 was one day old when this decision was made. The exact version is pinned in `PROJECT.json`, and an update gets its own decision record. Version 1.17.0 is the fallback. If the project stops, the Markdown specs remain, and so do the installed skills.
- One maintainer leads OpenSpec, and it has many open issues. This is the main risk.
- The Claude Code hooks protect only Claude Code sessions. Every agent still meets the Git hooks, CI, and the ruleset.

## Revisit when

- OpenSpec has no release for three months, or `validate` stops working in CI.
- Spec Kit keeps its specs current after a change.
- The workflow costs more than it saves on small projects. Check the size rule first.

## Sources

Read on 2026-11-12.

- [OpenSpec](https://github.com/Fission-AI/OpenSpec), its customization and command docs, and the v2.0.0 release. The CLI was checked locally: `init`, `context`, and `validate`.
- [GitHub Spec Kit](https://github.com/github/spec-kit), the v1.4.0 release, and [its history](https://github.github.com/spec-kit/history.html)
- [BMAD Method releases](https://github.com/bmad-code-org/BMAD-METHOD/releases)
- [Superpowers](https://github.com/obra/superpowers)
- Birgitta Böckeler, [Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html), 2025-10-15
- [Spec Kit vs OpenSpec vs BMAD vs Superpowers](https://specroot.io/notes/spec-kit-vs-openspec-vs-bmad/)
- [Spec-driven frameworks compared](https://developertoolkit.ai/en/ecosystem/frameworks/spec-driven-frameworks/)
- [OpenSpec vs Spec Kit vs BMAD](https://aicodingpatterns.com/en/patterns/openspec-vs-spec-kit-vs-bmad/)
- [BMAD vs Spec Kit vs OpenSpec](https://medium.com/@reenbit/bmad-vs-spec-kit-vs-openspec-choosing-your-spec-driven-ai-framework-in-2026-a6996b3ebb8d)
- [Spec-driven development benchmark 2026](https://uvik.net/blog/spec-driven-development-benchmark/)
- [Superpowers vs GSD vs Compound Engineering](https://theaiengineer.substack.com/p/superpowers-vs-gsd-vs-compound-engineering)
- [AGENTS.md under the Agentic AI Foundation](https://codex.danielvaughan.com/2026/04/07/agents-md-open-standard-cross-tool-portability/)
- [Claude Code hooks reference](https://code.claude.com/docs/en/hooks)
