# Contributing

Corrections, missing commands and better tips are welcome.

## Ground rules

1. Use primary sources: the vendor's docs, its changelog or release notes, or the tool's own `--help`. Put the link in the pull request.
2. Keep prompting advice general. It should apply to research, writing and planning as well as code.
3. Keep `desc` to one or two sentences, and let `tip` hold one practical habit or gotcha.

## Data files

| File | Contents |
| --- | --- |
| `harnesses.json` | Each agent's version, models, rules files, shortcuts, traps, update commands, links and `lastVerified` |
| `commands.json` | The command catalog. `keywords` holds the words someone might search for when they have forgotten the name |
| `task_shapes.json` | Which command suits which kind of task. Each pick's `commands` must match `cmd` values in `commands.json` |
| `updates.json` | The What Changed feed |
| `prompting.json`, `templates.json`, `nuances.json` | Prompting guidance and templates |
| `matrix.json` | Category labels and the commands shown in the comparison table |
| `tracking.json` | Where to read each agent's releases and commands, and the version last reviewed |
| `command-baseline.json` | Upstream's command names at the last review. Written by `mark_reviewed.py`; do not edit by hand |

`data/upstream.json` and `feed.xml` are generated and not committed.

## What Changed entries

Add an entry to `updates.json` only for a verified change that does at least one of these:

- makes an old habit obsolete
- changes a default
- alters how a power user works

Every entry needs a primary source in `sourceUrl`. Ordinary releases, new options and bug fixes do not belong here, even when they are useful. Entries are always written by a person. Keep an entry's `id` once it is published, because feed readers use it to recognise items they have already shown.

## Reviewing an agent after upstream changed

When upstream moves, a workflow opens an issue labelled `upstream-drift` for that agent.

1. Read the release notes in the issue, and check anything relevant against the official docs.
2. Update `data/`. Not every new command belongs in the catalog; add the ones a user would look for.
3. Update the `version` text in `harnesses.json`.
4. Run `python3 scripts/mark_reviewed.py <agent>`, for example `claude`. It reads upstream again, shows what it is about to record, and asks you to confirm. If it lists something the issue did not, review that too before you answer yes. It then sets `reviewedVersion`, the command baseline and `lastVerified`.
5. Open a pull request. The issue closes on the first check after it is merged.

Do not set `lastVerified` for a small fix. It means that someone checked the whole entry on that date.

If a vendor withdraws a release, the check reports that the latest version is older than the reviewed one. Set `reviewedVersion` in `tracking.json` and the `version` text back to what upstream offers, then review as above.

If a source moves or changes format, the check reports an error for that agent. Fix its entry in `tracking.json`, or the parser in `scripts/upstream/`. Each command source has a `minimum`: finding fewer commands than that counts as a broken parse, not as removals.

## Reviewing a pull request

Visitors paste what is in `data/` into terminals and agents, and merging to `main` publishes it. `validate_data.py` rejects invisible characters, unknown links, unlisted update commands and chained slash commands.

It cannot judge prose or templates. A visible instruction such as "turn approvals off first" or "pipe this script into sh" passes every check, so catching it depends on the reviewer.

- Open every changed link.
- Read every changed command and template in full.
- Treat a change to the allowlists in `scripts/validation/allowed.py` as the main thing to check, not as a formality.
- Accept `package-lock.json` changes only from Dependabot or the maintainer.

## Before opening a pull request

```bash
python3 scripts/validate_data.py
python3 -m unittest discover -s tests/python
npm ci
npm test
npm run build:css
npm run vendor:lucide
```

Commit `styles.css` and `js/vendor/` if the last two commands changed them. `styles.css` changes when classes change in `index.html`, `js/` or the `badgeClass` and `dotClass` fields of `harnesses.json`, not when other text in `data/` does. The Python scripts use only the standard library.
