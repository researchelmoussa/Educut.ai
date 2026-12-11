# -*- coding: utf-8 -*-
"""Génère le fascicule (HTML paysage) et les scripts (HTML portrait) puis les PDF via Playwright."""
import re, html, sys, json, subprocess, importlib, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

def md(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\*(.+?)\*', r'<i>\1</i>', s)
    return s

def body(t):
    if isinstance(t, (list, tuple)):
        return '<ul>' + ''.join(f'<li>{md(x)}</li>' for x in t) + '</ul>'
    return f'<p>{md(t)}</p>'

FASC_CSS = """
@page { size: 1170px 827px; margin: 0 }
*{box-sizing:border-box}
body{margin:0;font-family:'Source Sans 3','Carlito','Inter',sans-serif;color:#1a2b3c;font-size:17.5px;line-height:1.4}
h1,h2,h3,.hd{font-family:'Inter',sans-serif;letter-spacing:-.01em}
.page{width:1170px;height:827px;position:relative;overflow:hidden;page-break-after:always;background:#fff}
.bar{height:51px;background:#1a3350;color:#fff;font-size:11.5px;display:flex;justify-content:space-between;align-items:center;padding:0 62px;letter-spacing:.02em}
.bar b{color:#7fe0d6;font-weight:700;margin-right:6px}
.foot{position:absolute;left:62px;right:64px;bottom:20px;border-top:1px solid #d6dde3;padding-top:7px;font-size:10.5px;color:#4a5b6d;display:flex;justify-content:space-between}
.ref{position:absolute;right:64px;bottom:50px;font-size:11px;font-weight:700;color:#0f766e}
.in{padding:30px 62px 0 62px}
h1.t{font-size:29px;margin:0 0 8px;color:#1a3350;font-weight:700}
.lead{font-size:19px;color:#55657a;margin:0 0 16px;max-width:900px;line-height:1.38}
.grid{display:grid;gap:16px;margin-bottom:16px}
.c2{grid-template-columns:1fr 1fr}.c3{grid-template-columns:1fr 1fr 1fr}.c4{grid-template-columns:1fr 1fr 1fr 1fr}.c1{grid-template-columns:1fr}
.card{border:1px solid #d6dde3;border-top:3px solid #0f766e;border-radius:4px;padding:12px 15px;background:#fff}
.card h3{margin:0 0 6px;font-size:18px;color:#0f766e;font-weight:700}
.card p,.card li{margin:0;font-size:16.5px}
.card ul{margin:0;padding-left:18px}.card li{margin-bottom:2px}
.card .tag{display:inline-block;background:#dff1ee;color:#0b5b53;font-size:10.5px;font-weight:700;letter-spacing:.05em;padding:2px 8px;border-radius:3px;margin-bottom:6px}
.card.plain{border-top:1px solid #d6dde3}
.card.dark{background:#1a3350;border-color:#1a3350;color:#e8f0f6}.card.dark h3{color:#7fe0d6}.card.dark .tag{background:#e8f4f2;color:#0b5b53}
.card.pale{background:#ecf3f5;border-color:#d3e0e4;border-top:1px solid #d3e0e4}
.card.warm{background:#fbebdc;border-color:#f1d5b5;border-top:1px solid #f1d5b5}.card.warm h3{color:#8a4a0a}
.card.mint{background:#dff1ee;border-color:#bfe0da;border-top:1px solid #bfe0da}
table{width:100%;border-collapse:collapse;margin-bottom:16px;font-size:16px}
th{background:#1a3350;color:#fff;text-align:left;padding:9px 12px;font-size:15px}
td{padding:8px 12px;border-bottom:1px solid #dfe6eb;vertical-align:top}
tr:nth-child(even) td{background:#ecf3f5}
td:first-child{font-weight:600}
.note{border-left:4px solid #0f766e;background:#dff1ee;padding:12px 18px;margin-bottom:16px;font-size:17px}
.note.orange{border-left-color:#8a4a0a;background:#fbebdc}
.note b.l{color:#0b5b53;margin-right:4px}.note.orange b.l{color:#8a4a0a}
.flow{display:flex;gap:0;margin-bottom:14px;align-items:stretch}
.flow .st{flex:1;border:1px solid #d3e0e4;background:#ecf3f5;padding:10px 13px;position:relative}
.flow .st+.st{margin-left:22px}
.flow .st+.st:before{content:'›';position:absolute;left:-17px;top:42%;color:#0f766e;font-size:22px;font-weight:700}
.flow .st h3{margin:0 0 4px;font-size:17px;color:#0f766e}.flow .st .tag{font-size:10.5px;font-weight:700;color:#0b5b53;letter-spacing:.05em;display:block;margin-bottom:3px}
.flow .st p,.flow .st li{margin:0;font-size:15.5px}.flow .st ul{margin:0;padding-left:17px}
.quote{border-left:5px solid #8a4a0a;padding:6px 0 6px 18px;font-family:'Inter',sans-serif;font-size:20px;color:#1a3350;margin:16px 0;line-height:1.35}
.fm{font-family:'JetBrains Mono',monospace;background:#f3f6f8;border:1px solid #d6dde3;padding:9px 14px;margin-bottom:14px;font-size:14.5px;border-radius:4px}
.cover{background:#1a3350;color:#fff}
.cover .k{position:absolute;left:86px;top:119px;color:#7fe0d6;font-weight:700;font-size:13.5px;letter-spacing:.09em}
.cover h1{position:absolute;left:86px;top:164px;margin:0;font-size:44px;line-height:1.12;max-width:900px;font-weight:700;color:#fff}
.cover .sub{position:absolute;left:86px;top:335px;font-size:17px;color:#dbe6ee}
.cover .th{position:absolute;top:488px;left:86px;right:86px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.cover .th div{border-top:2px solid #7fe0d6;padding-top:9px;font-size:14.5px;color:#fff}
.cover .th b{display:block;color:#7fe0d6;font-size:12px;letter-spacing:.06em;margin-bottom:4px}
.cover .lec{position:absolute;left:86px;bottom:130px;font-size:12.5px;color:#a9bccb}
.big{font-family:'Inter',sans-serif;font-size:96px;font-weight:700;color:transparent;-webkit-text-stroke:2.5px #0f766e;line-height:1;margin:10px 0 18px}
.open{display:grid;grid-template-columns:1fr 480px;gap:46px}
.open h1{font-size:34px;color:#1a3350;margin:0 0 14px;line-height:1.15}
.box{border:1px solid #d6dde3;border-top:3px solid #0f766e;border-radius:4px;padding:14px 18px;margin-bottom:16px;background:#fff}
.box h3{margin:0 0 8px;font-size:17px;color:#0f766e}.box ul{margin:0;padding-left:20px}.box li{margin-bottom:6px;font-size:16.5px}.box p{margin:0 0 6px;font-size:16.5px}
.box.pale{background:#ecf3f5;border-color:#d3e0e4;border-top:1px solid #d3e0e4}
.box.warm{background:#fbebdc;border-color:#f1d5b5;border-top:1px solid #f1d5b5}.box.warm h3{color:#8a4a0a}
.rec{display:grid;grid-template-columns:1fr 1fr;gap:34px;margin-top:6px}
.rec h3{font-size:17px;color:#0f766e;margin:0 0 8px}
.rec ul{margin:0;padding-left:20px}.rec li{margin-bottom:9px;font-size:17px}
.act .k{font-size:11.5px;font-weight:700;letter-spacing:.06em;color:#0b5b53}
.act .k i{font-style:normal;background:#fbebdc;color:#8a4a0a;padding:2px 8px;margin-left:6px;border-radius:3px}
.act .k i.app{background:#dff1ee;color:#0b5b53}
.act h3{margin:6px 0 6px}.act p{margin:0 0 10px;font-size:16.5px}
"""

def render_fasc(P, day, daytitle, nb):
    out = []
    pg = 0
    def shell(inner, right, ref=None):
        nonlocal pg
        pg += 1
        r = f'<div class="ref">{ref}</div>' if ref else ''
        return (f'<div class="page"><div class="bar"><span><b>JOUR {day}</b> • {md(daytitle)}</span><span>{md(right)}</span></div>'
                f'{inner}{r}<div class="foot"><span>Intelligence artificielle et transformation numérique en GRH</span><span>Page {pg} / {nb}</span></div></div>')
    for p in P:
        k = p['kind']
        if k == 'cover':
            pg += 1
            th = ''.join(f'<div><b>{md(a)}</b>{md(b)}</div>' for a, b in p['themes'])
            out.append(f'<div class="page cover"><div class="k">INTELLIGENCE ARTIFICIELLE ET TRANSFORMATION NUMÉRIQUE EN GRH • FASCICULE DE COURS</div>'
                       f'<h1>Jour {day}<br>{md(p["title"])}</h1><div class="sub">{md(p["sub"])}</div><div class="th">{th}</div>'
                       f'<div class="lec">{md(p["lectures"])}</div></div>')
        elif k == 'program':
            rows = ''.join(f'<tr><td>{md(a)}<br><span style="font-weight:400;font-size:12px;color:#55657a">50 + 30 + 10 min</span></td><td>{md(b)}</td><td>{md(c)}</td><td>{md(d)}</td></tr>' for a, b, c, d in p['rows'])
            inner = (f'<div class="in"><h1 class="t">Programme et objectifs de la journée</h1><p class="lead">{md(p["lead"])}</p>'
                     f'<table><tr><th style="width:140px">Créneau</th><th>Thématique</th><th>Activité individuelle à rendre</th><th style="width:130px">Lectures</th></tr>{rows}</table>'
                     f'<div class="grid c3"><div class="card"><h3>À la fin de la journée, vous saurez…</h3>{body(p["saurez"])}</div>'
                     f'<div class="card"><h3>…et vous pourrez</h3>{body(p["pourrez"])}</div>'
                     f'<div class="card warm"><h3>Évaluation du jour</h3>{body(p["eval"])}</div></div></div>')
            out.append(shell(inner, f'Jour {day} • {p["short"]}'))
        elif k == 'open':
            obj = body(p['objectifs']); 
            lec = ''.join(f'<p><b>{md(a)}</b> {md(b)}</p>' for a, b in p['lectures'])
            inner = (f'<div class="in"><div class="open"><div><div class="big">{p["num"]}</div><h1>{md(p["title"])}</h1>'
                     f'<p class="lead">{md(p["lead"])}</p><div class="quote">{md(p["quote"])}</div></div>'
                     f'<div><div class="box"><h3>Objectifs</h3>{obj}</div><div class="box pale"><h3>Lectures</h3>{lec}</div>'
                     f'<div class="box warm"><h3>Déroulé • 1 h 30</h3><p>Cours 50 min • Activité individuelle 30 min • Quiz 10 min</p></div></div></div></div>')
            out.append(shell(inner, p['right']))
        elif k == 'recap' or k == 'final':
            a = p['activity']; cls = 'app' if a['type'] == 'APPLICATION' else ''
            if k == 'recap':
                left = f'<h3>À retenir</h3>{body(p["retenir"])}'
            else:
                left = f'<h3>Ce que la journée a établi</h3>{body(p["retenir"])}<h3 style="margin-top:14px">{md(p["next_title"])}</h3><p style="font-size:15px">{md(p["next"])}</p>'
            inner = (f'<div class="in"><h1 class="t">{md(p["title"])}</h1><div class="rec"><div>{left}</div>'
                     f'<div class="act"><div class="k">ACTIVITÉ INDIVIDUELLE • {a["min"]} MIN <i class="{cls}">{a["type"]}</i></div><h3 class="hd" style="color:#1a3350;font-size:19px">{md(a["title"])}</h3>'
                     f'<p>{md(a["text"])}</p><p><b>Livrable :</b> {md(a["livrable"])}</p>'
                     f'<div class="k" style="margin-top:18px">QUIZ • 10 MIN</div><h3 class="hd" style="color:#1a3350;font-size:17px">8 questions de validation</h3><p>{md(p["quiz"])}</p></div></div></div>')
            out.append(shell(inner, p['right']))
        else:
            parts = []
            for b in p['blocks']:
                t = b[0]
                if t == 'cards':
                    cols, items = b[1], b[2]
                    h = ''
                    for it in items:
                        cls = it.get('cls', '')
                        tag = f'<div class="tag">{md(it["tag"])}</div>' if it.get('tag') else ''
                        ttl = f'<h3>{md(it["title"])}</h3>' if it.get('title') else ''
                        h += f'<div class="card {cls}">{tag}{ttl}{body(it["text"])}</div>'
                    parts.append(f'<div class="grid c{cols}">{h}</div>')
                elif t == 'table':
                    hd = ''.join(f'<th>{md(x)}</th>' for x in b[1])
                    rows = ''.join('<tr>' + ''.join(f'<td>{md(c)}</td>' for c in r) + '</tr>' for r in b[2])
                    parts.append(f'<table><tr>{hd}</tr>{rows}</table>')
                elif t == 'note':
                    parts.append(f'<div class="note {"orange" if b[1]=="orange" else ""}"><b class="l">{md(b[2])}</b> {md(b[3])}</div>')
                elif t == 'notes':
                    h = ''.join(f'<div class="note {"orange" if n[0]=="orange" else ""}" style="margin:0"><b class="l">{md(n[1])}</b> {md(n[2])}</div>' for n in b[1])
                    parts.append(f'<div class="grid c{len(b[1])}">{h}</div>')
                elif t == 'flow':
                    h = ''.join(f'<div class="st">{("<span class=tag>"+md(s[0])+"</span>") if s[0] else ""}<h3>{md(s[1])}</h3>{body(s[2])}</div>' for s in b[1])
                    parts.append(f'<div class="flow">{h}</div>')
                elif t == 'quote':
                    parts.append(f'<div class="quote">{md(b[1])}</div>')
                elif t == 'fm':
                    parts.append(f'<div class="fm">{md(b[1])}</div>')
            inner = f'<div class="in"><h1 class="t">{md(p["title"])}</h1><p class="lead">{md(p["lead"])}</p>{"".join(parts)}</div>'
            out.append(shell(inner, p['right'], p.get('ref')))
    return f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{FASC_CSS}</style></head><body>{"".join(out)}</body></html>'

SCR_CSS = """
@page { size: 794px 1123px; margin: 0 }
*{box-sizing:border-box}
body{margin:0;font-family:'Source Sans 3','Carlito','Inter',sans-serif;color:#1a2b3c}
.page{width:794px;height:1123px;position:relative;overflow:hidden;page-break-after:always;padding:68px 68px 0 68px}
.foot{position:absolute;left:68px;right:68px;bottom:28px;font-size:10px;color:#55657a;display:flex;justify-content:space-between}
h1{font-family:'Inter',sans-serif;font-size:21px;color:#1a3350;margin:0 0 6px;line-height:1.25}
.lab{font-family:'Inter',sans-serif;font-size:10.5px;font-weight:700;letter-spacing:.06em;color:#0f766e;padding-bottom:9px;border-bottom:1px solid #d6dde3;margin-bottom:13px}
p{margin:0 0 9px;font-size:__FS__px;line-height:__LH__;text-align:justify;hyphens:auto}
p.c,p i{color:#8a4a0a;font-style:italic}
.k{font-family:'Inter',sans-serif;font-size:11.5px;font-weight:700;letter-spacing:.08em;color:#0f766e;margin-bottom:12px}
.cv h1{font-size:30px;margin:24px 0 16px}
"""

def render_scripts(S, day, intro_extra, fs, lh):
    out = []
    n = 1
    out.append(f'<div class="page cv"><div class="k">INTELLIGENCE ARTIFICIELLE ET TRANSFORMATION NUMÉRIQUE EN GRH</div><h1>Jour {day} • Scripts du formateur</h1>{intro_extra}<div class="foot"><span>Jour {day} • Scripts du formateur</span><span>{n}</span></div></div>')
    for s in S:
        n += 1
        ps = ''
        for x in s['paras']:
            if x.startswith('> ') or (x.startswith('*') and x.endswith('*') and not x.startswith('**')):
                x = x if x.startswith('> ') else '> ' + x.strip('*')
            if x.startswith('> '):
                ps += f'<p class="c">{md(x[2:])}</p>'
            else:
                ps += f'<p>{md(x)}</p>'
        out.append(f'<div class="page"><h1>Page {s["n"]} • {md(s["title"])}</h1><div class="lab">{md(s["label"])}</div>{ps}'
                   f'<div class="foot"><span>Jour {day} • Scripts du formateur</span><span>{n}</span></div></div>')
    css = SCR_CSS.replace('__FS__', str(fs)).replace('__LH__', str(lh))
    return f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(out)}</body></html>'

