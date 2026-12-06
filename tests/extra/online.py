import asyncio,shutil,http.server,threading,functools
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/tmp/sf_test'));threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE=f'http://127.0.0.1:{srv.server_address[1]}/index.html?test&peerhost=127.0.0.1:9000'
PJ=open('/home/claude/nettest/peerjs.esm.js').read()
POS="(()=>{const[A,B]=__game.fighters;return{ax:+A.p.pel.position.x.toFixed(2),bx:+B.p.pel.position.x.toFixed(2),bat:!!B.att,hp:[Math.round(A.hp),Math.round(B.hp)],st:__game.state}})()"
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(60)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--disable-features=WebRtcHideLocalIpsWithMdns','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])
    pages=[];errs=[]
    for who in ('H','G'):
        ctx=await b.new_context(viewport={'width':960,'height':540})
        await ctx.route('https://cdn.jsdelivr.net/npm/peerjs@1.5.4/+esm',lambda r:r.fulfill(status=200,content_type='application/javascript',body=PJ))
        pg=await ctx.new_page();pg.on('pageerror',lambda e,w=who:errs.append(w+': '+str(e)))
        pg.on('console',lambda m,w=who:errs.append(w+' console: '+m.text) if m.type=='error' and 'Failed to load' not in m.text else None)
        pages.append(pg)
    H,G=pages
    await H.goto(BASE);await H.evaluate("localStorage.setItem('bdr-settings',JSON.stringify({rounds:1,fin:0}))");await H.reload();await H.wait_for_timeout(1500)
    await H.evaluate("document.querySelector('[data-act=play]').click()");await H.evaluate("document.querySelector('[data-act=online]').click()");await H.wait_for_timeout(300)
    await H.click('#onlHost')
    for _ in range(50):
        code=await H.evaluate("document.getElementById('onlShow').textContent")
        if code and '-' not in code and len(code)==5 and 'attente' in await H.evaluate("document.getElementById('onlMsg').textContent"):break
        await H.wait_for_timeout(200)
    print('hôte : code',code,'|',await H.evaluate("document.getElementById('onlMsg').textContent"))
    await G.goto(BASE+'&join='+code);await G.wait_for_timeout(2000)
    print('invité (lien) : panneau',await G.evaluate("document.querySelector('[data-p=online]').classList.contains('on')"),'code pré-rempli',await G.evaluate("document.getElementById('onlCode').value"),'focus',await G.evaluate("document.activeElement.id"))
    await G.click('#onlJoin')
    for _ in range(80):
        if not await H.evaluate("document.getElementById('onlGo').disabled"):break
        await H.wait_for_timeout(250)
    print('hôte :',await H.evaluate("document.getElementById('onlMsg').textContent"))
    print('invité :',await G.evaluate("document.getElementById('onlMsg').textContent"))
    # mauvais code sur une 3e page
    await H.click('#onlGo');await H.wait_for_timeout(2500)
    print('lancé — hôte',await H.evaluate("[__game.state,__game.NETH,__game.DUO]"),'invité',await G.evaluate("[__game.state,__game.NETG,document.getElementById('bt').textContent]"))
    await sim(H,1.0)
    h0=await H.evaluate(POS);g0=await G.evaluate(POS);print('positions  hôte',h0,'\n           invité',g0)
    # l'invité (Dédé) marche vers la gauche
    await G.keyboard.down('KeyA');await sim(H,1.2);await G.keyboard.up('KeyA');await sim(H,.4)
    h1=await H.evaluate(POS);g1=await G.evaluate(POS);print('invité ← : Dédé chez l\'hôte',h0['bx'],'->',h1['bx'],'| chez l\'invité',g0['bx'],'->',g1['bx'])
    # l'invité frappe
    await G.keyboard.press('KeyJ');await H.wait_for_timeout(250);print('invité J → Dédé frappe chez l\'hôte :',(await H.evaluate(POS))['bat'])
    # l'hôte marche
    await H.keyboard.down('KeyD');await sim(H,1.0);await H.keyboard.up('KeyD');await sim(H,.4)
    h2=await H.evaluate(POS);g2=await G.evaluate(POS);print('hôte → : Kévin chez l\'hôte',h1['ax'],'->',h2['ax'],'| chez l\'invité',g2['ax'])
    print('ping invité :',await G.evaluate("document.getElementById('netlbl').textContent"),'| hôte :',await H.evaluate("document.getElementById('netlbl').textContent"))
    print('chrono hôte',await H.evaluate("document.getElementById('clk').textContent"),'invité',await G.evaluate("document.getElementById('clk').textContent"),await G.evaluate("document.getElementById('clk').hidden"))
    # Pause invité ne gèle pas
    await G.keyboard.press('Escape');await G.wait_for_timeout(300);t0=await H.evaluate('__game.world.time');await H.wait_for_timeout(1500);t1=await H.evaluate('__game.world.time')
    print('pause invité : menu visible',await G.evaluate("!document.getElementById('pause').hidden"),'| bouton Recommencer caché',await G.evaluate("document.querySelector('#pause [data-act=restart]').hidden"),'| le jeu continue chez l\'hôte',t1>t0)
    await G.keyboard.press('Escape');await G.wait_for_timeout(200)
    # K.O. de Dédé forcé chez l'hôte
    await H.evaluate("(()=>{const B=__game.fighters[1];B.takeHit(150,{x:1,y:0,z:0},B.p.head,'head')})()")
    for _ in range(150):
        if await G.evaluate("!document.getElementById('over').hidden"):break
        await G.wait_for_timeout(200)
    print('manche : bannière invité',await G.evaluate("document.getElementById('bt').textContent"),'| victoires',await G.evaluate("document.querySelectorAll('.hudw .pl.on').length"))
    print('fin chez l\'invité :',await G.evaluate("[document.getElementById('over').hidden,(document.getElementById('oT')||{}).textContent,[...document.querySelectorAll('#over button')].map(b=>b.dataset.act)]"))
    print('fin chez l\'hôte  :',await H.evaluate("[document.getElementById('over').hidden,(document.getElementById('oT')||{}).textContent,[...document.querySelectorAll('#over button')].map(b=>b.dataset.act)]"))
    await H.evaluate("__game.R.setPixelRatio(1)");await G.evaluate("__game.R.setPixelRatio(1)");await H.wait_for_timeout(600)
    await G.screenshot(path='/home/claude/shots/online_guest_end.png')
    await H.evaluate("document.querySelector('#over [data-act=rematch]').click()");await G.wait_for_timeout(1500)
    print('revanche : invité',await G.evaluate("[__game.state,document.getElementById('over').hidden]"))
    await sim(H,1.5);await G.screenshot(path='/home/claude/shots/online_guest.png');await H.screenshot(path='/home/claude/shots/online_host.png')
    # l'hôte quitte
    await H.evaluate("document.querySelector('#pause [data-act=quit]').click()");await G.wait_for_timeout(1000)
    print('hôte parti → invité :',await G.evaluate("document.getElementById('bt').textContent"));await G.wait_for_timeout(3000)
    print('invité revenu au menu :',await G.evaluate("[__game.state,__game.NET===null]"))
    # mauvais code
    await G.evaluate("document.querySelector('[data-act=play]').click()");await G.evaluate("document.querySelector('[data-act=online]').click()");await G.fill('#onlCode','ZZZZZ');await G.click('#onlJoin')
    for _ in range(40):
        m=await G.evaluate("document.getElementById('onlMsg').textContent")
        if 'Aucune' in m or 'Erreur' in m:break
        await G.wait_for_timeout(250)
    print('mauvais code :',m)
    print('errs',errs[:10]);await b.close()
asyncio.run(main())
