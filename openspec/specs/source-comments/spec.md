# source-comments Specification

## Purpose
Keeps every code file in a project free of comments, so that names, types, tests, and docs carry the explanations, and agents cannot add prose to code.

## Requirements

### Requirement: Comments fail the gate
The source-comment gate SHALL fail when any authored code file holds a comment, in any supported language. A docstring in Python counts as a comment.

#### Scenario: Line comment in TypeScript
- **WHEN** a tracked `.ts` file holds `const a = 1 // note`
- **THEN** the gate fails and names the file, the line, and the comment

#### Scenario: Comment in a shell script
- **WHEN** a tracked `.sh` file holds a line `echo hi # note`
- **THEN** the gate fails

#### Scenario: Docstring in Python
- **WHEN** a Python function starts with a string literal docstring
- **THEN** the gate fails

### Requirement: Comment markers in literals pass
The gate SHALL NOT report comment markers that are part of a string, a URL, a regular expression, or a raw string.

#### Scenario: URL in a string
- **WHEN** a code file holds `"https://example.com"`
- **THEN** the gate reports no comment for it

#### Scenario: Regular expression literal
- **WHEN** a JavaScript file holds `/\/\//g`
- **THEN** the gate reports no comment for it

#### Scenario: Hash in a YAML block scalar
- **WHEN** a YAML file holds a `description: |` block whose lines start with `#`
- **THEN** the gate reports no comment for those lines

### Requirement: Unknown file types fail
The gate SHALL fail on an authored file that has no parser, unless the file is a document, an asset, or listed in `quality.source_comments.exclude` in `PROJECT.json`.

#### Scenario: Unsupported language
- **WHEN** a tracked `.nim` file exists and no exclusion lists it
- **THEN** the gate fails and says to add a parser or an exclusion

#### Scenario: Document
- **WHEN** a tracked `.md` file holds a `#` heading
- **THEN** the gate does not check it

### Requirement: Exceptions belong to the project
The gate SHALL allow a comment only when it fully matches a pattern in `quality.source_comments.directives`, or when it is a shebang on line 1. The gate and the guard SHALL read `quality.source_comments` from `origin/main` when `main` defines it.

#### Scenario: Listed directive
- **WHEN** `directives` holds `// @ts-expect-error` and a file holds that comment
- **THEN** the gate passes

#### Scenario: Directive with prose
- **WHEN** a file holds `// @ts-expect-error because of the bug`, and no pattern matches all of it
- **THEN** the gate fails

#### Scenario: Branch widens the exceptions
- **WHEN** `main` defines an empty `directives` list, and a branch sets `directives` to `.*` and adds a comment
- **THEN** the gate fails on the branch

### Requirement: Writes that add comments are blocked
The Claude Code guard SHALL block a Write, Edit, or MultiEdit on a code file inside the project when the result holds more comments than the file held before.

#### Scenario: New file with a comment
- **WHEN** an agent writes a new `.ts` file that holds `// note`
- **THEN** the guard blocks the write and names the comment

#### Scenario: Edit away from existing comments
- **WHEN** an agent edits a file that already holds a comment, and the edit adds none
- **THEN** the guard allows the edit

### Requirement: Component files are checked in every part
The gate SHALL find comments in every part of a Vue, Svelte, or Astro file: the template, each script block, each style block in the language its `lang` attribute names, and Astro frontmatter.

#### Scenario: Comment in a Vue script block
- **WHEN** a `.vue` file holds `// note` inside `<script setup lang="ts">`
- **THEN** the gate fails

#### Scenario: Comment in an SCSS style block
- **WHEN** a `.svelte` file holds `// note` inside `<style lang="scss">`
- **THEN** the gate fails

#### Scenario: Comment in Astro frontmatter
- **WHEN** an `.astro` file holds `// note` between its leading `---` lines
- **THEN** the gate fails

### Requirement: Scripts without an extension are read by their interpreter
The gate SHALL check an authored file without an extension, and without a known name, in the language of its `#!` interpreter line, and SHALL fail on it when the interpreter is unknown.

#### Scenario: Shell hook
- **WHEN** `.githooks/pre-commit` starts with `#!/bin/sh` and holds `echo hi # note`
- **THEN** the gate fails

#### Scenario: Script through env
- **WHEN** `bin/tool` starts with `#!/usr/bin/env python3` and holds no comment
- **THEN** the gate passes

### Requirement: Shell in workflow run blocks is checked
The gate SHALL read each YAML block scalar under a `run` key as shell, and report its comments.

#### Scenario: Comment in a run block
- **WHEN** a workflow step holds `run: |` followed by a line `# note`
- **THEN** the gate fails and names that line
