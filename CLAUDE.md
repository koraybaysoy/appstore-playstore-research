# CLAUDE.md

Claude Code project instructions. Follow `AGENTS.md` as the primary reference for commands and security boundaries.

## Claude Code Workflow
1. Project skills are installed under `.claude/skills/` (`store-research` and `natural-store-copy`). Read them before running market research or drafting store listings.
2. Run Python commands using `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python` (macOS/Linux).
3. After running `research`, visually open and inspect each competitor's `assets/icon/`, `assets/feature_graphic/`, `assets/screenshots_sheet.png`, and `assets/video_frames/*_storyboard.png` using your image-reading tool before filling in `report.md` and `GENEL_RAPOR.md`.
4. Before finalizing any English or Turkish store copy (Title, Subtitle, Short Description, Full Description, Screenshot Captions, Video Script), verify it with `store_research.cli lint-copy` (or the `lint_store_copy` MCP tool) so there are zero em dashes, zero AI clichés, and 100% locked ASO keyword retention.
5. If the user provides a path to their own app/game project, inspect that project's README and source structure first to ground the competitor search, keyword pool, and optimization brief in real product mechanics.
