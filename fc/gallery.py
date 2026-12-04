#!/usr/bin/env python3
"""Build a page that collects every מחלוקת flowchart of a topic.
usage: gallery.py <topic page> <datadir> <out page> <topic name>
e.g.   gallery.py shabbat.html fc/data shabbat-charts.html "הלכות שבת"  """
import json, re, sys, glob, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import chart, md

page, ddir, out, topic = sys.argv[1:5]
s = open(page, encoding='utf-8').read()
head = s[:s.find('</style>')]
head = re.sub(r'<title>.*?</title>', f'<title>תרשימי מחלוקת – {topic}</title>', head)
logo = re.search(r'<img class="logo"[^>]*>', s).group(0)

# groups and unit titles from the topic page's index
aside = s[s.find('<aside'):s.find('</aside>')]
groups = []
for m in re.finditer(r'<h3>(.*?)</h3><ol>(.*?)</ol>', aside, re.S):
    units = [(int(n), html.unescape(re.sub(r'<[^>]+>', '', t)).strip())
             for n, t in re.findall(r'data-n="(\d+)"><span class="num">\d+</span>(.*?)</a>', m.group(2))]
    groups.append((m.group(1), units))

data = {}
for f in glob.glob(ddir + '/u*.json'):
    data[int(re.search(r'u(\d+)', f).group(1))] = json.load(open(f, encoding='utf-8'))
total = sum(len(v) for v in data.values())

CSS = r"""
.g-top{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:0 0 6px}
.g-top button{font:500 14px Heebo,sans-serif;padding:8px 14px;border-radius:99px;border:1px solid var(--line);background:var(--paper);color:var(--ink);cursor:pointer;min-height:40px}
.g-top button:hover{border-color:var(--blue)}
.g-count{color:var(--mute);font-size:14px}
.g-unit{margin:28px 0 0;scroll-margin-top:16px}
.g-unit>h2{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;font:700 22px/1.3 "Frank Ruhl Libre",serif;margin:0 0 4px}
.g-unit>h2 .num{width:auto;font-size:15px;color:var(--acc)}
.g-unit>h2 a{font:500 14px Heebo,sans-serif;margin-inline-start:auto}
.g-grp{font:700 15px Heebo,sans-serif;color:var(--acc);margin:36px 0 0;padding-bottom:4px;border-bottom:2px solid var(--line)}
details.fcd{border:1px solid var(--line);border-radius:14px;margin:10px 0;background:var(--bg);scroll-margin-top:16px}
details.fcd>summary{list-style:none;cursor:pointer;padding:12px 16px;display:grid;grid-template-columns:auto 1fr auto;gap:4px 12px;align-items:center}
details.fcd>summary::-webkit-details-marker{display:none}
details.fcd>summary:hover{background:var(--paper);border-radius:14px}
details.fcd>summary:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.fcd-n{font:700 13px Heebo,sans-serif;color:#fff;background:var(--acc);border-radius:99px;padding:2px 10px;white-space:nowrap}
.fcd-t{font:700 17px/1.35 "Frank Ruhl Libre",serif}
.fcd-q{grid-column:2/3;color:var(--mute);font-size:14px;line-height:1.45}
.fcd-a{grid-row:1/3;grid-column:3;color:var(--blue);font-size:20px;transition:transform .15s}
details.fcd[open] .fcd-a{transform:rotate(-90deg)}
details.fcd[open]>summary{border-bottom:1px solid var(--line);border-radius:14px 14px 0 0}
details.fcd .fc{margin:0;border:0;border-radius:0 0 14px 14px}
details.fcd .fc-cap{display:none}
.g-idx{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;padding-inline-end:4px}
.g-idx h3{font:700 15px Heebo,sans-serif;color:var(--acc);margin:18px 0 4px}
.g-idx ol{list-style:none;margin:0;padding:0}
.g-idx li a{display:flex;gap:10px;align-items:baseline;padding:7px 8px;border-radius:8px;text-decoration:none;color:var(--ink);line-height:1.35}
.g-idx li a:hover{background:var(--paper)}
.g-list>summary{list-style:none;cursor:pointer;font:700 15px Heebo,sans-serif;color:var(--blue);padding:10px 4px}
.g-list>summary::-webkit-details-marker{display:none}
.g-list>summary::after{content:" ▾"}
@media(min-width:861px){.g-list>summary{display:none}}
.g-idx a .cnt{margin-inline-start:auto;color:var(--mute);font-size:12.5px;flex:none}
@media(max-width:860px){.wrap{grid-template-columns:1fr}.g-idx{position:static;max-height:none}.g-idx ol{columns:2;column-gap:12px}}
@media(max-width:520px){.g-idx ol{columns:1}details.fcd>summary{padding:10px 12px}}
"""

