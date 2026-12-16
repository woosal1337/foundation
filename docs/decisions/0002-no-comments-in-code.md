# 0002: No comments in code

Date: 2026-11-12

Status: Accepted.

## Context

The user wants a strict rule: no comments in the code files of any project. Foundation version 1 already banned prose comments, and it required a parser for each language. But it shipped parsers only for Python and JSON. The template's checker skipped every other file type, so a TypeScript, Rust, Swift, shell, or YAML comment passed the gate.

## Decision

1. Code files hold no comments of any kind, in any language. `AGENTS.md` states the rule in the shared `foundation` block.
2. One checker with no dependencies, `tools/check-source-comments.py`, finds comments with a lexer per language family. Python keeps `tokenize` and `ast`.
3. The check is strict. A file is a document, an asset, an exclusion, or code. A file of any other type fails.
4. `quality.source_comments` in `PROJECT.json` holds the only exceptions: full-match directive patterns and exclusion globs. Only the user adds an entry.
5. The Claude Code guard blocks each write that adds a comment. The Stop hook, the Git hook, and CI run the full check.

## Alternatives

- **A native parser per language**, such as the TypeScript compiler, `syn` for Rust, and SwiftSyntax. These are exact, but each project would need every toolchain. A project may still swap one in as its `source-comments` argv.
- **Lint rules per language**, such as ESLint `no-inline-comments` or Ruff `ERA001`. No common linter bans every comment, and the rules differ by stack.
- **Text search for `//` and `#`.** This flags URLs, strings, and regular expressions. Version 1 already rejected it.
- **A gate at commit time only.** The agent would learn about a comment late, after more code depended on it. The guard rejects it at the write.

## Consequences

- A scaffolder's generated comments must be removed, or the file excluded, before the first commit.
- Tool directives such as `// @ts-expect-error` need a user-approved pattern.
- An existing repository with comments fails the check when it adopts the template. The guard still lets agents edit those files, as long as an edit adds no comment.
- The lexer has known limits, listed in `docs/quality.md`. In rare syntax it can flag text that is not a comment, which blocks the commit. It can also miss a comment, for example inside a template literal nested in another one, so review still matters.
