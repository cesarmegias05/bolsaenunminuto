// Crea los fondos animados (fondos/*.mp4). Solo hace falta si se cambia escenas.html.
// Uso: npm i three three-globe @fontsource-variable/archivo playwright && node generar.js [escena ...] [--foto]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const M=process.env.MODULOS||path.join(__dirname,'node_modules'),SEG=8,FPS=30;
const args=process.argv.slice(2),foto=args.includes('--foto'),lista=args.filter(a=>!a.startsWith('--'));
const todas=['velas','eeuu','europa','asia','oro','petroleo','bitcoin','divisas',
  'toro','oso','muro','calle','amsterdam','barco','doce','bombilla',
  'ajedrez','cabra','reloj','coche','ratonera','chip','balanza',
  'torre','brandeburgo','alcala','fuji','valla',
  'trofeo','cesta','maletin','hucha','pizza','termometro','montana','cohete'];   // desde 'toro', para curiosidades.py y terminos.py
const mime={'.js':'text/javascript','.html':'text/html','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2'};
const s=http.createServer((q,r)=>{const u=q.url.split('?')[0];
  const f=u.startsWith('/three/')?path.join(M,u):u.startsWith('/tex/')?path.join(M,'three-globe/example/img',u.slice(5)):u==='/archivo.woff2'?path.join(__dirname,'../../plantilla/archivo.woff2'):path.join(__dirname,u);
  fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'text/plain'});r.end(d)})});
s.listen(0,async()=>{
  const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const cola=lista.length?lista:todas;
  const uno=async e=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>m.type()==='error'&&console.log(e,m.text()));p.on('pageerror',x=>console.log(e,x.message));
    await p.goto(`http://localhost:${s.address().port}/escenas.html?e=${e}`);await p.waitForFunction('window.listo',null,{timeout:180000});
    const cuadro=async t=>Buffer.from((await p.evaluate(t=>cuadro(t),t)).split(',')[1],'base64');
    if(foto){const t0=Date.now();fs.writeFileSync(`/tmp/${e}.jpg`,await cuadro(.1));console.log(e,Date.now()-t0,'ms')}
    else{const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','27','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p',path.join(__dirname,'..',e+'.mp4')],{stdio:['pipe','inherit','inherit']});
      for(let i=0;i<SEG*FPS;i++)if(!ff.stdin.write(await cuadro(i/(SEG*FPS))))await new Promise(k=>ff.stdin.once('drain',k));
      ff.stdin.end();await new Promise(k=>ff.on('close',k));console.log(e,'listo')}
    await p.close()};
  for(let e;e=cola.shift();)await uno(e);
  await b.close();s.close()});
