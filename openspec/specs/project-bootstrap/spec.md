# project-bootstrap Specification

## Purpose
Starts each new project from the template with a history that holds only the owner's own first commit, and without the template's own records.

## Requirements

### Requirement: A new project starts with the owner's commit
The new-project command SHALL create the project directory with one commit, made with the Git identity of the person who runs it, so that the project passes the `commits` check from its first commit.

#### Scenario: First commit
- **WHEN** the owner runs the command for a new directory
- **THEN** the directory is a Git repository on `main` with one commit, and the `commits` check passes in it

#### Scenario: Existing directory
- **WHEN** the target directory already holds files
- **THEN** the command refuses and changes nothing

### Requirement: Template records stay in the template
The command SHALL leave out the template's own decision records, specs, archived changes, license, and the command itself, and SHALL set the project name and remote in `PROJECT.json`.

#### Scenario: Clean project
- **WHEN** the command creates the project `shop`
- **THEN** `openspec/specs/` and `openspec/changes/archive/` hold no spec or change, `docs/decisions/` holds no record, `tools/new-project.py` and `LICENSE` are absent, and `PROJECT.json` names `shop`

### Requirement: A new project starts with the README skeleton
The new-project command SHALL write the README of the project from `templates/README.md`, with the project name as its title, and SHALL leave the `templates` folder out of the project.

#### Scenario: README of a new project
- **WHEN** the command creates the project `shop`
- **THEN** `README.md` starts with `# shop` and holds the sections of the skeleton, and no `templates` folder exists

### Requirement: A public project starts with the community files
With the `--public` option, the command SHALL add the files of `templates/public/` to the project, point their links at the project, and set the visibility in `PROJECT.json` to public.

#### Scenario: Public project
- **WHEN** the command creates the project `shop` with `--public`
- **THEN** `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, and the issue forms exist, and the security link names `shop`

#### Scenario: Private project
- **WHEN** the command creates a project without `--public`
- **THEN** none of the community files exists

### Requirement: A project can start with a predefined stack
With the `--stack` option, the new-project command SHALL set the stack, the commands, and the checks of that stack in `PROJECT.json`, add the CI steps of the stack to the workflow, and write `docs/stack.md` with the names of the project.

#### Scenario: Backend project
- **WHEN** the command creates the project `shop` with `--stack backend`
- **THEN** `PROJECT.json` holds the `format`, `lint`, `types`, `unused`, and `test` checks of the backend stack, and `docs/stack.md` names the package `shop`

#### Scenario: Unknown stack
- **WHEN** the command gets a stack name that does not exist
- **THEN** it refuses, names the stacks that exist, and leaves no directory

### Requirement: The foundation tools stay checked
With a stack, the command SHALL keep the checks of the foundation tools under IDs that start with `tools-`.

#### Scenario: Tool checks of a web project
- **WHEN** the command creates a project with `--stack web`
- **THEN** `PROJECT.json` holds `tools-format`, `tools-lint`, `tools-types`, `tools-unused`, and `tools-test`

### Requirement: A stack project starts with its environment files
With the `--stack` option, the new-project command SHALL copy the files of the stack from `stacks/<name>/files/` into the project, with the project name and the package name filled in, in the file names and in the contents.

#### Scenario: Backend project
- **WHEN** the owner creates the project `shop` with `--stack backend`
- **THEN** the project has `src/shop/core/settings.py`, `tests/test_settings.py`, and `.env.development`

#### Scenario: Mobile project
- **WHEN** the owner creates a project with `--stack mobile`
- **THEN** the project has `src/config/environment.ts` and an `eas.json` with the profiles `development` and `production`
