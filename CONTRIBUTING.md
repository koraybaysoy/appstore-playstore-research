# Contributing

Pull requests and issue reports are welcome.

## Local Development

1. Fork and clone the repository.
2. Run `./setup.ps1` (Windows) or `bash ./setup.sh` (macOS/Linux).
3. Run tests before opening a PR:
   ```bash
   pytest -v
   ```

## Guidelines

- Keep `safe_join` path guards, `validate_asset_url` domain allow-lists, and `shell=False` subprocess calls intact.
- Keep `dashboard.js` free of `innerHTML` / `document.write` and maintain the strict CSP header in `dashboard.html`.
- If you update `.agents/skills/`, mirror the same change in `.claude/skills/` so Claude Code, Codex, Antigravity, Cursor, and Copilot stay in sync.
- Run `lint-copy` when editing English or Turkish documentation or store copy templates.
