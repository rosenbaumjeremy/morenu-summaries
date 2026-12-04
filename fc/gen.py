#!/usr/bin/env python3
"""Insert מחלוקת flowcharts into a summaries page.
usage: gen.py <page.html> <datadir>   (datadir has uNN.json files)
Idempotent: strips previously generated charts and CSS first."""
import json, re, sys, glob, html

CSS = r"""
/*FC-START flowcharts: question -> opinions -> נפקא מינה rows -> למעשה */
:root{--oa:light-dark(#1d3f8f,#8fb0ff);--oa-bg:light-dark(#eaf0fc,#17244a);--ob:light-dark(#c2334d,#ff7d93);--ob-bg:light-dark(#fdecef,#3a1a24);--oc:light-dark(#0f7a5c,#5fd6ae);--oc-bg:light-dark(#e6f5ef,#12322a);--rule:light-dark(#8a96b3,#4d5a7d)}
.fc{margin:20px 0 10px;border:1px solid var(--line);border-radius:16px;background:var(--paper);padding:18px clamp(10px,2.4vw,22px) 20px;line-height:1.5}
.fc-cap{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin:0 0 14px}
.fc-cap b{font:700 13px Heebo,sans-serif;color:#fff;background:var(--acc);border-radius:99px;padding:2px 10px}
.fc-cap span{font:700 19px/1.3 "Frank Ruhl Libre",serif}
.fc-q{margin:0 auto;max-width:540px;text-align:center;background:var(--bg);border:2px solid var(--ink);border-radius:12px;padding:10px 14px;font-weight:700;line-height:1.45}
.fc-q small{display:block;font-weight:400;color:var(--mute);font-size:13px}
.fc-fork{position:relative;display:grid;grid-template-columns:repeat(var(--n,2),minmax(0,1fr));gap:12px;padding-top:30px}
.fc-fork::before{content:"";position:absolute;top:0;left:50%;height:15px;border-left:2px solid var(--rule)}
.fc-br{position:relative;display:flex;flex-direction:column}.fc-br>.fc-op{flex:1}
.fc-br::before{content:"";position:absolute;top:-15px;left:50%;height:15px;border-left:2px solid var(--rule)}
.fc-br::after{content:"";position:absolute;top:-15px;border-top:2px solid var(--rule);left:-6px;right:-6px}
.fc-br:first-child::after{right:50%}.fc-br:last-child::after{left:50%}.fc-br:only-child::after{display:none}
.fc-op{border-radius:12px;padding:10px 12px;border:2px solid var(--c);background:var(--cb);text-align:center;line-height:1.45}
.fc-who{display:block;font:700 17px/1.25 "Frank Ruhl Libre",serif;color:var(--c)}
.fc-view{display:block;font-weight:700;margin-top:3px}
.fc-why{display:block;font-size:13.5px;color:var(--mute);margin-top:2px}
.fc .ca{--c:var(--oa);--cb:var(--oa-bg)}.fc .cb{--c:var(--ob);--cb:var(--ob-bg)}.fc .cc{--c:var(--oc);--cb:var(--oc-bg)}
.fc-tag{display:inline-block;font:700 12.5px Heebo,sans-serif;color:#fff;background:var(--c);border-radius:99px;padding:1px 10px;margin-bottom:4px}
.fc-nm{margin-top:16px;display:grid;grid-template-columns:repeat(var(--n,2),minmax(0,1fr));column-gap:12px}
.fc-nmh{grid-column:1/-1;text-align:center;font:700 14px Heebo,sans-serif;color:var(--acc);margin:2px 0 4px}
.fc-case{grid-column:1/-1;display:flex;justify-content:center;margin:10px 0 0}
.fc-case span{background:var(--bg);border:1px dashed var(--rule);border-radius:99px;padding:3px 14px;font-weight:700;font-size:14.5px;text-align:center}
.fc-res{position:relative;margin-top:22px;border-radius:10px;padding:8px 10px;background:var(--bg);border:1px solid var(--line);border-top:3px solid var(--c);font-size:14.5px;line-height:1.5;text-align:center}
.fc-res::before{content:"";position:absolute;top:-20px;left:50%;height:15px;border-left:2px solid var(--c)}
.fc-res::after{content:"";position:absolute;top:-9px;left:calc(50% - 5px);border:5px solid transparent;border-top:6px solid var(--c)}
.fc-res b{color:var(--c)}
.fc-res.all{grid-column:1/-1}
.fc-s{display:block;color:var(--mute);font-size:12.5px}
.fc-mini{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.fc-mini div{border-radius:8px;background:var(--paper);padding:4px 6px}
.fc-hal{margin:20px auto 0;max-width:640px;border:2px solid var(--noteb);background:var(--note);border-radius:12px;padding:9px 14px;text-align:center;line-height:1.55}
.fc-hal::before{content:"⚖️ למעשה";display:block;font:700 13px Heebo,sans-serif;color:light-dark(#8a6512,#e9c77a)}
.fc-link{display:block;text-align:center;font-size:13px;color:var(--mute);margin-top:10px}
.fc-gate .fc-res{margin-top:22px}.fc-gate+.fc-fork,.fc-q2{margin-top:22px}
@media(max-width:560px){.fc{padding:14px 8px 16px}.fc-who{font-size:15.5px}.fc-why{display:none}.fc-res,.fc-case span{font-size:13.5px}.fc-fork,.fc-nm{column-gap:7px}.fc-mini{grid-template-columns:1fr}}
@media print{.fc{break-inside:avoid}}
/*FC-END*/
"""

