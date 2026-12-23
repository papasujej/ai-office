// Headless Chrome capture for the cartoon engine. One JSON job file in, one JSON line per event out.
import http from 'node:http';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import crypto from 'node:crypto';import {spawn} from 'node:child_process';import {once} from 'node:events';import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright-core';
const here=path.dirname(fileURLToPath(import.meta.url)),job=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),say=o=>process.stdout.write(JSON.stringify(o)+'\n');
const win=process.platform==='win32',mac=process.platform==='darwin',soft=job.gpu==='software',wait=mac&&!soft?30000:180000,threads=String(mac?6:Math.max(1,Math.min(6,os.cpus().length||4))),pause=ms=>new Promise(k=>setTimeout(k,ms));
const token=crypto.randomBytes(16).toString('hex'),types={'.html':'text/html','.js':'text/javascript','.css':'text/css'},dist=path.join(here,'dist');
let sink=null,fail=null,browser,ff,queue=Promise.resolve();
const server=http.createServer((q,s)=>{let f='',ok=false;try{f=path.join(dist,path.normalize(q.url==='/'?'index.html':decodeURIComponent(q.url.split('?')[0])));ok=f.startsWith(dist+path.sep)&&fs.statSync(f).isFile()}catch{}if(!ok){s.writeHead(204);return s.end()}
 s.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)});
// Minimal WebSocket receiver: masked binary messages in, one-byte acknowledgements out. Loopback only, random path.
server.on('upgrade',(q,sock)=>{if(q.url!=='/'+token){sock.destroy();return}
 sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+crypto.createHash('sha1').update(q.headers['sec-websocket-key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64')+'\r\n\r\n');sock.setNoDelay(true);sock.on('error',()=>{});
 let head=Buffer.alloc(0),msg=null,frame=null; // frame: {fin,op,left,mask,pos}
 const done=b=>{queue=queue.then(()=>sink(b)).then(()=>sock.write(Buffer.from([0x81,1,49]))).catch(e=>{fail=fail||e;sock.write(Buffer.from([0x81,1,48]))})};
 sock.on('data',d=>{while(d.length){
  if(!frame){head=head.length?Buffer.concat([head,d]):d;if(head.length<2)return;const l=head[1]&127,n=2+(l===126?2:l===127?8:0)+4;if(head.length<n)return;
   const len=l===126?head.readUInt16BE(2):l===127?Number(head.readBigUInt64BE(2)):l;frame={fin:head[0]>>7,op:head[0]&15,left:len,mask:Buffer.from(head.subarray(n-4,n)),pos:0};d=head.subarray(n);head=Buffer.alloc(0);if(frame.op===8){sock.end();return}if(frame.op===2||!msg)msg={parts:[]}}
  const c=d.subarray(0,frame.left);if(c.length){const o=Buffer.allocUnsafe(c.length);unmask(c,o,frame.mask,frame.pos);frame.pos+=c.length;frame.left-=c.length;msg.parts.push(o)}d=d.subarray(c.length);
  if(!frame.left){if(frame.fin&&frame.op!==9&&frame.op!==10){const m=msg;msg=null;done(m.parts)}frame=null}else return}})});
function unmask(a,o,m,p){const k=[m[p&3],m[p+1&3],m[p+2&3],m[p+3&3]];if((k[0]|k[1]|k[2]|k[3])===0){a.copy(o);return}
 // word-wise XOR when both views are aligned, bytes otherwise
 let i=0;const n=a.length;if(((a.byteOffset|o.byteOffset)&3)===0){const w=n>>2,x=new Uint32Array(a.buffer,a.byteOffset,w),y=new Uint32Array(o.buffer,o.byteOffset,w),v=(k[0]|k[1]<<8|k[2]<<16|k[3]<<24)>>>0;for(let j=0;j<w;j++)y[j]=x[j]^v;i=w<<2}
 for(;i<n;i++)o[i]=a[i]^k[i&3]}
const color=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'];
function encoder(args){const p=spawn(job.ffmpeg||'ffmpeg',['-v','error','-y',...args],{stdio:['pipe','ignore','pipe'],windowsHide:true});let err='';p.stderr.on('data',d=>err+=d);p.stdin.on('error',()=>{});p.done=once(p,'close').then(([c])=>{if(c)throw Error('ffmpeg: '+err.slice(-500))},e=>{throw Error('FFmpeg could not be started ('+e.message+')')});p.done.catch(()=>{});
 p.push=async parts=>{if(p.exitCode!==null)throw Error('ffmpeg stopped: '+err.slice(-500));let ok=true;for(const b of parts)ok=p.stdin.write(b);if(!ok)await Promise.race([once(p.stdin,'drain'),p.done])};return ff=p}
