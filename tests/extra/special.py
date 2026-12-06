import asyncio,shutil,http.server,threading,functools,base64
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(40)
async def shot(pg,name):
    d=await pg.evaluate("__game.R.setPixelRatio(1);__game.R.render(__game.scene,__game.cam);const u=__game.R.domElement.toDataURL('image/png');__game.R.setPixelRatio(.2);u")
    open(f'/home/claude/shots/{name}.png','wb').write(base64.b64decode(d.split(',')[1]))
async def approach(pg,dist):
    await pg.evaluate("__game.doAct('restart')");await sim(pg,.8);await pg.keyboard.down('KeyD')
    for _ in range(80):
        d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
        if d<dist:break
        await pg.wait_for_timeout(40)
    await pg.keyboard.up('KeyD');await sim(pg,.45)
ST="(()=>{const[A,B]=__game.fighters;const up=A.p.pel.quaternion.vmult({x:0,y:1,z:0,vmult:0}||null);return 0})()"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    pg=await b.new_page(viewport={'width':640,'height':400});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(U);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({fin:0,jojo:0,rain:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1)
    await pg.evaluate("document.getElementById('help').style.display='none';document.getElementById('info').style.display='none'")
    INFO="(()=>{const[A,B]=__game.fighters;const q=A.p.pel.quaternion,uy=1-2*(q.x*q.x+q.z*q.z);return{uy:+uy.toFixed(2),y:+A.p.pel.position.y.toFixed(2),pup:!!A.pup,att:!!A.att,hit:!!(A.att&&A.att.hit),hpB:Math.round(B.hp),bY:+B.p.pel.position.y.toFixed(2),td:!!__game.TD()}})()"
    for rep in range(2):
        # 1) crochet balancé
        await approach(pg,1.05);hp0=await pg.evaluate("__game.fighters[1].hp")
        await pg.evaluate("__game.doAct('cross')")
        for _ in range(40):
            if not await pg.evaluate("!!__game.fighters[0].att"):break
            await pg.wait_for_timeout(30)
        await pg.evaluate("__game.doAct('hookR')")
        hay=await pg.evaluate("(()=>{const a=__game.fighters[0].att;return !!a&&a.mc===__game.MV.MHAY})()")
        hit=False
        for _ in range(25):
            r=await pg.evaluate(INFO);hit=hit or r['hit'];await pg.wait_for_timeout(40)
        await sim(pg,.4);print('crochet balancé : déclenché',hay,'touché',hit,'dégâts total',round(hp0-await pg.evaluate("__game.fighters[1].hp"),1))
        # 2) Armada
        await approach(pg,1.1);hp0=await pg.evaluate("__game.fighters[1].hp");await pg.keyboard.down('KeyH');await sim(pg,.15);await pg.evaluate("__game.doAct('knee')");await pg.keyboard.up('KeyH')
        hit=False;miny=9;shotd=False
        for _ in range(30):
            r=await pg.evaluate(INFO);hit=hit or r['hit'];miny=min(miny,r['y'])
            if rep==0 and not shotd and await pg.evaluate("(()=>{const a=__game.fighters[0].att;if(!a||!a.mc)return false;const k=a.t*a.mc.sp/a.mc.T;return k>(a.mc.a0+a.mc.a1)/2})()"):await shot(pg,'sp_armada');shotd=True
            await pg.wait_for_timeout(40)
        await sim(pg,.6);print('Armada : touché',hit,'dégâts',round(hp0-await pg.evaluate("__game.fighters[1].hp"),1),'bassin min',miny,'après',await pg.evaluate(INFO))
        # 3) Martelo
        await approach(pg,1.1);hp0=await pg.evaluate("__game.fighters[1].hp");await pg.keyboard.down('KeyH');await sim(pg,.15);await pg.evaluate("__game.doAct('head')");await pg.keyboard.up('KeyH')
        st=await pg.evaluate(INFO);hit=False;minuy=9;shotd=False
        for _ in range(60):
            r=await pg.evaluate(INFO);hit=hit or r['hit'];minuy=min(minuy,r['uy'])
            if rep==0 and not shotd and r['uy']<0:await shot(pg,'sp_martelo');shotd=True
            if not r['pup']:break
            await pg.wait_for_timeout(30)
        await sim(pg,1.2);af=await pg.evaluate(INFO)
        print('Martelo : marionnette',st['pup'],'tête en bas (haut du bassin min)',minuy,'touché',hit,'dégâts',round(hp0-await pg.evaluate("__game.fighters[1].hp"),1),'après 1,2 s',af)
        # 4) Hell Slammer
        await approach(pg,1.0);hp0=await pg.evaluate("__game.fighters[1].hp");await pg.keyboard.down('KeyH');await sim(pg,.15);await pg.evaluate("__game.doAct('td')");await pg.keyboard.up('KeyH')
        hs=await pg.evaluate("(()=>{const T=__game.TD();return !!T&&T.L&&T.L.name})()");t0=await pg.evaluate('__game.world.time');shots=0;bmin=9
        for _ in range(400):
            r=await pg.evaluate(INFO);bmin=min(bmin,r['bY'])
            if rep==0:
                fr=await pg.evaluate("(()=>{const T=__game.TD();return T?T.fr:-1})()")
                if shots==0 and fr>=70:await shot(pg,'sp_hs1');shots=1
                elif shots==1 and fr>=130:await shot(pg,'sp_hs2');shots=2
                elif shots==2 and fr>=150:await shot(pg,'sp_hs3');shots=3
            if not r['td']:break
            await pg.wait_for_timeout(30)
        dur=round(await pg.evaluate('__game.world.time')-t0,2);await sim(pg,.5)
        print('Hell Slammer : lancé',hs,'durée',dur,'s · dégâts',round(hp0-await pg.evaluate("__game.fighters[1].hp"),1),'· bassin de B au plus bas',bmin,'· après',await pg.evaluate(INFO),'bannière',await pg.evaluate("document.getElementById('bt').textContent"))
        await sim(pg,1.5)
    print('errs',errs[:5]);await b.close()
asyncio.run(main())
