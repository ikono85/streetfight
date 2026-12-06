"""Écran Combattants : ouverture depuis le menu, choix de la garde de Kévin et de Dédé, aperçu en garde derrière le menu."""
import asyncio,shutil,http.server,threading,functools,base64,sys,os
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
SHOT=len(sys.argv)>1
async def main():
  ok=True
  def chk(c,m):
    nonlocal ok;print(('  OK  ' if c else '  ÉCHEC ')+m);ok=ok and c
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':1100,'height':700});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test');await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
    sm=await pg.inner_text('#persoSmall');chk('Kévin : Garde haute' in sm,'menu : '+sm)
    await pg.click('[data-act=perso]');await pg.wait_for_timeout(600)
    chk(await pg.is_visible('section[data-p=perso]'),'écran Combattants ouvert')
    n=await pg.locator('#persoGuard .gcard').count();chk(n==6,f'6 gardes pour Kévin ({n})')
    await pg.locator('#persoGuard .gcard').nth(2).click();await pg.wait_for_timeout(1200)
    st=await pg.evaluate("({g1:JSON.parse(localStorage.getItem('bdr-settings')).g1,gs:__game.fighters[0].gs,guard:__game.fighters[0].guarding,perso:__game.PERSO})")
    chk(st['g1']==2 and st['gs']==2,'Philly shell choisie et appliquée '+str(st));chk(st['guard'],'Kévin montre sa garde derrière le menu')
    st=await pg.evaluate("(()=>{const G=__game;const vis=G.scene.children.filter(o=>o.visible&&!G.STU.keep.has(o)).length;return{on:G.STU.on,autres:vis,dede:Object.values(G.fighters[1].mesh).some(m=>m.visible),kevin:Object.values(G.fighters[0].mesh).every(m=>m.visible)}})()")
    chk(st['on'] and st['autres']==0 and not st['dede'] and st['kevin'],'studio : map et Dédé cachés, Kévin visible '+str(st))
    if SHOT:await pg.screenshot(path='/home/claude/shots/perso_kevin.png')
    n=await pg.locator('#persoSkin .skc').count();chk(n==11,f'peau : 10 teintes + d\'origine ({n})')
    await pg.locator('#persoSkin .skc').nth(9).click();await pg.wait_for_timeout(300)
    st=await pg.evaluate("({sk:JSON.parse(localStorage.getItem('bdr-settings')).sk1,c:__game.fighters[0].skinM.color.getHexString()})");chk(st['sk']==8 and st['c']=='55321f','peau foncée appliquée à Kévin '+str(st))
    if SHOT:await pg.screenshot(path='/home/claude/shots/peau_kevin.png')
    await pg.click('#persoWho [data-f="1"]');await pg.wait_for_timeout(400)
    n=await pg.locator('#persoGuard .gcard').count();chk(n==7,f'Dédé : 6 gardes + au hasard ({n})')
    await pg.locator('#persoGuard .gcard').nth(5).click();await pg.wait_for_timeout(1200)
    st=await pg.evaluate("({g2:JSON.parse(localStorage.getItem('bdr-settings')).g2,gs:__game.fighters[1].gs,guard:__game.fighters[1].guarding})")
    chk(st['g2']==5 and st['gs']==5 and st['guard'],'Dédé : mains basses '+str(st))
    st=await pg.evaluate("({kev:Object.values(__game.fighters[0].mesh).some(m=>m.visible),dede:Object.values(__game.fighters[1].mesh).every(m=>m.visible)})");chk(not st['kev'] and st['dede'],'studio : on voit Dédé seul '+str(st))
    if SHOT:await pg.screenshot(path='/home/claude/shots/perso_dede.png')
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(500)
    st=await pg.evaluate("({perso:__game.PERSO,stu:__game.STU.on,vis:__game.scene.children.filter(o=>o.visible).length,dede:Object.values(__game.fighters[1].mesh).every(m=>m.visible)})");chk(not st['perso'] and not st['stu'] and st['vis']>50 and st['dede'],'fermé avec Échap : la map revient '+str(st))
    sm=await pg.inner_text('#persoSmall');chk('Philly shell' in sm and 'Mains basses' in sm,'menu à jour : '+sm)
    await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('[data-act=fight]').click()");await pg.wait_for_timeout(2500)
    st=await pg.evaluate("__game.fighters.map(f=>f.gs)");chk(st==[2,5],'en combat : gardes gardées '+str(st))
    st=await pg.evaluate("__game.fighters.map(f=>f.skinM.color.getHexString())");chk(st[0]=='55321f','en combat : peau gardée '+str(st))
    await pg.reload();await pg.wait_for_timeout(1800);st=await pg.evaluate("__game.fighters[0].skinM.color.getHexString()");chk(st=='55321f','après rechargement : peau gardée '+st)
    chk(not errs,'aucune erreur JS '+str(errs[:3]))
    await b.close()
  print('RÉSULTAT :','tout est bon' if ok else 'il y a des échecs')
asyncio.run(main())
