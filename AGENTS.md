# 2warden

Bitwarden Secrets Manager for coding agents. The agent works with references (`bws://<id>`). It never needs the secret values.

Read `README.md` for setup and commands. The agent skill is `skill/2warden/SKILL.md`.

## Rules

- Never ask the user to paste a secret into the chat.
- Never put a secret value in a command, file, commit, log, or message. References are safe to write.
- Do not run `2warden read` unless the user asks for that exact value.
- Do not print injected variables (`echo $KEY`, `env`, `printenv`).
- Never retry `create`. If it fails or times out, run `2warden find <key>` first.
- If a key is missing, say so and stop. Do not invent a value.

## Checks

`pnpm verify` must pass before work is done.
