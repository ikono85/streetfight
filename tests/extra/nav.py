import asyncio,shutil,http.server,threading,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
FAKE="""window.__pads=[0].map(i=>({id:'Xbox Wireless Controller (045e)',index:i,connected:true,buttons:Array.from({length:17},()=>({pressed:false,value:0})),axes:[0,0,0,0],vibrationActuator:null}));
Object.defineProperty(navigator,'getGamepads',{value:()=>window.__pads,configurable:true});"""
F="(()=>{const a=document.activeElement;return (a.dataset.act||a.dataset.tab||a.id||a.textContent).slice(0,30)})()"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    ctx=await b.new_context(viewport={'width':1280,'height':720});await ctx.add_init_script(FAKE);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?test');await pg.wait_for_timeout(1800)
    async def pad(i):
        await pg.evaluate(f"__pads[0].buttons[{i}].pressed=true");await pg.wait_for_timeout(90);await pg.evaluate(f"__pads[0].buttons[{i}].pressed=false");await pg.wait_for_timeout(90)
    print('menu principal :',await pg.evaluate("[...document.querySelectorAll('#start .nav button')].filter(b=>b.offsetParent).map(b=>b.dataset.act)"),'focus',await pg.evaluate(F))
    await pg.evaluate("__game.R.setPixelRatio(1)");await pg.wait_for_timeout(700);await pg.screenshot(path='/home/claude/shots/m_main.png')
    await pg.keyboard.press('Enter');await pg.wait_for_timeout(400)
    print('Jouer → sous-menu :',await pg.evaluate("[...document.querySelectorAll('#start .nav button')].filter(b=>b.offsetParent).map(b=>b.dataset.act)"),'focus',await pg.evaluate(F))
    await pg.wait_for_timeout(500);await pg.screenshot(path='/home/claude/shots/m_play.png')
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);print('Échap → retour, focus',await pg.evaluate(F),'| sous-menu caché',await pg.evaluate("document.getElementById('navPlay').hidden"))
    await pg.keyboard.press('ArrowDown');await pg.keyboard.press('ArrowDown');await pg.keyboard.press('ArrowDown');print('↓↓↓ focus',await pg.evaluate(F))
    await pg.keyboard.press('Enter');await pg.wait_for_timeout(500);print('Réglages ouvert, onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"),'focus',await pg.evaluate(F))
    await pg.screenshot(path='/home/claude/shots/m_set_game.png')
    await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(300);print('→ onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"))
    await pg.screenshot(path='/home/claude/shots/m_set_av.png')
    await pad(5);print('RB → onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"),'binds construits',await pg.evaluate("document.querySelectorAll('#binds .brow').length"))
    await pad(5);print('RB → onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"))
    await pad(5);print('RB (boucle) → onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"))
    await pad(4);print('LB → onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"))
    await pad(1);print('B → panneau fermé',await pg.evaluate("document.getElementById('panel').hidden"),'focus',await pg.evaluate(F))
    # manette : sous-menu Jouer puis B
    await pg.keyboard.press('ArrowUp');await pg.keyboard.press('ArrowUp');await pg.keyboard.press('ArrowUp');await pad(0);await pg.wait_for_timeout(300);print('A sur Jouer → focus',await pg.evaluate(F))
    await pad(1);print('B → focus',await pg.evaluate(F))
    # lancer un combat depuis le sous-menu, pause → réglages
    await pg.keyboard.press('Enter');await pg.wait_for_timeout(300);await pg.keyboard.press('Enter');await pg.wait_for_timeout(1500)
    print('combat lancé :',await pg.evaluate("__game.state"))
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);print('pause :',await pg.evaluate("[...document.querySelectorAll('#pause button')].map(b=>b.dataset.act)"))
    await pg.keyboard.press('ArrowDown');await pg.keyboard.press('ArrowDown');await pg.keyboard.press('Enter');await pg.wait_for_timeout(400)
    print('pause → réglages, onglet',await pg.evaluate("document.querySelector('#tabs .on').dataset.tab"))
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(200);print('Échap → focus',await pg.evaluate(F))
    await pg.keyboard.press('ArrowDown');await pg.keyboard.press('Enter');await pg.wait_for_timeout(600);print('Menu principal →',await pg.evaluate("[__game.state,document.getElementById('navMain').hidden]"),'focus',await pg.evaluate(F))
    # shop & duo & maps toujours là
    await pg.keyboard.press('ArrowDown');await pg.keyboard.press('ArrowDown');await pg.keyboard.press('Enter');await pg.wait_for_timeout(400);print('Shop ouvert',await pg.evaluate("document.querySelector('[data-p=shop]').classList.contains('on')&&!document.getElementById('sethead').hidden===false"))
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(200)
    print('errs',errs);await b.close()
asyncio.run(main())
