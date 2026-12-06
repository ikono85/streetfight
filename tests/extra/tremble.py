"""Mesure le tremblement de chaque garde (secousses des avant-bras, plus petit = plus stable). Usage : python3 tests/extra/tremble.py [perso|train]. Vers 1 : stable ; au-dessus de 10 : ça se voit."""
import asyncio,shutil,http.server,threading,functools,sys,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""(async(gs)=>{const G=__game,F=G.fighters[0];F.gs=gs;const parts=['laL','laR','uaL','uaR','head','tor'];
 await new Promise(r=>setTimeout(r,900));const P={};for(const n of parts)P[n]=[];
 for(let i=0;i<90;i++){await new Promise(r=>requestAnimationFrame(r));for(const n of parts){const p=F.p[n].position;P[n].push([p.x,p.y,p.z])}}
 const o={};for(const n of parts){const a=P[n];let s=0,c=0;for(let i=2;i<a.length;i++){const d=Math.hypot(a[i][0]-2*a[i-1][0]+a[i-2][0],a[i][1]-2*a[i-1][1]+a[i-2][1],a[i][2]-2*a[i-1][2]+a[i-2][2]);s+=d;c++}o[n]=+(s/c*1000).toFixed(2)}
 return o})"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':800,'height':500})
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test');await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
    mode=sys.argv[1] if len(sys.argv)>1 else 'perso'
    if mode=='perso':await pg.click('[data-act=perso]')
    else:
      await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-act=train]').click()");await pg.wait_for_timeout(1500);await pg.keyboard.down('KeyH')
    await pg.wait_for_timeout(800)
    for gs in range(6):
      r=await pg.evaluate(JS,gs);print(mode,gs,['Haute','Peek','Philly','Longue','Croisée','Basse'][gs],r)
    await b.close()
asyncio.run(main())
