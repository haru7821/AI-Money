// 주문별 개별 링크(서명 토큰) 생성기
// 사용: node storybook/tools/tokens.js init            -> 키쌍 생성 (.private/keys.json), 공개키 출력
//       node storybook/tools/tokens.js make 1 300 BASE  -> 주문번호 1~300 링크 생성 (.private/links.csv)
const fs=require('fs'),path=require('path'),{webcrypto:c}=require('crypto');
const dir=path.join(__dirname,'../../.private'), kf=path.join(dir,'keys.json');
const b64u=b=>Buffer.from(b).toString('base64url');
(async()=>{const [cmd,a,b,base]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
 if(cmd==='init'){const kp=await c.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},true,['sign','verify']);
   const pub=await c.subtle.exportKey('jwk',kp.publicKey),priv=await c.subtle.exportKey('jwk',kp.privateKey);
   fs.writeFileSync(kf,JSON.stringify({pub,priv}));console.log(JSON.stringify({kty:pub.kty,crv:pub.crv,x:pub.x,y:pub.y}));return;}
 if(cmd==='make'){const {priv}=JSON.parse(fs.readFileSync(kf));const key=await c.subtle.importKey('jwk',priv,{name:'ECDSA',namedCurve:'P-256'},false,['sign']);
   const rows=['order_no,link'];for(let i=+a;i<=+b;i++){const no='DH'+String(i).padStart(4,'0');
     const sig=await c.subtle.sign({name:'ECDSA',hash:'SHA-256'},key,new TextEncoder().encode(no));rows.push(`${no},${base}make.html#t=${no}.${b64u(sig)}`);}
   fs.writeFileSync(path.join(dir,'links.csv'),rows.join('\n'));console.log('links:',rows.length-1);}
})();
