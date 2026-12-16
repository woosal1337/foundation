# 0004: No AI agents and no secrets in a repository

Date: 2026-11-13

Status: Accepted. It replaces the identity rule of decision 0003.

## Context

Decision 0003 let only the owner be the author and the committer of a commit. The user then clarified the purpose: AI agents spoil the history and the readability of a repository, so no agent may be named anywhere. Human contributors are welcome as authors and co-authors.

The user also asked that nothing personal, private, or security-sensitive can be committed or pushed. The template had no check for that. The dotfiles repository already used gitleaks with rules for email addresses and IP addresses.

## Decision

1. No AI agent is named anywhere: not as author, committer, or co-author, not in a commit message, and not in a file. The commit check recognizes agents by name, model name, bot account, and email address. A gitleaks rule finds agent credits in files.
2. The owner stays the committer of every commit and signs it. A human may be the author or a co-author. The owner rebases a contributor's commits, which makes the owner their committer.
3. A contributor's clone and a pull request from a fork are checked in contribution mode: for agents only.
4. gitleaks scans the staged changes and the history, as the required `secrets` check. The check reads its rule file from the default branch, so a branch cannot loosen its own rules. `.gitleaks.toml` adds rules for email addresses, IP addresses, and home directory paths.
5. Only the user adds an allowlist entry.

## Alternatives

- **Keep the owner as the only author.** This rejects every outside contribution, or rewrites other people's authorship.
- **A list of allowed human authors.** It is safer than recognizing agents, but each new contributor would need a change on `main` before their pull request could pass.
- **TruffleHog or detect-secrets.** gitleaks is the most used scanner, the user already runs it, and its rule file also carries the privacy rules. detect-secrets had no release since 2024.
- **A scanner of our own for private data.** gitleaks already scans diffs and history with custom rules.

## Consequences

- An agent with a new name and address passes until the list in `tools/check-commits.py` learns it.
- Fixtures must use `example.com` addresses and the documentation IP ranges.
- Each machine and CI need gitleaks. gitleaks takes security patches only, and Betterleaks is its successor with the same rule file.
- No rule finds a private name or a hostname. Review stays necessary.
