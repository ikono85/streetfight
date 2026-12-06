"""Images de contrôle des persos dans le studio (corps entier, visage de face et de 3/4, mains, dos).
Usage : python3 tests/extra/portrait.py <préfixe>  -> /home/claude/shots/<préfixe>_<vue>.png et une planche <préfixe>_planche.png"""
import asyncio,shutil,http.server,threading,functools,sys,os
from playwright.async_api import async_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
PRE=sys.argv[1] if len(sys.argv)>1 else 'p';OUT='/home/claude/shots';os.makedirs(OUT,exist_ok=True)
VIEWS=[('corps',dict(part='pel',dist=2.4,h=.25,ly=.15,ng=1)),('visage',dict(part='head',dist=.5,h=.01,ng=1)),('visage34',dict(part='head',dist=.5,h=.03,ang=.75,ng=1)),
       ('profil',dict(part='head',dist=.55,h=.02,ang=1.57,ng=1)),('garde',dict(part='tor',dist=1.25,h=.25,ly=.15,ang=.35)),('main',dict(part='laR',off=[0,-.2,0],dist=.3,h=.04,ang=.5)),('dos',dict(part='tor',dist=1.6,h=.2,ang=3.14,ng=1)),('oreille',dict(part='head',dist=.3,h=.02,ang=1.45,ng=1)),('pieds',dict(part='llR',off=[0,-.17,.05],dist=.6,h=.25,ang=.6,ng=1))]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':640,'height':640});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test&hq');await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(2500)
    await pg.click('[data-act=perso]');await pg.wait_for_timeout(400)
    await pg.add_style_tag(content="#panel .card{visibility:hidden!important}#panel{background:none!important}#hud,#fps,#start{display:none!important}")
    tiles=[]
    for f in (0,1):
      await pg.evaluate(f"document.querySelector('#persoWho [data-f=\"{f}\"]').click()");await pg.wait_for_timeout(600)
      for name,c in VIEWS:
        c=dict(c,f=f);await pg.evaluate(f"window.__cam={c!r}".replace("'",'"'));await pg.wait_for_timeout(1600 if name=='garde' else 900)
        path=f'{OUT}/{PRE}_{f}_{name}.png';await pg.screenshot(path=path);tiles.append(Image.open(path).resize((320,320)))
      await pg.evaluate("window.__cam=null")
    W=len(VIEWS);S=Image.new('RGB',(320*W,640))
    for i,t in enumerate(tiles):S.paste(t,((i%W)*320,(i//W)*320))
    S.save(f'{OUT}/{PRE}_planche.png');print('ok',f'{OUT}/{PRE}_planche.png','errs',errs[:3])
    await b.close()
asyncio.run(main())
