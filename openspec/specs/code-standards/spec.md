# code-standards Specification

## Purpose
Gives every project the same minimum of code checks and one structure for commit subjects and branch names.

## Requirements

### Requirement: An unused-code check is required
The quality runner SHALL fail when `PROJECT.json` lacks a check with the ID `unused`.

#### Scenario: Project without an unused-code check
- **WHEN** a project has no `unused` check
- **THEN** the quality runner fails before it runs any check

### Requirement: Commit subjects follow one format
The `commits` check SHALL fail when the subject of a commit is longer than 72 characters, starts with neither a capital letter nor a digit, ends with a period, or is followed by a line that is not empty.

#### Scenario: Lowercase subject
- **WHEN** a commit has the subject `add the parser`
- **THEN** the check fails

#### Scenario: Subject with a body
- **WHEN** a commit has the subject `Add the parser`, an empty line, and a body
- **THEN** the check passes

### Requirement: Branch names follow one format
In the project's own clone, the `commit-msg` hook SHALL reject a commit on a branch whose name is not one of `feat-`, `fix-`, `docs-`, `chore-`, `refactor-`, or `test-` with a slug. It SHALL also reject a branch name that holds a task ID of the board in `PROJECT.json`.

#### Scenario: Free branch name
- **WHEN** a commit is made on the branch `Feature_Parser`
- **THEN** the hook rejects the commit

#### Scenario: Task ID in a branch name
- **WHEN** the board key is `KEY` and a commit is made on the branch `fix-key-12-parser`
- **THEN** the hook rejects the commit

#### Scenario: Kind and slug
- **WHEN** a commit is made on the branch `feat-add-parser`
- **THEN** the hook accepts the branch name

### Requirement: The default branch takes only the first commit
In the project's own clone, the `commit-msg` hook SHALL reject a commit on the default branch when the branch already has a commit.

#### Scenario: Second commit on main
- **WHEN** `main` has one commit and a commit is made on `main`
- **THEN** the hook rejects the commit
