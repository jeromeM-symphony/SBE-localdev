# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

The project guidance is shared with other AI agents and lives in `AGENTS.md`. Keep it there, so there is a single source of truth:

@AGENTS.md

## Claude-specific notes

- When you change the repository layout or the compose stack, update `AGENTS.md`, not this file.
- `docker compose` commands must run from `infrastructure/`. The Bash tool's working directory may be the repo root, so use `docker compose -f infrastructure/docker-compose.yaml …` or `cd infrastructure && …`.
- Ask before running anything that deletes local data: `docker compose down -v`, `docker compose rm -v`, or removing volumes.
