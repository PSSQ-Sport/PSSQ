# How the GitHub copy is kept up to date

A scheduled Claude task runs every hour and copies the Claude artifact here.

Source artifact: slug `796309b2-3c37-4893-8c91-121e3be4a998`
(https://claude.ai/artifact/FzPEXks95mnZJJfnAnVU4F). Never change the artifact while syncing.

Each run:
1. `list_files` on the artifact for its version, and `db_list` on `players`, `site`, `news`, `tourneys`
   for the newest `updatedAt` and document count. If all match `sync-state.json`, stop: nothing changed.
2. Otherwise read every file `list_files` shows (only the changed ones by sha256)
   with `read_file` and copy all but index.html into the repo root. Copy players.json through
   `python3 -I tools/filter_players.py SRC players.json`, which leaves out players and entries marked `"temp": true`, except ids in its `ALLOW_TEMP` list (owner-approved samples, kept whole with their temp flags). Delete root files the artifact no longer has
   (keep this repo's own: site-data.json, sync-state.json, README.md, LICENSE, SYNC.md, apple-touch-icon.png, icon-192.png, icon-512.png, icon-maskable-512.png, manifest.webmanifest, .nojekyll, tools/, photos/).
   Save the raw index.html and a DB dump `{"players":{id:data},"site":{...},"news":{...},"tourneys":{...}}` to /tmp.
3. `python3 -I tools/sync.py /tmp/raw.html /tmp/db.json`. For each id under "missing photos",
   `read_asset` it and save as `photos/<id>.png`, `.jpg` or `.pdf` (by content type; tournament uploads can be PDFs), then run the script again.
   If the script says a patch no longer fits, stop and tell the person in the project thread.
4. Quick check with Playwright (serve the folder, load the page, players count shows, no page errors).
5. Update `sync-state.json`, commit, push to the Pages branch `claude/project-thread-2mype4`.
   GitHub publishes within about a minute or two.
