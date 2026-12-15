#!/usr/bin/env python3
"""Builds anim/preview.html: every action in anim/*/anim.json, played at its real frame timing,
large (pixelated) and at Touch Bar size (crop x 6..53, y 0..47 shown at 30 pt, smooth)."""
import json, glob, os, html
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'anim')
root = os.path.normpath(root)
groups = {'Face': ['idle', 'happy', 'sad', 'surprised'], 'Head': ['nod', 'look', 'sleep', 'wake'],
          'Effects': ['thinking', 'celebrate', 'camera', 'alert'],
          'Working': ['working', 'working-typing', 'working-coding', 'working-building', 'working-reviewing'],
          'Reactions': ['approved', 'shrug', 'poke', 'listen'], 'Gaze and tasks': ['glance-left', 'glance-right', 'searching', 'sending'],
          'Idle and mood': ['fidget', 'yawn', 'music', 'tired'], 'Hands': ['hello', 'bye', 'coffee', 'facepalm']}
anims = {}
for f in sorted(glob.glob(os.path.join(root, '*', 'anim.json'))):
    a = json.load(open(f)); a['dir'] = os.path.basename(os.path.dirname(f)); anims[a['dir']] = a
order = [n for g in groups.values() for n in g if n in anims] + [n for n in anims if not any(n in g for g in groups.values())]
cards = ''
for n in order:
    a = anims[n]; frames = [{'src': f"{a['dir']}/{fr['file']}", 'ms': fr['ms']} for fr in a['frames']]
    total = sum(fr['ms'] for fr in a['frames'])
    cards += f'''<figure data-frames='{html.escape(json.dumps(frames))}' data-loop="{str(a.get('loop', False)).lower()}">
<div class="big"><img class="px" src="{frames[0]['src']}" width="244" height="244" alt="{n}"></div>
<div class="tb"><div class="crop"><img src="{frames[0]['src']}" alt=""></div><span>{n}</span></div>
<figcaption><b>{n}</b> · {len(frames)} frames · {total/1000:.1f} s · {'loop' if a.get('loop') else 'once'}<span>{html.escape(a.get('notes', ''))}</span></figcaption></figure>'''
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pixel Me Animations</title><style>
:root{{--bg:#f5f5f3;--card:#fff;--ink:#1d1d1f;--muted:#6b6b70;--line:#e6e6e2}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#111113;--card:#1a1a1d;--ink:#ececee;--muted:#8e8e96;--line:#2a2a2f}}}}
:root[data-theme="dark"]{{--bg:#111113;--card:#1a1a1d;--ink:#ececee;--muted:#8e8e96;--line:#2a2a2f}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:36px 16px 64px}} h1{{font-size:24px;font-weight:700;margin:0 0 4px}} .sub{{color:var(--muted);margin:0 0 18px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px;cursor:pointer}}
.big{{background:#000;border-radius:8px}} .px{{image-rendering:pixelated;display:block;width:100%;height:auto}}
.tb{{background:#000;border-radius:6px;margin-top:8px;height:30px;display:flex;align-items:center;gap:8px;padding:0 6px;color:#999;font:11px ui-monospace,Menlo,monospace}}
.crop{{width:30px;height:30px;overflow:hidden;position:relative}} .crop img{{position:absolute;width:38.1px;height:38.1px;left:-3.75px;top:0}}
figcaption{{margin-top:8px}} figcaption span{{display:block;color:var(--muted);font-size:13px}}
</style></head><body><main>
<h1>Pixel you: animations</h1>
<p class="sub">Each card plays at its real frame timing. One-shot actions replay every few seconds; click a card to replay now. Bottom strip: real Touch Bar size and crop.</p>
<div class="grid">{cards}</div></main><script>
document.querySelectorAll('figure').forEach(fig=>{{
  const fr=JSON.parse(fig.dataset.frames), loop=fig.dataset.loop==='true', imgs=fig.querySelectorAll('img'); let i=0, t;
  const show=()=>imgs.forEach(im=>im.src=fr[i].src);
  const step=()=>{{show(); const ms=fr[i].ms; i++; if(i>=fr.length){{ i=0; t=setTimeout(step, loop?ms:ms+1800); }} else t=setTimeout(step, ms);}};
  fig.addEventListener('click',()=>{{clearTimeout(t); i=0; step();}}); step();
}});
</script></body></html>'''
open(os.path.join(root, 'preview.html'), 'w').write(page)
print(f'{len(order)} actions:', ', '.join(order))
