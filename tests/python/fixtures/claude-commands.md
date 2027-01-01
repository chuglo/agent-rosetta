> Not every command appears for every user. Availability depends on your platform, plan, and environment. For example, `/upgrade` doesn't show on Enterprise plans.

| Command | Purpose |
| :- | :- |
| `/access` | Open a read-only list of the verification programs your account is in, such as the [Cyber Verification Program](https://support.claude.com/en/articles/14604842-cyber-verification-program). Requires a Claude subscription and Claude Code v2.1.334 o
| `/add-dir <path>` | Add a working directory for file access. Type a partial path to see matching directory suggestions; press `Tab` to accept one. Most `.claude/` configuration [isn't discovered](https://code.claude.com/docs/en/permissions.md#additional-dire
| `/advisor [model\|off]` | The advisor is deprecated and turns off starting in January 2027. Enable or disable the [advisor tool](https://code.claude.com/docs/en/advisor.md), which consults a second model for guidance at key moments during a task. Accepts `fa
| `/agents` | Print a reminder to ask Claude to create or manage [subagents](https://code.claude.com/docs/en/sub-agents.md), or to edit `.claude/agents/` or `~/.claude/agents/` directly. On v2.1.197 and earlier, opens an interactive interface for creating and 
| `/artifact-capabilities` | **[Skill](https://code.claude.com/docs/en/skills.md#bundled-skills).** Load the reference for the runtime capabilities a published [artifact](https://code.claude.com/docs/en/artifacts.md) can use, such as [calling your connectors](
| `/context [all]` | Visualize current context usage as a colored grid. Shows optimization suggestions for context-heavy tools, memory bloat, and capacity warnings. When the conversation exceeds the context window, the output includes a [warning](https://code.
| `/copy [N]` | Copy the last assistant response to clipboard. Pass a number `N` to copy the Nth-latest response: `/copy 2` copies the second-to-last. When code blocks or blockquotes are present, shows an interactive picker to select individual blocks or the f
| `/cost` | Alias for `/usage` |
| `/dataviz [request]` | **[Skill](https://code.claude.com/docs/en/skills.md#bundled-skills).** Design guidance for charts, graphs, and dashboards. Claude picks the chart form for the data, assigns color by role, validates the palette for colorblind safety and
| `/debug [description]` | **[Skill](https://code.claude.com/docs/en/skills.md#bundled-skills).** Enable debug logging for the current session and troubleshoot issues by reading the session debug log. Debug logging is off by default unless you started with `cl
| `/deep-research <question>` | **[Workflow](https://code.claude.com/docs/en/workflows.md#bundled-workflows).** Fan out web searches on a question, fetch and cross-check sources, and synthesize a cited report |
| `/design [brief]` | **[Skill](https://code.claude.com/docs/en/skills.md#bundled-skills).** Draft UI mockups, screen flows, landing pages, or posters as artboards on one canvas, published as a Claude Design [artifact](https://code.claude.com/docs/en/artifacts
| `/design consent`, `/design revoke`, `/design-login` | Removed in v2.1.349, because standalone Claude Design at claude.ai/design has closed. [`/design-sync`](https://code.claude.com/docs/en/artifacts#move-a-design-system-from-standalone-claude-design) no lon
| `/design-sync [hint]` | **[Skill](https://code.claude.com/docs/en/skills.md#bundled-skills).** Publish your repo's React design system to claude.ai as a [Design System artifact](https://code.claude.com/docs/en/artifacts.md#sync-a-design-system-from-your-repo
| `/vim` | Removed in v2.1.92. To toggle between Vim and Normal editing modes, use `/config` → Editor mode |
| `/voice [hold\|tap\|off]` | Toggle [voice dictation](https://code.claude.com/docs/en/voice-dictation.md), or enable it in a specific mode. Requires a Claude.ai account |
