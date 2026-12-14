const { chromium } = require('playwright');
const path=require('path');(async()=>{
const out=process.argv[2]; const times=process.argv.slice(3).map(Number);
const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.log('CONSOLE',m.type(),m.text())});
p.on('pageerror',e=>console.log('PAGEERROR',e.message));
await p.goto('file://'+path.resolve('index.html'));
await p.evaluate(()=>window.READY);
for(const t of times){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:`${out}/f_${String(t).padStart(6,'0')}.jpg`,type:'jpeg',quality:80});}
await b.close();
})();
