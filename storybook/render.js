// 사용법: node render.js orders/sample.json [--previews]
const {chromium}=require('playwright'), fs=require('fs'), path=require('path');
(async()=>{
  const order=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
  const name=path.basename(process.argv[2],'.json');
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:794,height:794},deviceScaleFactor:process.argv.includes('--previews')?1.4:1});
  await p.addInitScript(o=>{window.ORDER=o}, order);
  await p.goto('file://'+path.resolve(__dirname,'book.html')); await p.evaluate(()=>window.READY);
  fs.mkdirSync(path.join(__dirname,'out'),{recursive:true});
  const pdf=path.join(__dirname,'out',`${name}_${order.name}_크리스마스동화.pdf`);
  await p.pdf({path:pdf,width:'210mm',height:'210mm',printBackground:true});
  if(process.argv.includes('--previews')){
    const dir=path.join(__dirname,'out',name+'_pages'); fs.mkdirSync(dir,{recursive:true});
    const els=await p.$$('.page'); for(let i=0;i<els.length;i++) await els[i].screenshot({path:`${dir}/p${String(i).padStart(2,'0')}.png`});
  }
  await b.close(); console.log('PDF:',pdf);
})();
