"""Provocations : choix dans l'écran Combattants (aperçu sur l'estrade), touche en combat, bonus si elle va au bout,
interrompue par un coup, l'IA nargue quand on est au sol. Option 'shots' : images dans /home/claude/shots."""
import asyncio,shutil,http.server,threading,functools,sys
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
    pg=await b.new_page(viewport={'width':1100,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    base=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'+('&hq' if SHOT else '')
    await pg.goto(base);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1800)
    PUP="(()=>{const F=__game.fighters[I];return F.pup&&F.pup.cap&&F.pup.cap.tnt?__game.PROV.indexOf(F.pup.K):-1})()"
    await pg.click('[data-act=perso]');await pg.wait_for_timeout(500)
    n=await pg.locator('#persoPv button').count();chk(n==8,f"8 choix (d'origine, 6 provocations, au hasard) : {n}")
    await pg.click('#persoPv [data-v="4"]');await pg.wait_for_timeout(700)
    st=await pg.evaluate(PUP.replace('I','0'));chk(st==4,f'la salsa se joue sur l\'estrade ({st})')
    if SHOT:
      for i in range(3):await pg.wait_for_timeout(700);await pg.screenshot(path=f'/home/claude/shots/prov_estrade{i}.png')
    sv=await pg.evaluate("JSON.parse(localStorage.getItem('bdr-settings')).pv1");chk(sv==4,'choix gardé')
    # entraînement : touche Y
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1.2)
    await pg.keyboard.press('KeyY');await sim(pg,.3);st=await pg.evaluate(PUP.replace('I','0'));chk(st==4,f'touche Y : provocation lancée ({st})')
    await sim(pg,4);st=await pg.evaluate("(()=>{const A=__game.fighters[0];return{pup:!!A.pup,bonus:+(A.tauntT||0).toFixed(1),y:+A.p.pel.position.y.toFixed(2)}})()")
    chk(not st['pup'] and st['bonus']>0 and st['y']>.85,'finie jusqu\'au bout : bonus de dégâts, toujours debout '+str(st))
    # chaque provocation se joue sans faire tomber le perso
    for i in range(6):
      await pg.evaluate(f"(()=>{{const A=__game.fighters[0];A.bal=1;A.down=0;__game.taunt(A,{i})}})()");await sim(pg,4.2)
      st=await pg.evaluate("(()=>{const A=__game.fighters[0];return{pup:!!A.pup,y:+A.p.pel.position.y.toFixed(2),bal:+A.bal.toFixed(2)}})()")
      chk(not st['pup'] and st['y']>.85,f'{["Viens !","Rage","Salut poli","Danse hip-hop","Salsa","Frime"][i]} : jouée, perso debout {st}')
    # interrompue par un coup
    await pg.evaluate("(()=>{const[A,B]=__game.fighters;for(const{b}of B.list){b.position.x+=A.p.pel.position.x-B.p.pel.position.x+0.0;}})()")
    await pg.keyboard.down('KeyD')
    for _ in range(80):
        d=await pg.evaluate("(()=>{const[A,B]=__game.fighters;return Math.hypot(A.p.pel.position.x-B.p.pel.position.x,A.p.pel.position.z-B.p.pel.position.z)})()")
        if d<1.05:break
        await pg.wait_for_timeout(40)
    await pg.keyboard.up('KeyD');await sim(pg,.4)
    hp0=await pg.evaluate("__game.fighters[0].hp")
    await pg.evaluate("(()=>{const[A,B]=__game.fighters;__game.taunt(A,3)})()");await sim(pg,.25)
    for _ in range(6):
      await pg.evaluate("(()=>{const[A,B]=__game.fighters;if(A.pup)__game.strike(B,'cross',false)})()");await sim(pg,.4)
    st=await pg.evaluate("(()=>{const A=__game.fighters[0];return{pup:!!A.pup,hp:Math.round(A.hp)}})()")
    chk(not st['pup'] and st['hp']<hp0,f'un coup interrompt la provocation ({hp0} → {st["hp"]} PV)')
    # IA : nargue quand on est au sol
    await pg.goto(base);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({jojo:0,rain:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-act=fight]').click()");await sim(pg,3.5)
    nt=0
    for _ in range(100):
      await pg.evaluate("(()=>{const[A,B]=__game.fighters;A.down=Math.max(A.down,1.5);A.bal=0})()");await sim(pg,.25)
      nt=await pg.evaluate("__game.fighters[1].tauntN||0")
      if nt:break
    chk(nt>0,"l'IA nargue quand tu es au sol")
    chk(not errs,'aucune erreur JS '+str(errs[:3]))
    await b.close()
  print('RÉSULTAT :','tout est bon' if ok else 'il y a des échecs')
asyncio.run(main())
