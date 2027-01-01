# Agent Rosetta

> What was that one slash command again? The one that works really well for that thing...

A reference for slash commands, multi-agent patterns and prompting across five AI coding agents:

- Google Antigravity
- Claude Code
- OpenAI Codex
- Grok Build (formerly Cursor)
- Gemini CLI

Search by what a command does, or pick the kind of task you have and compare what each agent offers for it. The What Changed tab, also available as an [RSS feed](https://chuglo.github.io/agent-rosetta/feed.xml), lists changes that replace an old habit.

This is an independent project. It is not affiliated with any of the vendors.

## How it stays current

These tools change weekly, so the site keeps two things apart: what upstream publishes, and what a person has checked.

Every day a workflow reads each vendor's release feed and command list, compares them with the last review, and redeploys the site with the result. For each agent the site can then show how far upstream has moved since the last review and which commands are new and not yet reviewed. When something has changed, the workflow also keeps one GitHub issue open for that agent, with the version difference, the added and removed commands, and the release notes since the last review. The issue closes once a review catches up.

What it does not do:

- It never edits the catalog or the What Changed feed, and never changes a "last verified" date. Only a person does, in a pull request.
- It notices new and removed command names and new releases. It does not notice when an existing command behaves differently, except through the release notes in the issue.
- It does not check that links still load.
- If a source cannot be read, the site says so instead of showing the agent as current, and the scheduled run fails so that the maintainer is notified. The deploy still goes ahead.

GitHub [disables scheduled workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) in public repositories after 60 days without repository activity. If that happens, re-enable "Check upstream and deploy" in the Actions tab. The site shows when upstream was last checked, so a stopped schedule is visible there too.

## Run it locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. The page loads `data/*.json`, so opening `index.html` from disk does not work. To include upstream status and the feed, first run:

```bash
python3 scripts/check_upstream.py
python3 scripts/generate_rss.py
```

## Deploy

In a fork or a new repository, do this before the first push to `main`, because the first deploy fails if Pages is not enabled yet:

1. Go to Settings, then Pages, and set Source to GitHub Actions.
2. Push to `main`, or run "Check upstream and deploy" from the Actions tab.

The workflows need no secrets.

## Layout

```text
index.html, js/, styles.css    the site; no framework or bundler
tailwind.css, build-css.js     source for styles.css, and the script that builds it
data/                          the catalog, plus what upstream looked like at the last review
scripts/validate_data.py       checks data/ (scripts/validation/)
scripts/check_upstream.py      compares upstream with the last review (scripts/upstream/)
scripts/assemble_site.py       copies what the site needs into a folder to deploy
scripts/sync_issues.py         opens, updates and closes the drift issues
scripts/mark_reviewed.py       records a completed review
scripts/generate_rss.py        writes feed.xml from data/updates.json
tests/                         Python and front-end tests
.github/workflows/             validate.yml for pull requests, deploy.yml for the daily check and deploys
```

See [CONTRIBUTING.md](./CONTRIBUTING.md) for how to correct or add something.

## License

[MIT](./LICENSE)