// Windows can refuse a rename for a moment while a virus scanner or player has the file open.
async function move(a,b){for(let i=0;;i++)try{return fs.renameSync(a,b)}catch(e){if(!win||i>50||!['EPERM','EACCES','EBUSY'].includes(e.code))throw e;await pause(100)}}
let ending=false,temp=null;
async function stop(code){if(ending)return;ending=true;try{if(code&&ff&&ff.exitCode===null)ff.kill()}catch{}try{await Promise.race([browser?.close(),pause(10000)])}catch{}if(temp)try{fs.rmSync(temp,{recursive:true,force:true,maxRetries:3})}catch{}server.close();process.exit(code)}
process.on('SIGTERM',()=>stop(143));process.on('SIGINT',()=>stop(130));process.stdout.on('error',()=>stop(1));
// If the studio goes away, do not keep rendering for nobody. A Mac changes the parent id, Windows keeps the old one, so also ask whether it still runs.
const alive=pid=>{try{process.kill(pid,0);return true}catch(e){return e.code!=='ESRCH'}};
const parent=process.ppid;setInterval(()=>{if(process.ppid!==parent||!alive(parent))stop(1)},2000).unref();
// Windows stops the engine by force, so the browser cannot tidy up. Each run gets its own temporary folder and the next run removes what is left.
if(win)try{const base=path.join(os.tmpdir(),'ai-office-engine');fs.mkdirSync(base,{recursive:true});for(const d of fs.readdirSync(base))if(/^\d+$/.test(d)&&!alive(+d))try{fs.rmSync(path.join(base,d),{recursive:true,force:true})}catch{}
 const own=path.join(base,String(process.pid));fs.mkdirSync(own,{recursive:true});process.env.TEMP=process.env.TMP=temp=own}catch{}
