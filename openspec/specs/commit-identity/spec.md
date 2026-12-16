# commit-identity Specification

## Purpose
Keeps every AI agent out of a project's commits and history, with the owner as the committer who signs each commit, and with commits that reach main only by fast-forward.

## Requirements

### Requirement: New commits are checked before they exist
The `commit-msg` hook SHALL reject a commit whose message names an AI agent, whose author is an AI agent, whose committer is not the owner, or that will not be signed. In a contributor's clone it SHALL check only for AI agents.

#### Scenario: Signing turned off
- **WHEN** `commit.gpgsign` is not true and a commit is made in the owner's clone
- **THEN** the hook rejects the commit

### Requirement: Signatures are verified where possible
The check SHALL fail on a commit without a good signature when the machine can verify signatures, and SHALL say when it cannot.

#### Scenario: Unsigned commit on a verifying machine
- **WHEN** an allowed signers file is configured and a commit is unsigned
- **THEN** the check fails

### Requirement: Main moves only by fast-forward
The merge command SHALL fast-forward `main` to the reviewed branch and push it. It SHALL refuse a dirty tree, a branch other than `main`, a merge that is not a fast-forward, and a history that fails the check.

#### Scenario: Diverged branch
- **WHEN** the branch does not contain the tip of `main`
- **THEN** the merge refuses and changes nothing

### Requirement: Agents cannot use GitHub's merge
The Claude Code guard SHALL block `gh pr merge`, the pull request merge API, and any commit, tag, or pull request command that carries attribution text.

#### Scenario: Merge button
- **WHEN** an agent runs `gh pr merge 3 --squash`
- **THEN** the guard blocks it and names the merge command

### Requirement: The owner is the committer
The `commits` check SHALL fail when the committer of a checked commit is not the owner named in `PROJECT.json` on the default branch, by name and email.

#### Scenario: GitHub as committer
- **WHEN** a commit has the committer `GitHub <noreply@github.com>`
- **THEN** the check fails

#### Scenario: Contributor as author
- **WHEN** a commit has a human contributor as author and the owner as committer
- **THEN** the check passes

### Requirement: No AI agent is an author or a committer
The check SHALL fail when the author or the committer of a commit is an AI agent, by its name or its email address.

#### Scenario: Agent as author
- **WHEN** a commit has the author `Claude <noreply@anthropic.com>` and the owner as committer
- **THEN** the check fails

### Requirement: Contributions are judged before the owner takes them over
In a clone whose `origin` is not the project's repository, and in a pull request from a fork, the check SHALL skip the committer, signature, and merge commit rules, and SHALL still reject each AI agent.

#### Scenario: Pull request from a fork
- **WHEN** a pull request from a fork holds a commit that a human contributor authored and committed
- **THEN** the check passes

#### Scenario: Agent in a fork
- **WHEN** a pull request from a fork holds a commit with an AI agent as co-author
- **THEN** the check fails

### Requirement: No agent attribution in messages
The check SHALL fail when a commit message names an AI agent: in a `Co-authored-by` or other trailer, in a line that credits an agent for the work, with a robot emoji, or with an agent's email address. A trailer that names a person SHALL pass.

#### Scenario: Co-author trailer
- **WHEN** a message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- **THEN** the check fails

#### Scenario: Human co-author
- **WHEN** a message ends with `Co-authored-by: Sam Lee <sam@example.com>`
- **THEN** the check passes

#### Scenario: Issue reference
- **WHEN** a message ends with `Refs: #317`
- **THEN** the check passes

### Requirement: No task reference in new commits
The `commits` check and the `commit-msg` hook SHALL reject a commit message that holds a line that starts with `Task:`, or a task ID of the board in `PROJECT.json`. The check SHALL NOT judge a commit that the default branch of `origin` already holds. The `commits` check SHALL also fail when the name of the current branch, or of the pull request branch in CI, holds a task ID.

#### Scenario: Task line
- **WHEN** a new commit message holds the line `Task: 12`
- **THEN** the check fails

#### Scenario: Task ID of the board
- **WHEN** the board key is `KEY` and a new commit message holds `KEY-12`
- **THEN** the check fails

#### Scenario: Other identifier
- **WHEN** the board key is `KEY` and a new commit message holds `SHA-256`
- **THEN** the check passes

#### Scenario: Renamed branch
- **WHEN** the board key is `KEY` and the current branch has the name `fix-key-12`
- **THEN** the check fails

#### Scenario: Commit on the default branch
- **WHEN** the default branch of `origin` holds a commit with a `Task:` line
- **THEN** the check passes

### Requirement: Agents cannot publish a task reference
The Claude Code guard SHALL block a command that writes a task reference into a commit, a branch name, a tag, a pull request, an issue, or a release.

#### Scenario: Pull request body
- **WHEN** an agent runs `gh pr create` with a body that holds the line `Task: 12`
- **THEN** the guard blocks the command
