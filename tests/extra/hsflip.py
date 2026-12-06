import asyncio,shutil,http.server,threading,functools,base64,sys
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
SHOT=len(sys.argv)>1
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(40)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':640,'height':400});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test');await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({fin:0,jojo:0,rain:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1)
    await pg.evaluate("document.getElementById('help').style.display='none';document.getElementById('info').style.display='none'")
    await pg.keyboard.down('KeyD')
    for _ in range(80):
        d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
        if d<1.0:break
        await pg.wait_for_timeout(40)
    await pg.keyboard.up('KeyD');await sim(pg,.45);await pg.keyboard.down('KeyH');await sim(pg,.15);await pg.evaluate("__game.doAct('td')");await pg.keyboard.up('KeyH')
    mn=9;k=0;rows=[]
    for _ in range(500):
        r=await pg.evaluate("""(()=>{const T=__game.TD();if(!T)return null;const B=T.V,q=B.p.pel.quaternion,uy=1-2*(q.x*q.x+q.z*q.z),h=B.p.head.position.y,pe=B.p.pel.position.y;
          const K=T.L.V,i=Math.round(T.fr),pu=K.pu[i];return{fr:+T.fr.toFixed(0),uy:+uy.toFixed(2),tete:+h.toFixed(2),bassin:+pe.toFixed(2),voulu:+pu[1].toFixed(2)}})()""")
        if not r:break
        mn=min(mn,r['uy'])
        if 110<=r['fr']<=160 and (not rows or r['fr']-rows[-1]['fr']>=3):rows.append(r)
        if SHOT and k<3 and r['fr']>=[128,134,140][k]:
            d=await pg.evaluate("__game.R.setPixelRatio(1);__game.R.render(__game.scene,__game.cam);const u=__game.R.domElement.toDataURL('image/png');__game.R.setPixelRatio(.2);u")
            open(f'/home/claude/shots/hsflip{k}.png','wb').write(base64.b64decode(d.split(',')[1]));k+=1
        await pg.wait_for_timeout(20)
    for r in rows:print(r)
    print('haut du bassin de B au minimum :',mn,'(capture : -0.81)','errs',errs[:3]);await b.close()
asyncio.run(main())
