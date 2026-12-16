# 0006: One writing style and a kit for public repositories

Date: 2026-11-13

Status: Accepted.

## Context

The user wants one structure for pull requests, public repositories, Markdown, and READMEs. The template had no writing rules and no Markdown check, and a new project started with a README of three lines. My Tesla, a public repository of the user, already held a full set of community files in the user's own style.

## Decision

1. `docs/writing.md` holds the rules for language, Markdown, the README, the docs, the changelog, commits, and pull requests.
2. markdownlint-cli2 checks every authored Markdown file, as the required `markdown` check.
3. `templates/README.md` is the README skeleton of each new project.
4. `templates/public/` holds the community files of a public repository, generalized from My Tesla. The new-project command adds them with `--public`.
5. `docs/publishing.md` is the checklist for a repository that becomes public. It also gives the steps to merge a contributor's pull request: the maintainer rebases it, becomes the committer, and signs it.

## Alternatives

- **Community files in every project.** A private project would carry files that nobody reads.
- **Prettier for Markdown.** It formats, but it does not check structure. markdownlint-cli2 does both for the rules that matter here.
- **GitHub's merge buttons for contributions.** Each one makes GitHub the committer, which decision 0003 rules out.
- **A full copy of the Contributor Covenant.** The short summary with a link, as in My Tesla, says the same in the user's style.

## Consequences

- A document that breaks a Markdown rule fails the commit.
- A README with raw HTML other than a centered header needs a change to `.markdownlint-cli2.jsonc`.
- A project that becomes public later copies the community files from the template by hand.
- The user chooses a license for each public project.