// Drawing on the graphics chip is the normal way. Software drawing gives the same scenes without one, very slowly, and only when the job asks for it.
const angle=job.angle?job.angle:soft?(win?['--use-angle=d3d11-warp']:['--use-angle=swiftshader','--enable-unsafe-swiftshader']):[win?'--use-angle=d3d11':mac?'--use-angle=metal':'--use-angle=default'];
const noGpu=why=>soft?`Drawing without a graphics chip did not start (${why}). Update Chrome or Edge, then press Retry.`:win?`The graphics chip in this PC could not be used (${why}). Update the graphics driver from the maker of the PC or graphics card, restart the PC and press Retry. Without a working graphics chip, set AI_OFFICE_SOFTWARE=1 and open AI Office again. Drawing is then very slow.`:`Chrome has no GPU access (${why})`;
try{
 server.listen(0,'127.0.0.1');await once(server,'listening');const host='127.0.0.1:'+server.address().port;
 browser=await chromium.launch({...(job.chrome||mac?{executablePath:job.chrome||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'}:{channel:'chrome'}),headless:true,args:[...angle,'--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling','--disable-renderer-backgrounding','--mute-audio','--no-first-run']});
 const page=await browser.newPage({viewport:{width:540,height:960}}),logs=[];page.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall/i.test(m.text()))logs.push(m.type()+': '+m.text().slice(0,300))});page.on('pageerror',e=>logs.push('error: '+e.message));page.on('crash',()=>{fail=Error('Chrome tab crashed')});
 const broken=new Promise((_,no)=>page.on('pageerror',no));broken.catch(()=>{});
 try{await page.goto('http://'+host+'/',{timeout:wait});await Promise.race([page.waitForFunction('window.engineReady===true',null,{timeout:wait}),broken])}catch(e){throw /WebGL context/i.test(e.message)?Error(noGpu('WebGL did not start')):e}
 const [w,h]=job.size||[1080,1920],ss=job.ss||1,fps=job.fps||30,D=(fn,a)=>page.evaluate(fn,a);
 const gpu=await D(()=>DirectorTimeline.gpu());if(!soft&&/swiftshader|software|llvmpipe|basic render|warp/i.test(gpu))throw Error(noGpu(gpu));await D(u=>DirectorTimeline.connect(u),'ws://'+host+'/'+token);say({event:'ready',gpu});
 if(job.scene){await D(([s,w,h,ss])=>{DirectorTimeline.size(w,h,ss);DirectorTimeline.load(s)},[job.scene,w,h,ss])}
 const check=async()=>{await D(()=>DirectorTimeline.flush());await queue;if(fail)throw fail;const e=await D(()=>DirectorTimeline.errors);const bad=e.concat(logs.filter(l=>l.startsWith('error')));if(bad.length)throw Error('Engine error: '+bad[0])};
 const raw=['-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`];
 if(job.mode==='vocabulary')say({event:'vocabulary',data:await D(()=>DirectorTimeline.vocabulary())});
 if(job.mode==='shots')for(const s of job.shots){ // each shot is its own file so unchanged shots can be reused
  const shot=job.scene.shots[s.index],n=Math.round((shot.end-shot.start)*fps),tmp=s.file+'.part.mp4';
  const e=encoder([...raw,'-r',String(fps),'-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',String(job.crf||15),'-g','30','-bf','0','-threads',threads,...color,'-video_track_timescale','15360',tmp]);sink=b=>e.push(b);
  for(let i=0,b=soft?3:15;i<n;i+=b){const k=Math.min(b,n-i);await D(([t,k,f])=>DirectorTimeline.run(t,k,f),[shot.start+i/fps,k,fps]);if(fail)throw fail;say({event:'frame',shot:s.index,frame:i+k,of:n})}
  await check();e.stdin.end();await e.done;await move(tmp,s.file);say({event:'shot',index:s.index,frames:n})}
 if(job.mode==='stills')for(const s of job.stills){const e=encoder([...raw,'-i','pipe:0','-frames:v','1','-q:v','2',s.file]);sink=b=>e.push(b);await D(([t,o])=>DirectorTimeline.frame(t,o),[s.t,{cover:s.cover||null,captions:!!s.captions}]);await check();e.stdin.end();await e.done;say({event:'still',file:s.file})}
 if(job.mode==='report'){const out=[];for(const q of job.samples){out.push({index:q.index,samples:await D(([i,t])=>DirectorTimeline.report(i,t),[q.index,q.times])});if(fail)throw fail}await check();say({event:'report',shots:out})}
 if(job.mode==='sheet')for(const s of job.sheets){const e=encoder(['-f','rawvideo','-pix_fmt','rgba','-s','1600x1000','-i','pipe:0','-frames:v','1','-q:v','2',s.file]);sink=b=>e.push(b);await D(([d,n])=>DirectorTimeline.sheet(d,n),[s.def,s.name]);await check();e.stdin.end();await e.done;say({event:'still',file:s.file})}
 if(job.mode==='seek'){let last;sink=async b=>{last=Buffer.concat(b)};
  const grab=async(t,fresh)=>{await D(async([t,s])=>{if(s)DirectorTimeline.load(DirectorTimeline.scene);await DirectorTimeline.frame(t);await DirectorTimeline.flush()},[t,fresh]);await queue;return last};
  for(const [k,t] of job.times.entries()){const T0=Date.now(),v={};v.fresh=await grab(t,true);v.again=await grab(t);v.again2=await grab(t);v.fresh2=await grab(t,true);await grab(Math.max(0,t-.5));v.forward=await grab(t);await grab(job.scene.duration*.98);await grab(0);v.backward=await grab(t);v.fresh3=await grab(t,true);v.last=await grab(t);
   const names=Object.keys(v),row={};for(const x of names){fs.writeFileSync(path.join(job.out,`${job.tag}-${k}-${x}.rgba`),v[x]);for(const y of names)if(x<y){const a=v[x],b=v[y];let n=0,m1=0,d=0;for(let i=0;i<a.length;i+=4){let m=0;for(let c=0;c<3;c++)m=Math.max(m,Math.abs(a[i+c]-b[i+c]));if(m)n++;if(m>16)m1++;d=Math.max(d,m)}row[x+'~'+y]=[d,+(n*4/a.length).toFixed(5),+(m1*4/a.length).toFixed(5)]}}
   say({event:'diag',tag:job.tag,t,ms:Date.now()-T0,row})}}
 if(job.mode==='captions'){const y0=Math.round(h*(h>w?.62:.68)/2)*2,y1=Math.round(h*(h>w?.80:.92)/2)*2,n=Math.round(job.scene.duration*fps);
  const e=encoder(['-i',job.input,'-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${y1-y0}`,'-r',String(fps),'-i','pipe:0','-filter_complex',`[1:v]scale=out_color_matrix=bt709,format=yuva420p[c];[0:v][c]overlay=0:${y0}:shortest=1:format=yuv420[v]`,'-map','[v]','-map','0:a?','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-threads',threads,...color,'-c:a','copy','-movflags','+faststart',job.output]);
  let data=null,key='';sink=async b=>{data=b};for(let i=0;i<n;i++){const t=(i+.02)/fps,c=job.scene.cues.find(c=>t>=c.start&&t<c.end),k=c?c.start+'|'+Math.min(5,Math.floor((t-c.start)*fps)):'none';if(k!==key){await D(async([t,a,b])=>{await DirectorTimeline.strip(t,a,b);await DirectorTimeline.flush()},[t,y0,y1]);await queue;key=k}await e.push(data);if(i%60===59)say({event:'frame',frame:i+1,of:n})}
  e.stdin.end();await e.done}
 await check();say({event:'done',warnings:[...new Set(logs)].slice(0,5)});await stop(0)
}catch(e){say({event:'error',message:String(e.message||e).slice(0,900)});await stop(1)}
