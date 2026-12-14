"""Render the 'End of July' view as a standalone shareable JPEG (1600x1200 CSS px at 2x)."""
import asyncio, json
from playwright.async_api import async_playwright

D = json.load(open('/home/claude/map/map_data.json'))
T = D['totals']['final']
W, H = 1600, 1200

CSS = """
html,body{width:%dpx;height:%dpx;overflow:hidden;background:#fff}
.top,aside,.leaflet-control-zoom,.leaflet-control-attribution{display:none!important}
.wrap{display:block!important;border:0!important;max-width:none!important}
#map{position:absolute!important;left:0;top:196px;width:%dpx!important;height:%dpx!important;max-height:none!important}
#hdr{position:absolute;left:0;top:0;width:100%%;height:196px;padding:22px 40px 0;background:#fff;border-bottom:1px solid #ddd5c8}
#hdr h1{font:700 48px/1.05 Alegreya,Georgia,serif;margin:0;color:#1b1714}
#hdr p{font:400 20px/1.35 "Source Sans 3",sans-serif;color:#6b635a;margin:10px 0 0;max-width:1300px}
#leg{display:flex;flex-wrap:wrap;align-items:center;gap:6px 22px;margin-top:14px;font:400 17px/1.2 "Source Sans 3",sans-serif;color:#1b1714}
#leg .r{display:flex;align-items:center;gap:7px}
#leg i{width:16px;height:16px;border-radius:50%%;flex:none;border:1px solid rgba(0,0,0,.35)}
#leg b{font-variant-numeric:tabular-nums;font-weight:600}
#leg .rw{display:flex;align-items:center;gap:8px;margin-left:auto;font-size:15px;color:#6b635a}
#leg .ramp{width:150px;height:12px;border-radius:3px;background:linear-gradient(90deg,#1f4e8c,#7a3e96,#b8322a)}
#ftr{position:absolute;left:0;bottom:0;width:100%%;height:42px;background:#fff;border-top:1px solid #ddd5c8;padding:10px 40px;
     font:400 14.5px "Source Sans 3",sans-serif;color:#6b635a;display:flex;justify-content:space-between}
""" % (W, H, W, H - 196 - 42)

def row(col, label, n, hollow=False):
    st = f'background:{col}' if not hollow else 'background:transparent;border:1.5px solid #8c7f6c'
    return f'<div class="r"><i style="{st}"></i>{label} <b>{n}</b></div>'

LEG = (row('#1f4e8c', 'With Cyril of Alexandria', T['cyril'])
       + row('#5fa3d9', 'Protested in June, then joined Cyril', T['switched'])
       + row('#b8322a', 'With John of Antioch', T['john'])
       + row('#9c958c', 'No final record', T['none'])
       + row('#111111', 'Nestorius', T['nestorius'])
       + row('', 'See that sent no one', len(D['absent']), hollow=True)
       + '<div class="rw">Provinces: all Cyril <span class="ramp"></span> all John</div>')

HDR = ('<h1>Ephesus, 431: Syria went with John, almost everyone else with Cyril</h1>'
       '<p>Where the bishops of the Third Ecumenical Council stood at the end of July 431. Each dot is a bishop\'s see; '
       'provinces are shaded by their bishops\' balance, like an election results map.</p>')

FTR = ('<span>Bishops: Guillén Pérez de Ploch, <i>Hombres de fe, hombres políticos</i> (2001), from the lists in Schwartz, ACO · '
       'Sees: Pleiades, DARE · Provinces traced from Cplakidas, Wikimedia Commons (CC BY-SA)</span><span>Map: Andrew Damitio</span>')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2, color_scheme='light')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///home/claude/map/ephesus431_map.html#final')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content=CSS)
        await pg.evaluate("""([hdr,leg,ftr]) => {
          for (const [id,html] of [['hdr',hdr],['leg',leg],['ftr',ftr]]) {
            const d=document.createElement('div'); d.id=id; d.innerHTML=html;
            (id==='leg' ? document.getElementById('hdr') : document.body).appendChild(d);
          }
          const m=window.ephMap; m.invalidateSize(); m.setView([36.6, 29.2], 6.25, {animate:false});
        }""", [HDR, LEG, FTR])
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path='/home/claude/out/ephesus431_end_of_july.jpg', type='jpeg', quality=90)
        print('errors:', errs)
        await b.close()

asyncio.run(main())
