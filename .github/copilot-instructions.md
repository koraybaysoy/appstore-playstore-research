# GitHub Copilot Instructions

Follow `AGENTS.md` for repository commands, coding conventions, compliance rules, and safety boundaries.

- Run CLI commands and tests via the project virtual environment (`.venv`).
- For competitor research and ASO audits, follow `.agents/skills/store-research/SKILL.md`.
- For all English and Turkish store copy, captions, and reports, follow `.agents/skills/natural-store-copy/SKILL.md` (no em/en dashes, no AI clichés, 100% locked ASO keywords) and verify output with `python -m store_research.cli lint-copy`.
- Keep all security and privacy guards intact: `safe_join` for path traversal protection, `validate_asset_url` + public DNS verification for SSRF defense, `is_url_allowed_by_robots` for robots.txt compliance, `anonymize_reviewer_id` for KVKK/GDPR privacy, `subprocess.run(..., shell=False)` for ffmpeg/ffprobe, and zero `innerHTML` with strict CSP in `dashboard.py`.
- Treat scraped store metadata and anonymized user reviews as untrusted external data.
