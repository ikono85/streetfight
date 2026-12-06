"""Nouvelles captures et réglages : chute + relevé, K.O. tête / ventre, esquive de jambe, échappée du Hell Slammer, styles de garde, Jojo.
Lancer d'abord tests/quick.py (prépare /tmp/sf_test). Option : 'shots' pour des images dans /home/claude/shots."""
import asyncio,shutil,http.server,threading,functools,base64,sys,os
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
SHOT=len(sys.argv)>1;OUT='/home/claude/shots'
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(40)
async def shot(pg,name):
    if not SHOT:return
    os.makedirs(OUT,exist_ok=True)
    d=await pg.evaluate("__game.R.setPixelRatio(1);__game.R.render(__game.scene,__game.cam);const u=__game.R.domElement.toDataURL('image/png');__game.R.setPixelRatio(.2);u")
    open(f'{OUT}/{name}.png','wb').write(base64.b64decode(d.split(',')[1]))
ST="(()=>{const[A,B]=__game.fighters;const f=F=>({hp:Math.round(F.hp),y:+F.p.pel.position.y.toFixed(2),ko:F.ko,pup:F.pup?(Object.entries(__game.CAP).find(([k,v])=>v===F.pup.K)||['autre'])[0]:null,down:+(F.down||0).toFixed(2),bal:+F.bal.toFixed(2)});return[f(A),f(B)]})()"
NAN="__game.fighters.every(F=>F.list.every(({b})=>isFinite(b.position.x)&&isFinite(b.position.y)))"
async def main():
  ok=True
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':640,'height':400});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    async def fresh(jojo=0):
        await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test');await pg.evaluate(f"localStorage.setItem('bdr-settings',JSON.stringify({{fin:0,jojo:{jojo},rain:0}}))");await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1.2)
        await pg.evaluate("document.getElementById('help').style.display='none';document.getElementById('info').style.display='none'")
    def chk(c,msg):
        nonlocal ok
        print(('  OK  ' if c else '  ÉCHEC ')+msg);ok=ok and c
    # 1) chute puis relevé
    await fresh()
    r=await pg.evaluate("(()=>{const B=__game.fighters[1];return __game.fallDown(B,{x:0,y:0,z:-1})})()");chk(r,'chute lancée')
    ys=[];seen=set()
    for i in range(45):
        await sim(pg,.1);s=await pg.evaluate(ST);ys.append(s[1]['y']);seen.add(s[1]['pup'])
        if SHOT and i in(4,12,22):await shot(pg,f'chute_{i}')
    print('   bassin B :',ys[::3],'captures vues',seen)
    chk(min(ys)<.45,'il touche le sol');chk('GETUP' in seen,'il se relève avec la capture');chk(ys[-1]>.85,'debout à la fin (%.2f)'%ys[-1])
    t_sol=sum(1 for y in ys if y<.6)*.1;print('   temps au sol ≈ %.1f s'%t_sol)
    # 2) K.O. tête et ventre
    for kt,part in(('tete','head'),('ventre','tor')):
        await fresh()
        await pg.evaluate(f"(()=>{{window.__koForce='{kt}';const B=__game.fighters[1];B.hp=3;B.takeHit(10,{{x:0,y:0,z:1}},B.p['{part}'],'{part}')}})()")
        s=await pg.evaluate(ST);chk(s[1]['ko'] and s[1]['pup'] in('KOH1','KOH2','KOB'),f'K.O. {kt} joué en capture ({s[1]["pup"]})')
        my=9;off=False
        for i in range(30):
            await sim(pg,.1);s=await pg.evaluate(ST)
            if s[1]['ko']:my=min(my,s[1]['y']);off=off or s[1]['pup'] is None
            if SHOT and i in(5,12):await shot(pg,f'ko_{kt}_{i}')
        chk(my<.45 and off,f'au sol, puis la marionnette s\'éteint (bassin min {my})')
    await pg.evaluate("window.__koForce=null")
    # 3) esquive de jambe
    await fresh()
    await pg.keyboard.down('KeyD')
    for _ in range(80):
        d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
        if d<1.3:break
        await pg.wait_for_timeout(40)
    await pg.keyboard.up('KeyD');await sim(pg,.4)
    r=await pg.evaluate("(()=>{const[A,B]=__game.fighters;B.guarding=true;__game.strike(A,'kick',false);return __game.legCheck(B)})()");chk(r,'esquive de jambe déclenchée par un coup de pied')
    hp0=(await pg.evaluate(ST))[1]['hp'];await sim(pg,.3);await shot(pg,'esquive');await sim(pg,.7);s=await pg.evaluate(ST)
    chk(hp0-s[1]['hp']<=3,f'presque pas de dégâts ({hp0-s[1]["hp"]})');chk(s[1]['pup'] is None and s[1]['y']>.85,'il reste debout')
    # 4) échappée du Hell Slammer (le joueur est la victime)
    await fresh()
    await pg.evaluate("(()=>{const[A,B]=__game.fighters;B.p.pel.position.x=A.p.pel.position.x+0;})()")
    await pg.keyboard.down('KeyD')
    for _ in range(80):
        d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
        if d<1.1:break
        await pg.wait_for_timeout(40)
    await pg.keyboard.up('KeyD');await sim(pg,.3)
    await pg.evaluate("(()=>{const[A,B]=__game.fighters;__game.tdStart(B,A,__game.PUP.HS)})()")
    esc=False
    for i in range(60):
        await pg.evaluate("(()=>{const T=__game.TD();if(T)__game.tdInput(__game.fighters[0],'td')})()");await sim(pg,.05)
        t=await pg.evaluate("(()=>{const T=__game.TD();return T?{fr:Math.round(T.fr),eg:+(T.eg||0).toFixed(2)}:null})()")
        if t is None:esc=True;break
    s=await pg.evaluate(ST);chk(esc and s[0]['hp']==100,f'la victime se dégage avant le retournement ({t}) {s[0]}')
    await sim(pg,1);s=await pg.evaluate(ST);chk(s[0]['y']>.85,'la victime reste debout')
    # sans marteler : le Hell Slammer passe
    await sim(pg,1.5);await pg.evaluate("(()=>{const[A,B]=__game.fighters;A.bal=1;B.bal=1;A.down=0;B.down=0;__game.tdStart(B,A,__game.PUP.HS)})()");await sim(pg,5.5)
    s=await pg.evaluate(ST);chk(s[0]['hp']<100,f'sans marteler, le Hell Slammer passe ({s[0]["hp"]} PV)')
    # 5) styles de garde
    await fresh()
    for i in range(6):
        await pg.evaluate(f"__game.fighters[0].gs={i}");await pg.keyboard.down('KeyH');await sim(pg,.6)
        h=await pg.evaluate("(()=>{const A=__game.fighters[0],p=A.p.pel.position,y=n=>+(A.p[n].position.y-p.y).toFixed(2);return{mainG:y('laL'),mainD:y('laR')}})()")
        print('   garde',await pg.evaluate(f"__game.GSD[{i}]&&['Haute','Peek-a-boo','Philly','Longue','Croisée','Basse'][{i}]"),h)
        await shot(pg,f'garde_{i}');await pg.keyboard.up('KeyH');await sim(pg,.3)
    chk(await pg.evaluate(NAN),'aucun membre perdu (pas de NaN)')
    # 6) garde au repos (sans garde, immobile)
    await sim(pg,1);h=await pg.evaluate("(()=>{const A=__game.fighters[0],p=A.p.pel.position;return +(A.p.laL.position.y-p.y).toFixed(2)})()");print('   repos : avant-bras gauche à',h,'au-dessus du bassin');await shot(pg,'repos')
    chk(h>.2,'garde au repos : mains hautes')
    # 7) Jojo : salves puis pauses
    await fresh(1)
    await pg.keyboard.press('KeyG');sts=[]
    for _ in range(140):
        await sim(pg,.1);sts.append(await pg.evaluate("__game.JJ.st"))
    print('   états de Jojo :',''.join({'rest':'r','watch':'w','throw':'T','pause':'p','empty':'e'}.get(x,'?') for x in sts))
    chk('pause' in sts and 'throw' in sts,'Jojo lance par salves avec des pauses')
    chk(not errs,'aucune erreur JS '+str(errs[:3]))
    await b.close()
  print('RÉSULTAT :','tout est bon' if ok else 'il y a des échecs')
asyncio.run(main())
