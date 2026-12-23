import fs from 'node:fs';import path from 'node:path';import {spawnSync} from 'node:child_process';
const scene=JSON.parse(fs.readFileSync('../../diag/scene.json','utf8')),out=path.resolve('../../diag/out');fs.mkdirSync(out,{recursive:true});
const chrome=[process.env.PROGRAMFILES+'\\Google\\Chrome\\Application\\chrome.exe'].find(f=>fs.existsSync(f));
for(const [tag,angle] of [['warp',['--use-angle=d3d11-warp']],['swift',['--use-angle=swiftshader','--enable-unsafe-swiftshader']]]){
 const job={mode:'seek',gpu:'software',chrome,angle,tag,out,scene,size:[270,480],ss:1,times:[.05,.35,.6,.95].map(k=>+(k*scene.duration).toFixed(3))};
 fs.writeFileSync('job.json',JSON.stringify(job));const r=spawnSync(process.execPath,['render.mjs','job.json'],{encoding:'utf8',timeout:1500000});console.log(r.stdout,r.stderr)}