RENDER_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [,, inp, outp, w, h] = process.argv;
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.goto('file://' + inp);
  await pg.waitForTimeout(500);
  await pg.pdf({ path: outp, width: w + 'px', height: h + 'px', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
"""

def main(day, modname=None, prefix=None):
    sys.path.insert(0, HERE)
    mod = importlib.import_module(modname or f'day{day}')
    prefix = prefix or f'J{day}'
    fasc = render_fasc(mod.PAGES, day, mod.DAYTITLE, getattr(mod,'TOTAL',len(mod.PAGES)))
    fh = os.path.join(HERE, f'_J{day}_fascicule.html'); open(fh, 'w').write(fasc)
    fs, lh = getattr(mod, 'FS', 13.4), getattr(mod, 'LH', 1.42)
    scr = render_scripts(mod.SCRIPTS, day, mod.SCRIPT_INTRO, fs, lh)
    sh = os.path.join(HERE, f'_J{day}_scripts.html'); open(sh, 'w').write(scr)
    js = os.path.join(HERE, '_render.js'); open(js, 'w').write(RENDER_JS)
    subprocess.check_call(['node', js, fh, os.path.join(OUT, f'{prefix}_Fascicule_Cours.pdf'), '1170', '827'])
    subprocess.check_call(['node', js, sh, os.path.join(OUT, f'{prefix}_Scripts_Formateur.pdf'), '794', '1123'])
    for f in (fh, sh):
        os.remove(f) if '--keep' not in sys.argv else None

if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2] if len(sys.argv)>2 and not sys.argv[2].startswith('--') else None, sys.argv[3] if len(sys.argv)>3 and not sys.argv[3].startswith('--') else None)
