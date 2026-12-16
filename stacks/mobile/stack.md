# Stack: mobile

This project is a mobile app with Expo and React Native. The foundation template defines this stack, and every mobile app uses it.
Follow this document for all new code. Do not replace a tool, add a second tool for the same job, or change the layout without the approval of the user. Record an approved change in `docs/decisions/`.

The versions were read on 2026-11-14 from a scaffold that passed every check. Check the current stable versions before the scaffold, and update this document with the versions that you install.

## Tools

| Part | Choice |
| --- | --- |
| Framework | Expo SDK 58, with Expo Router |
| Runtime | React Native 0.88, with React 19.3 |
| Language | TypeScript 6.0 |
| Validation | zod, with the environment module |
| Packages | Bun 1.4, with `bun.lock` |
| Lint | ESLint 9 with `eslint-config-expo` |
| Format | Prettier 3 |
| Unused code | knip 6 |
| Tests | `bun test` |

Keep ESLint at version 9. `eslint-config-expo` fails with ESLint 10.

## Scaffold

Do these steps once, on a branch.

1. Create the scaffold in a temporary folder with the name of the project, because the scaffolder writes that name into `package.json` and `app.json`: `bun create expo-app@latest "$TMPDIR/{name}" --template default`
2. Copy it into the project: `rsync -a --exclude .git --exclude README.md --exclude AGENTS.md --exclude .gitignore --exclude .claude --exclude LICENSE --exclude .vscode "$TMPDIR/{name}/" ./`
3. Add the lines of the scaffold's `.gitignore` to the project's `.gitignore`, without the comment lines.
4. Remove the example screens: `echo n | bun run reset-project`. Then delete the `scripts/` folder. The reset also deletes `src/config/`, so restore it: `git restore src/config`. Then add `import "@/config/environment";` as the first line of `src/app/_layout.tsx`, so that the app checks the values when it starts.
5. Add the tools: `bunx expo install eslint eslint-config-expo -- -d`, then `bun add -d eslint@^9 prettier knip @types/bun typescript@~6.0`, then `bun add zod`
6. Set the `scripts` of `package.json`, `types` in `tsconfig.json`, `eslint.config.js`, `.prettierignore`, and `knip.json`, as shown below.
7. Run `bun run check:unused`. Remove each package that it reports, with `bun remove`.
8. Keep the files that the new-project command wrote: `src/config/environment.ts`, its test, `eas.json`, `bunfig.toml`, and `.env.development`. Then write the first feature with its test.
9. Run `bun run format`, then `python3 tools/quality.py check`, then `bunx expo-doctor`.

```json
{
  "start": "expo start",
  "android": "expo start --android",
  "ios": "expo start --ios",
  "format": "prettier --write .",
  "format:check": "prettier --check .",
  "lint": "eslint . --max-warnings 0",
  "typecheck": "tsc --noEmit",
  "check:unused": "knip"
}
```

TypeScript 6 loads no `@types` package by default. Add this line to `compilerOptions` in `tsconfig.json`:

```json
"types": ["bun", "react-native"]
```

`eslint.config.js`:

```js
const { defineConfig } = require("eslint/config");
const expoConfig = require("eslint-config-expo/flat");

module.exports = defineConfig([
  expoConfig,
  { ignores: ["dist/*", ".expo/*", "tools/*"] },
]);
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
    "src/app/**/*.{ts,tsx}",
    "src/**/*.test.ts"
  ],
  "project": [
    "src/**/*.{ts,tsx}"
  ],
  "expo": {
    "entry": [
      "src/app/**/*.{ts,tsx}"
    ],
    "config": [
      "app.json"
    ]
  },
  "ignoreDependencies": [
    "expo-updates"
  ]
}
```

## Layout

```text
src/
  app/          screens and layouts only
  features/     one folder for each feature, with its logic and its tests
  components/   shared components
  services/     API clients
  models/       zod schemas of the API
  theme/        colors, spacing, and type
  config/       the environment values
```

A test file sits next to its module, with the suffix `.test.ts`. Create a folder with its first file.

## Rules

- `src/app/` holds screens and layouts only. A screen calls a feature.
- Put the logic of a feature in pure modules, so that `bun test` checks it without a device.
- Call the API only from `src/services/`. Validate each response with a zod schema.
- Read each environment value through `src/config/environment.ts`. Ask `environment.shortcuts` at each screen that development changes. The server decides each check. [The environment rules](environments.md) list the shortcuts.
- Store a token or another secret with `expo-secure-store`. Never store it in plain storage.
- Install a native package with `bunx expo install`, so that its version fits the SDK.
- Expo changes with each SDK. Read the major version of `expo` in `package.json`, then read [the documents of that version](https://docs.expo.dev/versions/latest/) before you use an Expo API.

## Environments

`src/config/environment.ts` reads `EXPO_PUBLIC_APP_ENV` and `EXPO_PUBLIC_DEV_SHORTCUTS`. A missing value means production. Expo puts a value into the app only through the exact form `process.env.EXPO_PUBLIC_NAME`, so do not read `process.env` in another way.

`src/app/_layout.tsx` imports the module, so a wrong value stops the app at start. `expo start` loads `.env.development`. A production export or build does not load it. `bunfig.toml` stops Bun from loading it on its own. Keep a development value of your own in `.env.development.local`. Do not create `.env.local`, because a production build loads it. `eas.json` has two build profiles: `development` builds the app for testers with the development values, and `production` builds the store app. Put the production values in the EAS production environment.

An `EXPO_PUBLIC_` value is visible in the app bundle. Never put a secret in it. Point the development app at the development backend, and the production app at the production backend.

## Checks

| ID | Command |
| --- | --- |
| `format` | `bun run format:check` |
| `lint` | `bun run lint` |
| `types` | `bun run typecheck` |
| `unused` | `bun run check:unused` |
| `test` | `bun test` |

The `tools-` checks cover the foundation tools in `tools/`. `bunx expo-doctor` is a product check: run it before a pull request.

## Run

```bash
bun run start
```
