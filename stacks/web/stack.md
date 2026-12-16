# Stack: web

This project is a web app with Next.js and React. The foundation template defines this stack, and every web app uses it.
Follow this document for all new code. Do not replace a tool, add a second tool for the same job, or change the layout without the approval of the user. Record an approved change in `docs/decisions/`.

The versions were read on 2026-11-14 from a scaffold that passed every check. Check the current stable versions before the scaffold, and update this document with the versions that you install.

## Tools

| Part | Choice |
| --- | --- |
| Framework | Next.js 16.4, with the App Router |
| Library | React 19.3 |
| Language | TypeScript 6.0 |
| Styles | Tailwind CSS 4 |
| Components | shadcn/ui on Base UI, added with the first component |
| Validation | zod, with the environment module |
| Runtime and packages | Bun 1.4 on Node.js 24, with `bun.lock` |
| Lint | ESLint 9 with `eslint-config-next` |
| Format | Prettier 3 |
| Unused code | knip 6 |
| Tests | `bun test` |

Keep TypeScript at 6.0. typescript-eslint does not support TypeScript 7.

## Scaffold

Do these steps once, on a branch.

1. Create the scaffold in a temporary folder with the name of the project, because the scaffolder writes that name into `package.json`: `bun create next-app@latest "$TMPDIR/{name}" --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --use-bun --yes`
2. Copy it into the project: `rsync -a --exclude .git --exclude README.md --exclude AGENTS.md --exclude .gitignore "$TMPDIR/{name}/" ./`
3. Add the lines of the scaffold's `.gitignore` to the project's `.gitignore`, without the comment lines and without the `.env*` line. The project already ignores the environment files, and it keeps `.env.example`.
4. Add the block of the scaffold's `AGENTS.md` to the end of the project's `AGENTS.md`. `next dev` adds it again when it is missing.
5. Add the tools: `bun add -d prettier knip @types/bun typescript@~6.0`, then `bun add zod`
6. Set the `scripts` of `package.json`, `types` in `tsconfig.json`, `.prettierignore`, and `knip.json`, as shown below.
7. Remove the comments from `eslint.config.mjs` and `next.config.ts`.
8. Keep the files that the new-project command wrote: `src/lib/environment.ts`, its test, `src/instrumentation.ts`, `bunfig.toml`, and `.env.development`. Then write the first module with its test.
9. Run `bun run format`, then `python3 tools/quality.py check`, then `bun run build`.

```json
{
  "dev": "next dev",
  "build": "next build",
  "start": "next start",
  "format": "prettier --write .",
  "format:check": "prettier --check .",
  "lint": "eslint --max-warnings 0",
  "typecheck": "next typegen && tsc --noEmit",
  "check:unused": "knip"
}
```

TypeScript 6 loads no `@types` package by default. Add this line to `compilerOptions` in `tsconfig.json`:

```json
"types": ["bun", "node"]
```

`.prettierignore` keeps Prettier away from the files that the foundation owns:

```text
*.md
.agents/
.claude/
.github/
openspec/
tools/
PROJECT.json
.markdownlint-cli2.jsonc
.pre-commit-config.yaml
```

`knip.json`:

```json
{
  "$schema": "https://unpkg.com/knip@6/schema.json",
  "entry": [
    "src/**/*.test.ts"
  ],
  "project": [
    "src/**/*.{ts,tsx,css}"
  ]
}
```

## Layout

```text
src/
  app/          routes, layouts, and route handlers
  components/   shared components, with ui/ for shadcn/ui
  lib/          server code and pure logic, with environment.ts
  instrumentation.ts   reads the environment when the server starts
```

A test file sits next to its module, with the suffix `.test.ts`.

## Rules

- A component is a Server Component by default. Add `"use client"` only for a component that needs state or browser events.
- Keep database access and secrets in `src/lib/`, behind the `server-only` import. A page or a route handler calls these modules.
- Put pure logic in small modules without I/O, so that `bun test` checks it without a server.
- Validate each environment value and each input with zod at the boundary. Add a new environment value to `src/lib/environment.ts`.
- Ask `environment.shortcuts` in server code at each check that development skips. Compare `APP_ENV` nowhere else. [The environment rules](environments.md) list the shortcuts.
- Read the matching guide in `node_modules/next/dist/docs/` before you use a Next.js API.
- Add a dependency only for a concrete need. knip rejects an unused one.

## Environments

`src/lib/environment.ts` reads `APP_ENV` and `DEV_SHORTCUTS`. A missing `APP_ENV` means production. `src/instrumentation.ts` reads the module when the server starts, so production with `DEV_SHORTCUTS` answers each request with an error.

`next dev` loads `.env.development`. `next build` and `next start` do not load it. `bunfig.toml` stops Bun from loading it on its own. A variable of the shell or of the host wins over the file. Keep a development secret in `.env.development.local`, which Git ignores. Do not create `.env.local`, because `next build` loads it. Set the production values in the production environment of the host.

Read `environment` in server code that runs for each request: a route handler, a server action, or a page after `await connection()`. A static page gets the value of the `next build` process. A client component gets no value, so it sees production and no shortcut. A `NEXT_PUBLIC_` value is fixed when `next build` runs.

## Checks

| ID | Command |
| --- | --- |
| `format` | `bun run format:check` |
| `lint` | `bun run lint` |
| `types` | `bun run typecheck` |
| `unused` | `bun run check:unused` |
| `test` | `bun test` |

The `tools-` checks cover the foundation tools in `tools/`. `bun run build` is a product check: run it before a pull request.

## Run

```bash
bun run dev
```
