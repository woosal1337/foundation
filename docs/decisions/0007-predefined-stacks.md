# 0007: One predefined stack for each kind of project

Date: 2026-11-14

Status: Accepted.

## Context

The user wants the code, the layout, and the architecture of all projects to agree. Decision 0005 gave each language its default tools, but each project still chose its framework and its toolchain. Two web repositories of the user already differed in their package manager, linter, and TypeScript version.

## Decision

1. Each kind of project has one stack. A backend uses Python with FastAPI and MongoDB. A web app uses Next.js with React. A mobile app uses Expo with React Native.
2. A stack lives in `stacks/<name>/`, with its checks, its CI steps, and its stack document. `python3 tools/new-project.py --stack <name>` applies it.
3. The stack document holds the tools, the scaffold steps, the layout, and the rules. It becomes `docs/stack.md` of the project.
4. An agent follows the stack of its project. A change of a tool or of the layout needs the approval of the user and a decision record.
5. The user chose three open points on 2026-11-14: Bun with ESLint and Prettier for web, ty for Python types, and MongoDB as the default database.

## Alternatives

- **Starter code for each stack in the template.** Next.js and Expo write hundreds of lines that change with each release. The official scaffolder with documented steps stays current.
- **npm, Biome, and TypeScript 7 for web.** One of the two web repositories uses them. Expo does not support TypeScript 7, so web and mobile would use different tools.
- **mypy for Python types.** It is stable, and ty was a beta release. The user chose ty, to keep all Python tools from Astral.
- **PostgreSQL as the default database.** It is the common default for FastAPI. The user chose MongoDB.

## Consequences

- The first branch of a project is its scaffold. The stack checks fail before that.
- A project of another kind still follows the steps "Before the first code" in the code standards.
- The versions in each stack document need a new check from time to time.
- The import rules of a stack are not checked by a tool yet.
