"""Nouveaux persos : yeux qui clignent et suivent l'adversaire, yeux fermés au K.O., bleus posés sur la vraie surface du visage,
couleur de peau (lèvres comprises), casquette du shop (cheveux cachés dessous), pas d'erreur. Option 'shots' : images dans /home/claude/shots."""
import asyncio,shutil,http.server,threading,functools,sys,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
SHOT=len(sys.argv)>1
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(40)
async def main():
  ok=True
  def chk(c,m):
    nonlocal ok;print(('  OK  ' if c else '  ÉCHEC ')+m);ok=ok and c
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':800,'height':560});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    base=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'+('&hq' if SHOT else '')
    await pg.goto(base);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({fin:0,jojo:0,rain:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1)
    st=await pg.evaluate("__game.fighters.map(f=>({yeux:f.eyes&&f.eyes.length,peau:!!f.skinM,levres:!!f.lipM,nez:!!f.noseP,surf:f.surf&&f.surf.head.length}))");chk(all(x['yeux']==2 and x['levres'] and x['surf'] for x in st),'yeux, lèvres et surfaces en place '+str(st))
    # clignements
    mx=0
    for i in range(70):
      await sim(pg,.1);mx=max(mx,await pg.evaluate("Math.max(...__game.fighters.map(f=>f.lidC||0))"))
    chk(mx>.5,f'les persos clignent des yeux (paupière max {mx:.2f})')
    # regard : les yeux de Kévin visent Dédé
    g=await pg.evaluate("(()=>{const[A,B]=__game.fighters,e=A.eyes[0];const w=new __game.THREE.Vector3();e.ball.getWorldDirection(w);const h=A.p.head.position,t=B.p.head.position,d=new __game.THREE.Vector3(t.x-h.x,t.y-h.y,t.z-h.z).normalize();return +w.dot(d).toFixed(2)})()") if await pg.evaluate("!!__game.THREE") else None
    if g is not None:chk(g>.8,f'Kévin regarde Dédé (alignement {g})')
    # bleus sur le visage
    await pg.evaluate("(()=>{const B=__game.fighters[1];for(let i=0;i<6;i++)B.faceHit(14)})()")
    m=await pg.evaluate("""(()=>{const B=__game.fighters[1],g=B.mesh.head,out=[];g.children.forEach(o=>{if(o.isMesh&&o.geometry.type==='CircleGeometry')out.push(+o.position.length().toFixed(3))});return out})()""")
    chk(len(m)>=6 and all(.07<x<.15 and abs(x-.1335)>.0004 for x in m),f'bleus posés sur la vraie surface du visage ({len(m)} marques, distances {m})')
    # K.O. : yeux fermés
    await pg.evaluate("(()=>{const B=__game.fighters[1];B.hp=2;B.takeHit(10,{x:0,y:0,z:1},B.p.head,'head')})()");await sim(pg,.6)
    c=await pg.evaluate("__game.fighters[1].lidC");chk(c>.9,f'yeux fermés au K.O. ({c:.2f})')
    if SHOT:
      await pg.evaluate("window.__cam={f:1,part:'head',dist:.45,h:.05,ang:.3,ng:1}");await pg.wait_for_timeout(1200);await pg.screenshot(path='/home/claude/shots/look_ko.png');await pg.evaluate("window.__cam=null")
    # couleur de peau : les lèvres suivent
    await pg.goto(base);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({fin:0,jojo:0,rain:0,sk1:9}))");await pg.reload();await pg.wait_for_timeout(1800)
    st=await pg.evaluate("(()=>{const A=__game.fighters[0];return{peau:A.skinM.color.getHexString(),levres:A.lipM.color.getHexString()}})()")
    chk(st['peau']=='3c2416' and st['levres']!='3c2416','peau foncée et lèvres assorties '+str(st))
    # casquette : cheveux du dessus cachés
    await pg.evaluate("localStorage.setItem('bdr-shop',JSON.stringify({v:1,cash:0,own:['gucci'],eq:[{head:'gucci'},{}],gift1:1}))");await pg.reload();await pg.wait_for_timeout(2500)
    st=await pg.evaluate("(()=>{const A=__game.fighters[0];return{cap:!!A.capOn,cos:!!(A.cos&&A.cos.head),fur:A.hairTop&&A.hairTop.visible}})()")
    chk(st['cap'] and not st['fur'],'casquette portée, volume des cheveux caché '+str(st))
    if SHOT:
      await pg.click('[data-act=perso]');await pg.wait_for_timeout(300);await pg.add_style_tag(content="#panel .card{visibility:hidden!important}#panel{background:none!important}#start{display:none!important}")
      await pg.evaluate("window.__cam={f:0,part:'head',dist:.6,h:.08,ang:.6,ng:1}");await pg.wait_for_timeout(2500);await pg.screenshot(path='/home/claude/shots/look_casquette.png')
    chk(not errs,'aucune erreur JS '+str(errs[:3]))
    await b.close()
  print('RÉSULTAT :','tout est bon' if ok else 'il y a des échecs')
asyncio.run(main())
