Type `/` inside the prompt box to open the typeahead command menu. Everyday commands appear first, followed by grouped sections for workspace tools, multi-agent reasoning, and account or appearance commands.

| Command | Category | Alias | Purpose |
| --- | --- | --- | --- |
| **[`/btw`](/docs/commands/btw) `<query>`** | Utilities | — | Ask a [side question in the background](/docs/commands/btw) without interrupting the main conversation. |
| **`/clear`** | Utilities | `/new` | Clear the terminal and reset active conversation contexts. |
| **[`/compact`](/docs/commands/compact) `[message]`** | Conversations | — | Summarize the conversation into a [compaction checkpoint](/docs/commands/compact) to free context, and optionally continue with `<message>`. |
| **`/config`** | Configurations | `/settings` | Open the interactive Settings Editor overlay. |
| **[`/diff`](/docs/cli/commands/diff)** | Utilities | — | Open the [interactive diff viewer](/docs/cli/commands/diff) to inspect changes, turns, and commits. |
| **[`/effort`](/docs/cli/commands/effort) `[level]`** | Configurations | — | Set or inspect the active model’s [reasoning effort level](/docs/cli/commands/effort) (`low` through `max`, depending on the model). |
| **`/exit`** | Core | `/quit` | Close the TUI session and restore your host shell. |
| **[`/fork`](/docs/fork?tab=cli)** `[project_id]` | Conversations | `/branch` | [Branch the active conversation](/docs/fork?tab=cli) into a parallel session, optionally in another project. |
| **`/help`** | Utilities | — | Open the help panel showing commands and shortcuts. |
| **`/mcp`** | Tools and tasks | — | Open the Model Context Protocol (MCP) server manager. |
| **`/model`** | Configurations | — | Choose your preferred reasoning model (persists across sessions). Use `/model <model> <prompt>` to run one prompt on another model without changing your default. |
| **[`/permissions`](/docs/cli/commands/permissions)** | Configurations | — | Open the interactive tool permissions manager panel. |
| **[`/plan`](/docs/plan)** `[task]` | Planning | — | Explore the codebase, clarify requirements, and draft a reviewable [Implementation Plan](/docs/implementation-plan). |
| **[`/plugin`](/docs/plugins?tab=cli)** | Tools and tasks | `/plugins` | Open the interactive [Plugins Manager](/docs/marketplace?tab=cli) or run inline `install`, `uninstall`, `enable`, `disable`, and `list` commands. 
| **[`/resume`](/docs/cli/commands/resume)** | Conversations | `/switch`, `/conversation` | Open the [conversation picker overlay](/docs/cli/commands/resume) to select and load previous threads. |
| **`/rewind`** | Conversations | `/undo` | Roll back conversation history to a previous message. |
| **`/credentials [list|delete <credential-id>]`** | Account | `/creds` | Manage cloud credentials and secrets in [Remote Agents](/docs/remote-agents?tab=cli) sessions. Run without arguments to add or rotate secrets with
| **[`/swarm`](/docs/swarm)** `<task>` | Reasoning | — | Run a [swarm](/docs/swarm) of named workers and a verifier that coordinate on a shared message board. |
| **[`/swarm board`](/docs/swarm#live-board)** | Reasoning | — | Open the [live swarm board](/docs/swarm#live-board) full screen (Alt + S). |
| --- | --- | --- |
| **`--mode`** | `""` | Set the agent [execution mode](/docs/cli/modes) for this session: `accept-edits`, `auto` (requires the terminal sandbox; not available for business or enterprise accounts; when unavailable, the CL