idx, body = [], []
for g, units in groups:
    us = [(n, t) for n, t in units if n in data]
    if not us: continue
    idx.append(f'<h3>{html.escape(g)}</h3><ol>' + ''.join(
        f'<li><a href="#u{n}"><span class="num">{n}</span>{html.escape(t)}<span class="cnt">{len(data[n])}</span></a></li>' for n, t in us) + '</ol>')
    body.append(f'<h2 class="g-grp">{html.escape(g)}</h2>')
    for n, t in us:
        body.append(f'<section class="g-unit" id="u{n}"><h2><span class="num">יחידה {n}</span>{html.escape(t)}<a href="{page}#s{n}">לשיעור ←</a></h2>')
        for i, ch in enumerate(data[n], 1):
            fig = chart(ch, i)
            body.append(f'<details class="fcd" id="c{n}-{i}"><summary><span class="fcd-n">תרשים {i}</span>'
                        f'<span class="fcd-t">{md(ch["title"])}</span><span class="fcd-a" aria-hidden="true">‹</span>'
                        f'<span class="fcd-q">{md(ch["q"])}</span></summary>{fig}</details>')
        body.append('</section>')

JS = r"""
if(matchMedia('(max-width:860px)').matches)document.getElementById('gl').open=false;
document.querySelectorAll('.g-idx li a').forEach(a=>a.addEventListener('click',()=>{if(matchMedia('(max-width:860px)').matches)document.getElementById('gl').open=false;}));
const all=[...document.querySelectorAll('details.fcd')];
document.getElementById('openall').onclick=()=>all.forEach(d=>{if(!d.hidden)d.open=true});
document.getElementById('closeall').onclick=()=>all.forEach(d=>d.open=false);
const q=document.getElementById('q'),cnt=document.getElementById('cnt'),empty=document.getElementById('empty');
const norm=t=>t.replace(/[֑-ׇ"'״׳]/g,'').toLowerCase();
const txt=new Map(all.map(d=>[d,norm(d.closest('.g-unit').querySelector('h2').textContent+' '+d.textContent)]));
q.addEventListener('input',()=>{const v=norm(q.value.trim());let k=0;
 all.forEach(d=>{const hit=!v||txt.get(d).includes(v);d.hidden=!hit;if(hit)k++;});
 document.querySelectorAll('.g-unit').forEach(u=>u.hidden=![...u.querySelectorAll('details.fcd')].some(d=>!d.hidden));
 document.querySelectorAll('.g-grp').forEach(h=>{let e=h.nextElementSibling,any=false;while(e&&!e.classList.contains('g-grp')){if(!e.hidden)any=true;e=e.nextElementSibling;}h.hidden=!any;});
 document.querySelectorAll('.g-idx li').forEach(li=>{const u=document.querySelector(li.firstElementChild.getAttribute('href'));li.hidden=u.hidden;});
 document.querySelectorAll('.g-idx h3').forEach(h=>h.hidden=![...h.nextElementSibling.children].some(li=>!li.hidden));
 cnt.textContent=v?'נמצאו: '+k:'%TOTAL% תרשימים';empty.hidden=k>0;});
function fromHash(){const id=decodeURIComponent(location.hash.slice(1));const el=id&&document.getElementById(id);
 if(el&&el.tagName==='DETAILS'){el.open=true;el.scrollIntoView({block:'start'});}}
addEventListener('hashchange',fromHash);fromHash();
all.forEach(d=>d.addEventListener('toggle',()=>{if(d.open)history.replaceState(null,'','#'+d.id)}));
""".replace('%TOTAL%', str(total))

doc = f"""{head}{CSS}</style>
</head>
<body>
<header class="hero">
<div class="brand">{logo}<div>
<a class="home-top" href="index.html">→ כל הנושאים</a>
<h1>תרשימי מחלוקת – {topic}</h1>
<p>כל התרשימים במקום אחד: השאלה, השיטות, הנפקא מינות ו"למעשה". לחצו על תרשים כדי לפתוח אותו.</p>
<a class="ask" href="{page}">← לסיכומים המלאים</a>
</div></div>
</header>
<div class="wrap">
<aside class="g-idx" aria-label="אינדקס התרשימים">
<input class="search" id="q" type="search" placeholder="חיפוש בתרשימים (למשל: לימון, פלטה, חזון איש)" aria-label="חיפוש בתרשימים">
<p class="empty" id="empty" hidden>לא נמצאו תרשימים.</p>
<details class="g-list" id="gl" open><summary>רשימת היחידות</summary>
{''.join(idx)}
</details>
</aside>
<main>
<div class="g-top"><button type="button" id="openall">פתח הכל</button><button type="button" id="closeall">סגור הכל</button><span class="g-count" id="cnt">{total} תרשימים</span></div>
{''.join(body)}
</main>
</div>
<script>{JS}</script>
</body>
</html>
"""
open(out, 'w', encoding='utf-8').write(doc)
print('wrote', out, total, 'charts in', len(data), 'units')
