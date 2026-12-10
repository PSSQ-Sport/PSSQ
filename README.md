# Pinoy Shuttle Smashers Qatar (PSSQ) website

Live site: https://pssq-sport.github.io/pssq/

This is the GitHub Pages copy of the PSSQ website (player finder, The Organization,
previous tournaments, news and the tournament simulators). The main, editable version
lives as a Claude artifact; this copy is a read-only snapshot of it.

## Files

- `index.html` – the whole site
- `players.json` – the player list
- `flags.json` – country flags
- `site-data.json` – a snapshot of the edits saved in the Claude version (player changes, menu, page text, news)
- `photos/` – player photos uploaded in the Claude version
- `logo.png`, `favicon.png` – PSSQ logo

## Updating

Make changes in the Claude version, then ask Claude in the PSSQ project to
"update the GitHub site". It copies the latest page, player list, saved edits and photos here.

On this copy, admin edit mode is off, and the bracket simulator's saved history is kept
in each visitor's own browser.
