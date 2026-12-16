# writing-standards Specification

## Purpose
Gives every project the same Markdown rules, checked by a tool, so that docs read alike across projects.

## Requirements

### Requirement: A Markdown check is required
The quality runner SHALL fail when `PROJECT.json` lacks a check with the ID `markdown`.

#### Scenario: Project without a Markdown check
- **WHEN** a project has no `markdown` check
- **THEN** the quality runner fails before it runs any check

### Requirement: Markdown follows the rules
The `markdown` check SHALL fail when an authored Markdown file breaks a rule of `.markdownlint-cli2.jsonc`.

#### Scenario: Skipped heading level
- **WHEN** a document goes from a `#` heading to a `###` heading
- **THEN** the check fails and names the file and the line
