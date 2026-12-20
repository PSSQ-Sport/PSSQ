#!/usr/bin/env python3
"""Rebuild the GitHub Pages copy from a fresh copy of the Claude artifact.

Usage:
  python3 -I tools/sync.py RAW_INDEX_HTML DB_DUMP_JSON

RAW_INDEX_HTML  index.html exactly as the Claude artifact serves it
DB_DUMP_JSON    {"players": {id: data}, "site": {id: data}, "news": {id: data},
                 "tourneys": {id: data}}
                taken from the artifact's database

players.json, flags.json, logo.png, favicon.png are copied by hand next to this
repo's index.html, and uploaded assets (player photos, tournament pictures and PDFs) go in
photos/<asset id>.<png|jpg|pdf>.
The script writes index.html (patched to run without Claude) and site-data.json,
and prints the photo ids that are referenced but missing from photos/.
Exits non-zero if a patch no longer fits the page, so a broken copy is never
published silently.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(html, photos):
    edits = [
        ("const purl=id=>'/_blob/'+encodeURIComponent(id);",
         "const STATIC=!window.claude,PHOTOS=" + json.dumps(photos, separators=(',', ':')) +
         ";const purl=id=>STATIC?(PHOTOS[id]||'photos/'+encodeURIComponent(id)):'/_blob/'+encodeURIComponent(id);"),
        ("window.claude?.use?.('db').then(async d=>{",
         "if(STATIC)fetch('site-data.json',{cache:'no-cache'}).then(r=>r.json()).then(j=>{over=j.players||{};const sd=j.site||{},n=sd.nav;"
         "if(n){nav=n.items||null;fb=n.fb||null;tt=n.tt||null;em=n.em||null;tl=n.tl||null}const o={};"
         "for(const k in sd)if(k.startsWith('page_'))o[k.slice(5)]=sd[k];pages=o;news=j.news||{};"
         "if(typeof tourn!=='undefined'){tourn=j.tourneys||{};tLoaded=true}"
         "$('#status').textContent='';showView()}).catch(()=>{});\n"
         "window.claude?.use?.('db').then(async d=>{"),
        ("if(!simDL){m.textContent='Download is not available here. Try again in a moment.';return}",
         "if(!simDL){try{const data=typeof text==='function'?await text():text;const a=document.createElement('a');a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type:/\\.xlsx$/i.test(name)?'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':'text/csv'}));"
         "a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);"
         "m.textContent=''}catch(e){m.textContent='Download is not available here.'}return}"),
        # Home-screen icon on phones (GitHub copy only).
        ("</head>",
         '<link rel="apple-touch-icon" href="apple-touch-icon.png">'
         '<link rel="manifest" href="manifest.webmanifest">'
         '<meta name="apple-mobile-web-app-title" content="PSSQ">'
         '<meta name="theme-color" content="#2a1f78">\n</head>'),
    ]
    bad = []
    for old, new in edits:
        if html.count(old) != 1:
            bad.append(old[:60])
        else:
            html = html.replace(old, new)
    if bad:
        sys.exit("Patch no longer fits the page (needs a manual look): " + " | ".join(bad))
    return html


def main(raw, dump):
    db = json.load(open(dump))
    pdir = os.path.join(ROOT, 'photos')
    os.makedirs(pdir, exist_ok=True)
    photos = {f.rsplit('.', 1)[0]: 'photos/' + f for f in sorted(os.listdir(pdir))}
    html = patch(open(raw, encoding='utf-8').read(), photos)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
    # Leave out saved edits for players that players.json doesn't have (for example
    # temporary sample players filtered out by filter_players.py) unless the edit
    # itself names the player, so the page never shows a nameless card.
    known = {p.get('id') for p in json.load(open(os.path.join(ROOT, 'players.json'), encoding='utf-8'))}
    overrides = {}
    for pid, v in db.get("players", {}).items():
        if pid not in known and not (isinstance(v, dict) and v.get('name')):
            print('left out saved edit for unknown player:', pid)
            continue
        overrides[pid] = v
    data = {"note": "Snapshot of the saved edits from the Claude artifact, used by the GitHub Pages copy.",
            "players": overrides, "site": db.get("site", {}), "news": db.get("news", {}),
            "tourneys": db.get("tourneys", {})}
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    used = {v.get('photo') for v in data['players'].values() if isinstance(v, dict) and v.get('photo')}
    for m in re.findall(r'/_blob/([0-9a-f]{16,64})', text):
        used.add(m)
    text = re.sub(r'/_blob/([0-9a-f]{16,64})', lambda m: photos.get(m.group(1), m.group(0)), text)
    open(os.path.join(ROOT, 'site-data.json'), 'w', encoding='utf-8').write(text)
    missing = sorted(used - set(photos))
    print("missing photos:", " ".join(missing) if missing else "none")


if __name__ == '__main__':
    main(*sys.argv[1:3])
