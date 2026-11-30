# Skills
Skills are folders in `agent_home/skills/<name>/SKILL.md` (YAML front matter `name`, `description` + markdown).
deepagents lists only names/descriptions in the prompt and the agent reads a file when relevant
(progressive disclosure -> few tokens). Included: `browser-scrape`, `site-login`, `data-extraction`.
Add a skill for a tricky site (e.g. `unity-portal/SKILL.md`) with its login steps and selectors-by-name;
no code changes needed. Keep each under ~60 lines.
