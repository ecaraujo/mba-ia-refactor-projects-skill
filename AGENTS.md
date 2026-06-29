# AGENTS.md — Refactor Arch Skill for Codex

## Purpose
This repository contains a portable Codex skill named `refactor-arch`. Use it when the user asks for architecture audit, MVC refactoring, code smell detection, SOLID/MVC review, or the command-like prompt `/refactor-arch`.

## Skill location
Read and follow the skill instructions in:

`.codex/skills/refactor-arch/SKILL.md`

The supporting reference files are in:

`.codex/skills/refactor-arch/references/`

## Invocation
When the user asks to execute `/refactor-arch`, perform the three phases defined by the skill:

1. Project Analysis
2. Architecture Audit Report
3. MVC Refactoring and Validation

## Safety and change-control rules
- Never modify files during Phase 1 or Phase 2.
- At the end of Phase 2, stop and ask for explicit confirmation before changing any file.
- Only start Phase 3 after explicit approval.
- Before changing files, inspect the current project structure and identify the test/start commands.
- Preserve public API behavior, route paths, HTTP status contracts, request/response shapes, and environment variable names unless the user explicitly approves a breaking change.
- Prefer small, reviewable changes over large rewrites.
- After refactoring, run the detected validation commands and report exact commands, results, and remaining risks.

## Expected deliverables
- Audit report saved under `reports/`.
- Refactored MVC structure.
- Validation evidence with boot/test/API checks.
- README update when requested by the user or by the challenge requirements.
