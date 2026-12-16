# secret-scanning Specification

## Purpose
Keeps secrets, private data, and AI agent attribution out of every commit and out of the history, with one scanner and one rule file.

## Requirements

### Requirement: Staged changes are scanned
The `secrets` check SHALL fail when the staged changes hold a secret that a default gitleaks rule finds.

#### Scenario: Token in a staged file
- **WHEN** a staged file holds a GitHub personal access token
- **THEN** the check fails, and the commit hook stops the commit

### Requirement: The history is scanned
The `secrets` check SHALL fail when any commit that `HEAD` reaches holds a finding. It SHALL NOT scan other branches or stashes.

#### Scenario: Secret in an older commit
- **WHEN** an earlier commit added a secret and a later commit removed it
- **THEN** the check fails

### Requirement: Private data is found
The scan SHALL report an email address, an IP address, and a home directory path, unless an allowlist in `.gitleaks.toml` covers the value.

#### Scenario: Personal email address
- **WHEN** a file holds `person@gmail.com`
- **THEN** the scan reports it

#### Scenario: Example values
- **WHEN** a file holds `user@example.com`, `192.0.2.10`, or `/home/runner/`
- **THEN** the scan reports nothing

### Requirement: Agent attribution in files is found
The scan SHALL report a line in a file that credits an AI agent as an author or a tool of the work.

#### Scenario: Credit line in a README
- **WHEN** a README holds a line that says the project was generated with a named AI agent
- **THEN** the scan reports it

### Requirement: Rules come from the default branch
The check SHALL read `.gitleaks.toml` from the default branch of `origin` once that branch holds the file, and SHALL ignore inline allow marks.

#### Scenario: Branch widens an allowlist
- **WHEN** a branch adds an allowlist entry to `.gitleaks.toml` and stages a value that the entry would cover
- **THEN** the check fails on the branch

### Requirement: The secret scan is required
The quality runner SHALL fail when `PROJECT.json` lacks the `secrets` check.

#### Scenario: Project without a secret scan
- **WHEN** a project removes the `secrets` check from `PROJECT.json`
- **THEN** the quality runner fails before it runs any check

### Requirement: Task references in files are found
The `secrets` check SHALL fail when a tracked text file, its path, or the target of a tracked symbolic link holds a task ID of the board in `PROJECT.json`. It SHALL print a notice when `PROJECT.json` names no board key. It SHALL read the board key from the default branch of `origin` when that branch holds one.

#### Scenario: Task ID in a document
- **WHEN** the board key is `KEY` and a tracked document holds `KEY-12`
- **THEN** the check fails

#### Scenario: Task ID in a path
- **WHEN** the board key is `KEY` and a tracked file has the name `key-12-parser.md`
- **THEN** the check fails

#### Scenario: Other identifier
- **WHEN** the board key is `KEY` and a tracked document holds `SHA-256`
- **THEN** the check passes
