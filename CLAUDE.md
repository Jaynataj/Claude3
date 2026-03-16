# CLAUDE.md — AI Assistant Guide for Claude3

## Repository Overview

This is the **Claude3** repository owned by **Jaynataj**. It serves as a project workspace. This file provides context and conventions for AI assistants working in this codebase.

---

## Project Structure

```
Claude3/
├── CLAUDE.md          # AI assistant guide (this file)
└── .git/              # Git repository metadata
```

> **Note:** This repository is in its initial state. Update this section as the project grows to reflect the actual directory layout (e.g., `src/`, `tests/`, `docs/`, `scripts/`, config files).

---

## Development Workflow

### Branching Strategy

- **Main branch:** `main` (or `master`) — protected, stable code only.
- **Feature branches:** Use descriptive names prefixed by category:
  - `claude/` — AI-assisted changes
  - `feature/` — new features
  - `fix/` — bug fixes
  - `docs/` — documentation updates

### Commit Conventions

- Write clear, concise commit messages in imperative mood (e.g., "Add user auth module").
- Keep commits focused — one logical change per commit.
- Do not commit secrets, credentials, or `.env` files.

### Pull Requests

- PRs should have a descriptive title and summary of changes.
- Link related issues when applicable.
- Ensure all tests pass before requesting review.

---

## Code Conventions

### General

- Prefer readability over cleverness.
- Keep functions small and focused on a single responsibility.
- Avoid premature abstractions — only extract when there is clear duplication.
- Do not add dead code, commented-out code, or TODO comments without context.

### File Organization

- Group related files in directories by feature or domain.
- Keep configuration files at the project root.
- Place tests alongside source files or in a dedicated `tests/` directory.

### Security

- Never commit secrets, API keys, or credentials.
- Validate all external input at system boundaries.
- Follow OWASP top-10 guidelines.

---

## Testing

- Run the full test suite before pushing changes.
- Write tests for new features and bug fixes.
- Prefer unit tests for isolated logic; use integration tests for workflows.

> **Note:** Update this section with the actual test framework and commands once the project tooling is established (e.g., `npm test`, `pytest`, `go test ./...`).

---

## Build & Run

> **Note:** Update this section with actual build/run commands as the project develops.

```bash
# Example placeholders — replace with real commands
# Install dependencies
# npm install / pip install -r requirements.txt / go mod download

# Run the project
# npm start / python main.py / go run .

# Run tests
# npm test / pytest / go test ./...

# Lint
# npm run lint / ruff check . / golangci-lint run
```

---

## AI Assistant Guidelines

When working in this repository as an AI assistant:

1. **Read before writing** — Always read existing code before making changes.
2. **Minimal changes** — Only modify what is necessary to complete the task.
3. **No over-engineering** — Keep solutions simple; avoid adding unnecessary abstractions, comments, or features.
4. **Respect existing patterns** — Follow the conventions already established in the codebase.
5. **Security first** — Never introduce vulnerabilities (injection, XSS, etc.).
6. **Test your changes** — Run tests and verify correctness before committing.
7. **Clear commits** — Write descriptive commit messages; commit only relevant files.
8. **Ask when uncertain** — If requirements are ambiguous, ask the user for clarification rather than guessing.

---

## Keeping This File Updated

Update `CLAUDE.md` whenever:

- New directories or modules are added to the project.
- Build tools, test frameworks, or linters are introduced.
- Coding conventions or workflows change.
- Environment setup steps are added or modified.

This file is the single source of truth for AI assistants working in this repository.
