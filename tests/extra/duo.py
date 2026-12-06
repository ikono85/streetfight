import asyncio,shutil,http.server,threading,functools,json
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test'
FAKE="""window.__pads=[0,1].map(i=>({id:i?'DualSense Wireless Controller (054c)':'Xbox Wireless Controller (045e)',index:i,connected:true,buttons:Array.from({length:17},()=>({pressed:false,value:0})),axes:[0,0,0,0],vibrationActuator:null}));
Object.defineProperty(navigator,'getGamepads',{value:()=>window.__pads,configurable:true});"""
POS="(()=>{const[A,B]=__game.fighters;return{ax:+A.p.pel.position.x.toFixed(2),bx:+B.p.pel.position.x.toFixed(2),aat:!!A.att,bat:!!B.att,bv:+Math.hypot(B.vdes.x,B.vdes.z).toFixed(2),t:__game.world.time}})()"
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(60)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
    ctx=await b.new_context(viewport={'width':1280,'height':720});await ctx.add_init_script(FAKE)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'Failed to load' not in m.text else None)
    await pg.goto(U);await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({rounds:1,fin:0,jojo:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=duo]').click()");await pg.wait_for_timeout(400)
    st=lambda:pg.evaluate("[document.getElementById('duoMsg').textContent,document.getElementById('duoGo').disabled]")
    print('défaut (clavier + manette 1):',await st())
    await pg.click('[data-k=p1d] [data-v="1"]');await pg.click('[data-k=p2d] [data-v="1"]');print('même manette:',await st())
    await pg.click('[data-k=p2d] [data-v="2"]');print('manette 1 + 2:',await st())
    # repérage : appui sur un bouton de la manette 2
    await pg.evaluate("__pads[1].buttons[0].pressed=true");await pg.wait_for_timeout(150);print('flash manette 2:',await pg.evaluate("document.getElementById('dp1').className"));await pg.evaluate("__pads[1].buttons[0].pressed=false")
    await pg.evaluate("__game.R.setPixelRatio(1)");await pg.screenshot(path='/home/claude/shots/duo_panel.png');await pg.evaluate("__game.R.setPixelRatio(.2)")
    await pg.click('#duoGo');await sim(pg,1)
    print('lancé:',await pg.evaluate("[__game.DUO,__game.PL,__game.state]"))
    s0=await pg.evaluate(POS);await sim(pg,1.2);s1=await pg.evaluate(POS);print('sans input, Dédé (IA coupée) bouge ?',s1['bv'],'bx',s0['bx'],'->',s1['bx'])
    await pg.evaluate("__pads[1].axes[0]=-1;__pads[0].axes[0]=1");await sim(pg,1.0);s2=await pg.evaluate(POS);await pg.evaluate("__pads[1].axes[0]=0;__pads[0].axes[0]=0")
    print('stick: Kévin x',s1['ax'],'->',s2['ax'],' Dédé x',s1['bx'],'->',s2['bx'])
    await pg.evaluate("__pads[1].buttons[2].pressed=true");await pg.wait_for_timeout(120);await pg.evaluate("__pads[1].buttons[2].pressed=false");await pg.wait_for_timeout(60)
    print('manette 2 bouton X → Dédé frappe:',(await pg.evaluate(POS))['bat'],' Kévin:',(await pg.evaluate(POS))['aat'])
    await sim(pg,1.0)
    await pg.evaluate("__pads[0].buttons[3].pressed=true");await pg.wait_for_timeout(120);await pg.evaluate("__pads[0].buttons[3].pressed=false");await pg.wait_for_timeout(60)
    print('manette 1 bouton Y → Kévin frappe:',(await pg.evaluate(POS))['aat'])
    print('aide:',await pg.evaluate("document.getElementById('help').textContent"))
    # ---- deux sur un clavier ----
    await pg.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({rounds:1,fin:0,jojo:0,p1d:0,p2d:0}))");await pg.reload();await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelector('[data-act=duo]').click()");await pg.wait_for_timeout(300);print('clavier+clavier:',await st())
    await pg.click('#duoGo');await sim(pg,1);print('PL',await pg.evaluate("__game.PL"))
    s1=await pg.evaluate(POS);await pg.keyboard.down('KeyD');await pg.keyboard.down('ArrowLeft');await sim(pg,1.0);await pg.keyboard.up('KeyD');await pg.keyboard.up('ArrowLeft');s2=await pg.evaluate(POS)
    print('D / ←: Kévin x',s1['ax'],'->',s2['ax'],' Dédé x',s1['bx'],'->',s2['bx'])
    await pg.keyboard.press('KeyK');await pg.wait_for_timeout(80);print('K → Dédé frappe:',(await pg.evaluate(POS))['bat'])
    await sim(pg,1.0);await pg.keyboard.press('KeyF');await pg.wait_for_timeout(80);print('F → Kévin frappe:',(await pg.evaluate(POS))['aat'])
    await sim(pg,1.0);await pg.keyboard.press('Numpad1');await pg.wait_for_timeout(80);print('Pavé 1 → Dédé frappe:',(await pg.evaluate(POS))['bat'])
    print('aide:',await pg.evaluate("document.getElementById('help').textContent"))
    # fin de match en 2 joueurs
    await pg.evaluate("(()=>{const B=__game.fighters[1];B.takeHit(150,{x:1,y:0,z:0},B.p.head,'head')})()")
    for _ in range(200):
        if await pg.evaluate("!document.getElementById('over').hidden"):break
        await pg.wait_for_timeout(200)
    await pg.evaluate("__game.R.setPixelRatio(1)");await pg.wait_for_timeout(800);await pg.screenshot(path='/home/claude/shots/duo_end.png')
    print('fin:',await pg.evaluate("document.getElementById('oT').textContent"),'|',await pg.evaluate("document.querySelector('.oscore').textContent"))
    print('errs',errs);await b.close()
asyncio.run(main())
