"""The allowlists. A pull request that changes this file needs the closest review of all."""

LINK_HOSTS = {
    "antigravity.google", "cloud.google.com", "developers.googleblog.com", "geminicli.com",
    "code.claude.com", "platform.claude.com",
    "developers.openai.com", "learn.chatgpt.com",
    "cursor.com", "docs.grok.com", "grok.com",
    "github.com", "raw.githubusercontent.com",
}
# These hosts also serve pages that any user can share, so only the exact address is allowed.
LINK_PAGES = {"https://claude.ai/code", "https://chatgpt.com/codex"}
GITHUB_OWNERS = {"anthropics", "google-antigravity", "google-gemini", "openai"}

# Visitors copy these into a terminal, so each one is listed in full.
UPDATE_COMMANDS = {
    "antigravity": {"/changelog", "agy changelog", "agy update"},
    "claude": {"claude update", "/changelog", "/restart", "claude --version"},
    "codex": {"codex update", "codex doctor", "/debug-config"},
    "cursor": {"grok update", "/release-notes", "https://grok.com/product/build/changelog/rss.xml"},
    "gemini-cli": {"npm install -g @google/gemini-cli@latest", "/about", "gemini gemma status"},
}

# Where tracking.json may read each agent's releases and commands.
TRACKED_SOURCES = {
    "antigravity": {"repos": {"google-antigravity/antigravity-cli"}, "hosts": {"antigravity.google"}},
    "claude": {"repos": {"anthropics/claude-code"}, "hosts": {"code.claude.com"}},
    "codex": {"repos": {"openai/codex"}, "hosts": {"learn.chatgpt.com"}},
    "cursor": {"repos": set(), "hosts": {"docs.grok.com", "grok.com"}},
    "gemini-cli": {"repos": {"google-gemini/gemini-cli"}, "hosts": {"geminicli.com"}},
}

SYMBOLS = set("–—’…←→↔≠·")

HOW_TO_ALLOW = "If it is the vendor's own, add it to scripts/validation/allowed.py in the same pull request and say how you checked"
