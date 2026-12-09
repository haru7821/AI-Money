const {chromium}=require('playwright'),fs=require('fs'),{execSync}=require('child_process');
(async()=>{const FPS=30,DUR=20,dir='/tmp/claude-0/s/447912206737/scratchpad/frames';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/shorts.html');await p.evaluate(()=>document.fonts.ready);
for(let f=0;f<FPS*DUR;f++){await p.evaluate(t=>render(t),f/FPS);await p.screenshot({path:`${dir}/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();
execSync(`ffmpeg -y -loglevel error -framerate ${FPS} -i ${dir}/f%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart ${__dirname}/shorts_christmas_storybook.mp4`);
console.log('done');})();
