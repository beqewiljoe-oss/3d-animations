// node render.js <out folder> [t,t,...]   every second frame of 24 (motion on twos)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const D=__dirname,out=path.resolve(process.argv[2]);fs.mkdirSync(out,{recursive:true});
const T=JSON.parse(fs.readFileSync(D+'/timeline.json'));const w={end:T.total};for(const x of T.words){const k=x.w.toLowerCase().replace(/[^a-z]/g,'');if(!(k in w))w[k]=x.s}
const at=process.argv[3]?process.argv[3].split(',').map(Number):Array.from({length:Math.ceil(T.total*12)},(_,i)=>i/12);
(async()=>{const b=await chromium.launch();const n=process.argv[3]?1:3;await Promise.all([...Array(n).keys()].map(async j=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+D+'/film.html');await p.evaluate(()=>Promise.all([document.fonts.load('40px An'),document.fonts.load('40px Ty')]));
for(let i=j;i<at.length;i+=n){await p.evaluate(([t,w])=>draw(t,w),[at[i],w]);await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.png`})}}));await b.close()})()