def md(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)

def res(r, c, extra=''):
    if isinstance(r, list):  # split box
        inner = ''.join(f'<div>{md(x)}</div>' for x in r)
        return f'<div class="fc-res c{c}{extra}"><div class="fc-mini">{inner}</div></div>'
    main, _, src = r.partition('||')
    s = f'<span class="fc-s">{md(src.strip())}</span>' if src.strip() else ''
    return f'<div class="fc-res c{c}{extra}">{md(main.strip())}{s}</div>'

def op(o, c):
    tag = f'<span class="fc-tag">{md(o["tag"])}</span>' if o.get('tag') else ''
    who = f'<span class="fc-who">{md(o["who"])}</span>' if o.get('who') else ''
    why = f'<span class="fc-why">{md(o["why"])}</span>' if o.get('why') else ''
    return f'<div class="fc-op c{c}">{tag}{who}<span class="fc-view">{md(o["view"])}</span>{why}</div>'

def chart(ch, i):
    out = [f'<figure class="fc" data-fc="{i}"><figcaption class="fc-cap"><b>תרשים {i}</b><span>{md(ch["title"])}</span></figcaption>']
    qs = f'<small>{md(ch["qs"])}</small>' if ch.get('qs') else ''
    out.append(f'<div class="fc-q">{md(ch["q"])}{qs}</div>')
    if ch.get('gate'):
        g = ch['gate']
        out.append(f'<div class="fc-fork fc-gate" style="--n:{len(g)}">')
        for o in g:
            c = o.get('c', 'c')
            out.append(f'<div class="fc-br">{op(o, c)}{res(o["res"], c) if o.get("res") else ""}</div>')
        out.append('</div>')
    if ch.get('q2'):
        out.append(f'<div class="fc-q fc-q2">{md(ch["q2"])}</div>')
    ops = ch.get('ops', [])
    n = len(ops)
    cols = [o.get('c', 'abc'[k]) for k, o in enumerate(ops)]
    if ops:
        out.append(f'<div class="fc-fork" style="--n:{n}">' + ''.join(f'<div class="fc-br">{op(o, cols[k])}</div>' for k, o in enumerate(ops)) + '</div>')
    if ch.get('cases'):
        out.append(f'<div class="fc-nm" style="--n:{n}"><div class="fc-nmh">🔀 נפקא מינה</div>')
        for cs in ch['cases']:
            out.append(f'<div class="fc-case"><span>{md(cs["t"])}</span></div>')
            if 'all' in cs:
                out.append(res(cs['all'], cs.get('c', 'c'), ' all'))
            else:
                assert len(cs['r']) == n, (ch['title'], cs['t'])
                out += [res(r, cols[k]) for k, r in enumerate(cs['r'])]
        out.append('</div>')
    if ch.get('hal'):
        out.append(f'<div class="fc-hal">{md(ch["hal"])}</div>')
    if ch.get('link'):
        out.append(f'<span class="fc-link">{md(ch["link"])}</span>')
    out.append('</figure>')
    return '\n'.join(out)

def main(page, ddir):
    s = open(page, encoding='utf-8').read()
    s = re.sub(r'\n?/\*FC-START.*?/\*FC-END\*/\n?', '\n', s, flags=re.S)
    s = re.sub(r'\n?<figure class="fc".*?</figure>', '', s, flags=re.S)
    s = s.replace('</style>', CSS + '</style>', 1)
    done = []
    for f in sorted(glob.glob(ddir + '/u*.json'), key=lambda x: int(re.search(r'u(\d+)', x).group(1))):
        n = int(re.search(r'u(\d+)', f).group(1))
        charts = json.load(open(f, encoding='utf-8'))
        a = s.find(f'<article id="s{n}"'); b = s.find('</article>', a)
        art = s[a:b]
        # insert in reverse order of position so offsets stay valid
        items = []
        for i, ch in enumerate(charts, 1):
            hs = [m for m in re.finditer(r'<h2>(.*?)</h2>', art) if ch['sec'] in m.group(1)]
            assert hs, (n, ch['sec'])
            h = hs[0]
            nxt = art.find('<h2>', h.end())
            if nxt == -1: nxt = art.find('<section class="hx"');
            if nxt == -1: nxt = art.rfind('</div>')
            items.append((nxt, i, chart(ch, i)))
        # same insertion point: keep chart order
        for pos, i, htmlc in sorted(items, key=lambda x: (x[0], x[1]), reverse=True):
            art = art[:pos] + htmlc + '\n' + art[pos:]
        s = s[:a] + art + s[b:]
        done.append(n)
    open(page, 'w', encoding='utf-8').write(s)
    print('charts in units', done, 'total figures', s.count('<figure class="fc"'))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
