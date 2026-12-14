import asyncio, json
from playwright.async_api import async_playwright
D=json.load(open('map_data.json'))
async def tipat(pg,box,lat,lon):
    pt=await pg.evaluate(f"(()=>{{const p=window.ephMap.latLngToContainerPoint([{lat},{lon}]);return [p.x,p.y]}})()")
    await pg.mouse.move(box['x']+pt[0], box['y']+pt[1]); await pg.wait_for_timeout(350)
    return (await pg.evaluate("Array.from(document.querySelectorAll('.leaflet-tooltip')).map(t=>t.innerText).join(' || ')")).replace('\n',' | ')[:160]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1400,'height':950})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('file:///home/claude/map/ephesus431_map.html'); await pg.wait_for_timeout(2500)
        box=await pg.locator('#map').bounding_box()
        ant=[s for s in D['sees'] if s['see']=='Antioquía' and s['province']=='Siria I'][0]
        print('DOT  ', await tipat(pg,box,ant['lat'],ant['lon']))
        print('PROV (central Anatolia)', await tipat(pg,box,39.3,33.6))
        print('PROV (Egypt delta-ish)', await tipat(pg,box,30.2,30.4))
        await pg.click('button[data-s="jun26"]'); await pg.wait_for_timeout(300)
        print('DOT after stage change', await tipat(pg,box,ant['lat'],ant['lon']))
        await pg.check('input[value=sees]'); await pg.wait_for_timeout(300)
        print('PROV see-based set', await tipat(pg,box,39.3,33.6))
        print('DOT see-based set', await tipat(pg,box,ant['lat'],ant['lon']))
        await pg.uncheck('#tAbs'); await pg.check('#tAbs'); await pg.wait_for_timeout(200)
        print('DOT after absent toggle', await tipat(pg,box,ant['lat'],ant['lon']))
        print('errors',errs); await b.close()
asyncio.run(main())
