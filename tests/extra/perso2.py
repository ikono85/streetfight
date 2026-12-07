"""Écran Combattants, options d'apparence : coupe (courte / rasée / chauve), barbe, couleurs des cheveux, yeux, haut, bas, chaussures,
zoom visage, remise d'origine, sauvegarde. Option 'shots' : images dans /home/claude/shots."""
import asyncio,shutil,http.server,threading,functools,sys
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
    pg=await b.new_page(viewport={'width':1100,'height':760});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'+('&hq' if SHOT else ''));await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1800)
    await pg.click('[data-act=perso]');await pg.wait_for_timeout(500)
    rows={k:await pg.locator(sel).count() for k,sel in [('peau','#persoSkin .skc'),('coupe','#persoHs button'),('cheveux','#persoHc .skc'),('barbe','#persoBd button'),('yeux','#persoEc .skc'),('haut','#persoTc .skc'),('bas','#persoBc .skc'),('chaussures','#persoShc .skc')]}
    chk(rows=={'peau':11,'coupe':4,'cheveux':13,'barbe':3,'yeux':7,'haut':16,'bas':16,'chaussures':16},'toutes les rangées sont là '+str(rows))
    V="(()=>{const F=__game.fighters[SF],H=F.hairParts;return{courte:H.base.visible,rasee:H.buzz.visible,barbe:H.beard.visible,cheveux:F.tint.hair[0][0].color.getHexString(),haut:F.tint.top[0][0].color.getHexString(),bas:F.tint.bot[0][0].color.getHexString(),chaussures:F.tint.shoe[0][0].color.getHexString(),yeux:F.eyes[0].ball.material===F.eyes[1].ball.material?F.eyes[0].ball.material.map.uuid:'?',zoom:__game.STU.zoom}})()"
    st0=await pg.evaluate(V.replace('SF','0'));chk(st0['courte'] and not st0['rasee'] and not st0['barbe'],"Kévin d'origine : cheveux courts, pas de barbe "+str(st0))
    await pg.click('#persoHs [data-v="1"]');await pg.click('#persoBd [data-v="1"]');await pg.click('#persoHc [data-v="4"]');await pg.click('#persoEc [data-v="4"]')
    await pg.wait_for_timeout(1500)
    st=await pg.evaluate(V.replace('SF','0'));chk(not st['courte'] and st['rasee'] and st['barbe'] and st['cheveux']=='c9a060','Kévin : rasé, barbe, blond '+str(st))
    chk(st['yeux']!=st0['yeux'] and st['zoom']==1,'yeux changés et zoom sur le visage')
    if SHOT:await pg.screenshot(path='/home/claude/shots/perso2_visage.png')
    await pg.click('#persoTc [data-v="6"]');await pg.click('#persoBc [data-v="11"]');await pg.click('#persoShc [data-v="0"]');await pg.wait_for_timeout(1500)
    st=await pg.evaluate(V.replace('SF','0'));chk(st['haut']=='2a7bd6' and st['bas']=='1a1a1e' and st['chaussures']=='d8262b' and st['zoom']==0,'haut bleu, bas noir, chaussures rouges, vue corps '+str(st))
    if SHOT:await pg.screenshot(path='/home/claude/shots/perso2_corps.png')
    await pg.click('#persoHs [data-v="2"]');await pg.wait_for_timeout(300);st=await pg.evaluate(V.replace('SF','0'));chk(not st['courte'] and not st['rasee'],'chauve : plus de cheveux')
    # Dédé : sans barbe, cheveux courts
    await pg.click('#persoWho [data-f="1"]');await pg.wait_for_timeout(400);await pg.click('#persoBd [data-v="0"]');await pg.click('#persoHs [data-v="0"]');await pg.wait_for_timeout(1500)
    st=await pg.evaluate(V.replace('SF','1'));chk(st['courte'] and not st['barbe'] and not st['rasee'],'Dédé : cheveux courts, sans barbe '+str(st))
    if SHOT:await pg.screenshot(path='/home/claude/shots/perso2_dede.png')
    # sauvegarde après rechargement, puis remise d'origine
    await pg.reload();await pg.wait_for_timeout(2000)
    st=await pg.evaluate(V.replace('SF','0'));chk(st['rasee'] is False and st['courte'] is False and st['haut']=='2a7bd6','choix gardés après rechargement '+str(st))
    await pg.click('[data-act=perso]');await pg.wait_for_timeout(400);await pg.click('#persoReset');await pg.wait_for_timeout(300)
    st=await pg.evaluate(V.replace('SF','0'));chk(st['courte'] and not st['barbe'] and st['haut']==st0['haut'] and st['cheveux']==st0['cheveux'],"Kévin remis d'origine "+str(st))
    # en combat
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('[data-act=play]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-act=fight]').click()");await pg.wait_for_timeout(2500)
    st=await pg.evaluate(V.replace('SF','1'));chk(st['courte'] and not st['barbe'],'en combat, Dédé garde son apparence '+str(st))
    chk(not errs,'aucune erreur JS '+str(errs[:3]))
    await b.close()
  print('RÉSULTAT :','tout est bon' if ok else 'il y a des échecs')
asyncio.run(main())
