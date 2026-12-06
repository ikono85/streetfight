import asyncio,shutil,http.server,threading,functools,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(50)
MOVES=[('jab',0),('cross',0),('hookL',0),('hookR',0),('jab',1),('cross',1),('hookL',1),('hookR',1),('kick',0),('high',0),('kick',1),('high',1)]
NAMES={('jab',0):'jab (gauche)',('cross',0):'direct (droit)',('hookL',0):'crochet gauche',('hookR',0):'crochet droit',('jab',1):'garde+jab = corps gauche',('cross',1):'garde+direct = corps droit',('hookL',1):'garde+crochet G = uppercut gauche',('hookR',1):'garde+crochet D = uppercut droit',('kick',0):'roundhouse au corps',('high',0):'high kick (ancien)',('kick',1):'garde+pied = side kick',('high',1):'garde+high = coup de pied retourné'}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    pg=await b.new_page(viewport={'width':960,'height':540});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(U);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({fin:0,jojo:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1.5)
    res=[]
    for (a,g) in [m for m in MOVES for _ in range(2)]:
        # on replace les deux à 0,95 m face à face, debout, PV pleins
        await pg.evaluate("__game.doAct('restart')");await sim(pg,.8)
        await pg.keyboard.down('KeyD');
        for _ in range(40):
            d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
            if d<1.05:break
            await pg.wait_for_timeout(60)
        await pg.keyboard.up('KeyD');await sim(pg,.4)
        if g:await pg.keyboard.down('KeyH');await sim(pg,.15)
        hp0=await pg.evaluate("__game.fighters[1].hp")
        await pg.evaluate(f"__game.doAct('{a}')")
        st=await pg.evaluate("(()=>{const A=__game.fighters[0];return A.att?{mc:!!A.att.mc,dur:+A.att.dur.toFixed(2),up:A.att.up,body:A.att.body,push:A.att.push,limb:A.att.limb}:null})()")
        mx=0;miny=9;hit=False
        for _ in range(30):
            r=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return{hit:!!(A.att&&A.att.hit),y:A.p.pel.position.y,att:!!A.att,nan:isNaN(A.p.pel.position.x)}})()")
            hit=hit or r['hit'];miny=min(miny,r['y'])
            if r['nan']:errs.append('NaN '+a)
            if not r['att']:break
            await pg.wait_for_timeout(40)
        await sim(pg,.5)
        if g:await pg.keyboard.up('KeyH')
        hp1=await pg.evaluate("__game.fighters[1].hp");ay=await pg.evaluate("__game.fighters[0].p.pel.position.y")
        res.append((NAMES[(a,g)],st,hit,round(hp0-hp1,1),round(miny,2),round(ay,2)))
        await sim(pg,.6)
    for n,st,hit,dm,miny,ay in res:print(f"{n:36s} capture={st and st['mc']} durée={st and st['dur']}s membre={st and st['limb']} touché={hit} dégâts={dm} bassin min={miny} après={ay}")
    print('errs',errs[:5]);await b.close()
asyncio.run(main())
