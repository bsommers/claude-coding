# Public interfaces
CON-001 CLI success exits zero. Errors exit nonzero. Configuration uses TOML and records use UTF-8 JSON.
CON-002 Runner accepts full UTF-8 file replacements only for explicitly selected files. The API engine has no model shell. The Claude Code engine may run only the verify command, and only outside proposal mode.
CON-003 Skills are SKILL.md files with name and description frontmatter. Subagents declare name, description, tools and model.
