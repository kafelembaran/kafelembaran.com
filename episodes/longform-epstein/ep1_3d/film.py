import sys,json,base64,subprocess,time,os,asyncio
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mode=sys.argv[1]
subprocess.run(['/home/claude/three/node_modules/.bin/esbuild',HERE+'/'+os.environ.get('WORLD','world2.js'),'--bundle','--format=iife','--outfile=/tmp/w3/world.js','--log-level=error'],check=True,env={**os.environ,'NODE_PATH':'/home/claude/three/node_modules'})
f=lambda n:base64.b64encode(open(HERE+'/../../../video/fonts/'+n,'rb').read()).decode()
html=f"""<meta charset=utf8><style>@font-face{{font-family:Anton;src:url(data:font/ttf;base64,{f('Anton.ttf')})}}@font-face{{font-family:Inter;font-weight:100 900;src:url(data:font/ttf;base64,{f('Inter.ttf')})}}</style><script>window.TIMING={open(HERE+'/timing.json').read()}</script>"""
p0=f'/tmp/w3/i{os.getpid()}.html';open(p0,'w').write(html)
with sync_playwright() as p:
    import glob
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page();pg.on('console',lambda m:print('LOG',m.text[:300],file=sys.stderr));pg.on('pageerror',lambda e:print('ERR',e,file=sys.stderr))
    pg.goto('file://'+p0);pg.evaluate("Promise.all([document.fonts.load('400 40px Anton'),document.fonts.load('700 40px Inter')]).then(()=>1)");pg.add_script_tag(url='world.js');pg.evaluate('window.ready');mk=pg.evaluate('window.marks');print(mk)
    g=lambda t:base64.b64decode(pg.evaluate(f'window.frame({t})').split(',')[1])
    if mode=='still':
        for a in sys.argv[2:]:
            t0=time.time();open(f'/tmp/w3/s{a}.jpg','wb').write(g(float(a)));print(a,round(time.time()-t0,2))
    else:
        k,m=map(int,mode.split('/'));N=int(mk['TOTAL']*30);a,z=N*k//m,N*(k+1)//m;o=f'/tmp/w3/part{k}.mp4'
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,z):ff.stdin.write(g(i/30))
        ff.stdin.close();assert ff.wait()==0;os.rename(o+'.tmp.mp4',o);print('done',k)
    b.close()
