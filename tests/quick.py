"""Tests rapides de Bagarre de Rue (navigateur sans écran, mode ?test).
Usage : python3 tests/quick.py [fight|takedown|police|all]
Prépare une copie locale du jeu (three.js / cannon-es servis depuis node_modules), lance un serveur, joue un scénario
et affiche les erreurs JavaScript + quelques mesures. Il faut : playwright, google-chrome, npm i three@0.160.0 cannon-es@0.20.0."""
import asyncio,os,re,shutil,subprocess,sys,time,http.server,threading,functools
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK=os.environ.get('SF_WORK','/tmp/sf_test')
def prepare():
    os.makedirs(WORK,exist_ok=True)
    nm=os.path.join(WORK,'node_modules')
    if not os.path.isdir(os.path.join(nm,'three')):
        subprocess.run(['npm','i','--prefix',WORK,'three@0.160.0','cannon-es@0.20.0'],check=True,stdout=subprocess.DEVNULL)
    s=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
    s=s.replace('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','/node_modules/three/build/three.module.js')
    s=s.replace('https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js','/node_modules/cannon-es/dist/cannon-es.js')
    s=s.replace('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/','/node_modules/three/examples/jsm/')
    open(os.path.join(WORK,'index.html'),'w',encoding='utf-8').write(s)
    dst=os.path.join(WORK,'assets')
    if os.path.isdir(dst):shutil.rmtree(dst)
    shutil.copytree(os.path.join(ROOT,'assets'),dst)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    h=functools.partial(Q,directory=WORK)
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),h);threading.Thread(target=srv.serve_forever,daemon=True).start();return srv.server_address[1]
async def sim(pg,sec):
    t0=await pg.evaluate('__game.world.time')
    while (await pg.evaluate('__game.world.time'))-t0<sec:await pg.wait_for_timeout(100)
async def run(which):
    from playwright.async_api import async_playwright
    port=serve();url=f'http://127.0.0.1:{port}/index.html?test'
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=shutil.which('google-chrome') or None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
        pg=await b.new_page(viewport={'width':960,'height':540});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
        st=lambda:pg.evaluate("__game.fighters.map(f=>({hp:Math.round(f.hp),y:+f.p.pel.position.y.toFixed(2),ko:f.ko}))")
        for sc in (['fight','takedown','tdrisk','police'] if which=='all' else [which]):
            await pg.goto(url);await pg.wait_for_timeout(1500)
            w0=time.time()
            if sc=='fight':
                await pg.evaluate("document.querySelector('[data-act=fight]').click()");await sim(pg,1)
                for k in ['KeyD','KeyJ','KeyK','KeyL','KeyN','Semicolon','KeyO','KeyU']:
                    await pg.keyboard.down(k);await pg.wait_for_timeout(150);await pg.keyboard.up(k)
                await sim(pg,8)
            elif sc=='takedown':
                await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1)
                await pg.keyboard.down('KeyD')
                for _ in range(200):
                    if await pg.evaluate("Math.hypot(...['x','z'].map(a=>__game.fighters[0].p.pel.position[a]-__game.fighters[1].p.pel.position[a]))")<1.15:break
                    await pg.wait_for_timeout(30)
                await pg.keyboard.up('KeyD');await pg.keyboard.press('KeyF');await sim(pg,3.2)
                for k in ['KeyJ','KeyK','KeyJ']:await pg.keyboard.press(k);await sim(pg,.4)
                await pg.keyboard.press('KeyF');await sim(pg,2)
            elif sc=='tdrisk':
                await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1)
                D="Math.hypot(...['x','z'].map(a=>__game.fighters[0].p.pel.position[a]-__game.fighters[1].p.pel.position[a])).toFixed(2)"
                TDS_="(window.__TD&&__TD())"
                async def reset(d=1.9):
                    await pg.keyboard.press('Backspace');await sim(pg,1.0)
                    await pg.evaluate("d=>{const[A,B]=__game.fighters,dx=(B.p.pel.position.x-d)-A.p.pel.position.x;for(const{b}of A.list)b.position.x+=dx}",d);await sim(pg,.6)
                await reset()
                # 1) réussite depuis 1,9 m : l'élan comble la distance
                await pg.evaluate("__game.fighters[0].p.pel.position.x;0")
                print('  dist départ',await pg.evaluate(D))
                ok=await pg.evaluate("__game.fighters[0].takedown()");await sim(pg,.5)
                print('  1 élan lancé',ok,' TD actif',await pg.evaluate("!!__game.TD()"),' dist',await pg.evaluate(D))
                await sim(pg,2.6)
                for _ in range(8):
                    await pg.keyboard.press('KeyJ');await sim(pg,.45)
                await sim(pg,2)
                print('    après 8 coups : TD',await pg.evaluate("!!__game.TD()"),' persos',await st())
                # 2) sprawl du mannequin
                await reset()
                await pg.evaluate("__game.fighters[0].takedown()");await sim(pg,.15);await pg.evaluate("__game.fighters[1].sprawl()");await sim(pg,.5)
                print('  2 sprawl : TD',await pg.evaluate("!!__game.TD()"),' attaquant bal/down',await pg.evaluate("[__game.fighters[0].bal.toFixed(2),__game.fighters[0].down.toFixed(2)]"),await st())
                await sim(pg,2)
                # 3) esquive latérale -> raté
                await reset()
                await pg.evaluate("__game.fighters[1].dgT.set(0,0,1)");await pg.evaluate("__game.fighters[0].takedown()");await sim(pg,.6)
                print('  3 esquive : TD',await pg.evaluate("!!__game.TD()"),' attaquant down',await pg.evaluate("__game.fighters[0].down.toFixed(2)"),await st())
                await pg.evaluate("__game.fighters[1].dgT.set(0,0,0)");await sim(pg,2)
                # 4) l'IA tente, le joueur sprawl avec G
                await reset()
                await pg.evaluate("__game.fighters[1].takedown()");await sim(pg,.2);await pg.keyboard.press('KeyF');await sim(pg,.5)
                print('  4 joueur sprawl : TD',await pg.evaluate("!!__game.TD()"),' IA down',await pg.evaluate("__game.fighters[1].down.toFixed(2)"),await st())
                await sim(pg,2)
            elif sc=='police':
                await pg.evaluate("document.querySelector('[data-act=train]').click()");await sim(pg,1);await pg.keyboard.press('KeyV');await sim(pg,6)
            print(f'{sc:9s} {time.time()-w0:5.1f}s  état={await pg.evaluate("__game.state")}  persos={await st()}')
        print('erreurs JS :',errs or 'aucune');await b.close()
if __name__=='__main__':
    prepare();asyncio.run(run(sys.argv[1] if len(sys.argv)>1 else 'all'))
