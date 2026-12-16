# environments Specification

## Purpose
Gives each project a development and a production environment with the same code, where development may skip checks and production runs each check.

## Requirements

### Requirement: A missing environment means production
The environment module of each stack SHALL give production, with no shortcut, when `APP_ENV` is not set.

#### Scenario: No value
- **WHEN** the app starts without `APP_ENV`
- **THEN** the environment is production and `shortcuts` is false

### Requirement: Production refuses development shortcuts
The environment module SHALL fail when `APP_ENV` is `production` and `DEV_SHORTCUTS` has any value. An unknown `APP_ENV` value, and a `DEV_SHORTCUTS` value other than `true` or `false`, SHALL also fail.

#### Scenario: Shortcut setting in production
- **WHEN** the backend starts with `APP_ENV=production` and `DEV_SHORTCUTS=true`
- **THEN** the backend stops before it serves a request

#### Scenario: Unknown environment
- **WHEN** the app starts with `APP_ENV=prod`
- **THEN** the app stops with an error

### Requirement: Development turns the shortcuts on
The environment module SHALL set `shortcuts` to true when `APP_ENV` is `development`, unless `DEV_SHORTCUTS` is `false`.

#### Scenario: Development values
- **WHEN** the dev command of the stack loads `.env.development`
- **THEN** `shortcuts` is true

#### Scenario: Real check in development
- **WHEN** `APP_ENV` is `development` and `DEV_SHORTCUTS` is `false`
- **THEN** `shortcuts` is false
