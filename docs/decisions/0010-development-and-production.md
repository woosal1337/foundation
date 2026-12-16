# 0010: Two environments with one switch for shortcuts

Date: 2026-11-20

Status: Accepted.

## Context

The owner wants each project to have two environments: development and production. In development, a user skips the one-time code, the sign-in, and other checks. In production, the same code runs each check. Before this decision, the template had no rule for environments, and each project chose its own variables. A shortcut that reaches production opens each account, so the design must fail closed.

## Decision

1. Two variables decide the environment: `APP_ENV` (`development` or `production`) and `DEV_SHORTCUTS` (`true` or `false`). A mobile app reads them with the prefix `EXPO_PUBLIC_`.
2. A missing `APP_ENV` means production. An unknown value stops the app. Production refuses `DEV_SHORTCUTS` with any value.
3. In development, shortcuts are on unless `DEV_SHORTCUTS=false`, so a developer can try the real check.
4. One module of each stack reads the values, and each check asks its `shortcuts` value. The new-project command copies the module and its tests from `stacks/<name>/files/`.
5. The server decides each check. A client shortcut only changes the screen.
6. `.env.development` holds the development values and goes into Git. Production values and secrets stay on the deployment platform.

## Alternatives

- **`NODE_ENV` as the switch.** `next build` always sets `NODE_ENV=production`, and Expo sets it for each command. A development server for testers then cannot have shortcuts.
- **Development as the default.** A deployment that forgets the variable then skips each check in production. OWASP lists default credentials and active debug code as weaknesses.
- **One variable only.** A developer then cannot try the real check without a switch to production values.
- **A third environment, such as staging.** The owner asked for two. A development deployment covers the testers. EAS has a `preview` environment, and the template does not use it.
- **Code blocks in the stack documents instead of files.** The module guards security and must be the same in each project. A copied file with its tests is the same in each project, and the tests prove it.
- **A `.env.production` file in Git.** Production values include secrets, and the Twelve-Factor App keeps config in the environment of each deployment.

## Consequences

- Each project of a predefined stack starts with the environment module, its tests, and `.env.development`.
- A project without a predefined stack follows `docs/environments.md` and writes its own module.
- The mobile scaffold deletes `src/config/`, so the stack document restores it after the reset.
- The web server answers each request with an error when production has `DEV_SHORTCUTS`. It does not exit.
- Bun loads `.env.development` on its own, so the web and mobile stacks hold `bunfig.toml` with `env = false`.
- Next.js and Expo load `.env.local` also for a production build, so the rules allow only `.env.development.local` for personal values.

## Sources

Read on 2026-11-20.

- [The Twelve-Factor App: Config](https://12factor.net/config)
- [OWASP Top 10 2025, A07 Authentication Failures](https://top10.owasp.org/2025/A07_2025-Authentication_Failures)
- [OWASP Top 10 2025, A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration)
- [Next.js: Environment variables](https://nextjs.org/docs/app/guides/environment-variables)
- [Expo: Environment variables](https://docs.expo.dev/guides/environment-variables/)
- [EAS: Environment variables](https://docs.expo.dev/eas/environment-variables/)
- [FastAPI: Settings and environment variables](https://fastapi.tiangolo.com/advanced/settings/)
- [uv: Configuration files](https://docs.astral.sh/uv/concepts/configuration-files/)
