"""Copy the artifact's players.json, leaving out temporary sample players.

Usage: python3 -I tools/filter_players.py SRC DEST

Players marked "temp": true (and tournament entries marked "temp": true) are
dropped, so samples added in the Claude artifact for testing don't appear on
the GitHub copy until the owner decides they should.

Ids in ALLOW_TEMP are the owner-approved exceptions: they are copied whole,
temp flags included, so they can still be removed cleanly later.
"""
import json
import sys

ALLOW_TEMP = {'p9001'}  # Albrikan, sample player approved for GitHub

src, dest = sys.argv[1], sys.argv[2]
players = json.load(open(src, encoding='utf-8'))
out = []
for p in players:
    if p.get('id') in ALLOW_TEMP:
        out.append(p)
        continue
    if p.get('temp'):
        print('left out temporary player:', p.get('id'), p.get('name'))
        continue
    if any(t.get('temp') for t in p.get('tournaments', [])):
        p = dict(p, tournaments=[t for t in p['tournaments'] if not t.get('temp')])
    out.append(p)
with open(dest, 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False) for p in out) + '\n]\n')
