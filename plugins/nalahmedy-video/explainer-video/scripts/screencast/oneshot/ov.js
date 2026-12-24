const fs=require('fs'),path=require('path');
const NV=require(require('path').join(__dirname,'..','..','nv_env.js'));
const pup=NV.puppeteer();
const OUT=(process.env.NV_EDIT_DIR||'.')+'/post/ov/';
const F=fs.readFileSync((process.env.NV_FONT||'')).toString('base64');
const av=fs.readFileSync((process.env.NV_CHANNEL_PHOTO||'')).toString('base64');
const B=NV.brand(process.cwd()),OR=B.acc,CR=B.cream,BE=B.beige,BG=B.bg;
const base=`<meta charset=utf8><style>@font-face{font-family:Kom;src:url(data:font/otf;base64,${F})}*{box-sizing:border-box}html,body{margin:0;background:transparent;font-family:Kom,'Segoe UI Black','Segoe UI'}</style>`;
const isL=t=>/^[A-Za-z0-9+\-]+$/.test(t);
function pageHtml(ws){let h='',i=0;while(i<ws.length){if(isL(ws[i])){let j=i;while(j+1<ws.length&&isL(ws[j+1]))j++;let b='';for(let k=i;k<=j;k++)b+=`<span class=w id=w${k}>${ws[k]}</span>`;h+=`<span class=lat dir=ltr>${b}</span>`;i=j+1}else{h+=`<span class=w id=w${i}>${ws[i]}</span>`;i++}}return h}
const MS=['الواجهة','الشرائط','النص والحركة','التوهج','تغيير السما','اللصق بالجبل','المسح والغبار','عالم 3D','الأدوات المتقدمة','المكتبة','المدفوع','النتيجة'];
const TOOLS=JSON.parse(fs.readFileSync(OUT+'tools.json','utf8'));
(async()=>{
 const b=await pup.launch({executablePath:NV.chrome(),headless:'new',args:['--force-device-scale-factor=1']});
 const p=await b.newPage();
 async function shot(html,w,h,name){await p.setViewport({width:w,height:h});await p.setContent(base+'<div dir=rtl style="width:'+w+'px">'+html+'</div>',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:OUT+name,omitBackground:true,clip:{x:0,y:0,width:w,height:h}})}
 const caps=JSON.parse(fs.readFileSync(OUT+'caps.json','utf8'));const box={};
 await p.setViewport({width:3302,height:220});
 await p.setContent(base+`<style>#s{direction:rtl;width:3302px;height:220px;display:flex;align-items:center;justify-content:center;gap:0;color:${CR};font-size:112px;line-height:1}.w{display:inline-block;padding:18px 26px 34px}.lat{display:inline-flex;direction:ltr;font-family:'Segoe UI Black','Segoe UI';font-size:96px}</style><div id=s></div>`,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 for(const c of caps){const r=await p.evaluate((h)=>{const s=document.getElementById('s');s.innerHTML=h;return [...s.querySelectorAll('.w')].map(e=>{const q=e.getBoundingClientRect();return [+e.id.slice(1),Math.round(q.x),Math.round(q.y),Math.round(q.width),Math.round(q.height)]})},pageHtml(c.words));
  box[c.id]=r;await p.screenshot({path:OUT+'cap_'+c.id+'.png',omitBackground:true,clip:{x:0,y:0,width:3302,height:220}})}
 fs.writeFileSync(OUT+'capbox.json',JSON.stringify(box));
 for(let k=0;k<MS.length;k++){let li='';MS.forEach((m,i)=>{const on=i==k,done=i<k;li+=`<div style="display:flex;align-items:center;gap:18px;padding:16px 8px;color:${on?OR:done?BE:'#6f6a62'};font-size:${on?44:38}px"><div style="width:30px;height:30px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font:900 22px 'Segoe UI';color:${BG};background:${on?OR:done?BE:'transparent'};border:3px solid ${on?OR:done?BE:'#55504a'}">${done?'✓':''}</div><div>${m}</div></div>`});
  await shot(`<div style="width:269px;height:1858px;padding:36px 10px 0 2px;"><div style="color:${CR};font-size:50px;margin:0 8px 30px">المهمة</div>${li}</div>`,269,1858,`rail_${k}.png`)}
 for(const [id,t] of Object.entries(TOOLS)){const st=t.badge=='studio';await shot(`<div style="width:260px;padding:26px 14px;margin:6px 3px;border-radius:30px;background:#201e1c;border:4px solid ${st?OR:'#3a3733'};text-align:center"><div dir=ltr style="font:900 ${t.n.length>=11?34:46}px 'Segoe UI Black','Segoe UI';color:${CR};line-height:1.15">${t.n}</div><div style="margin-top:20px;display:inline-block;padding:12px 30px 18px;border-radius:40px;font-size:42px;background:${st?OR:CR};color:${BG}">${st?'Studio':'مجاني'}</div></div>`,269,310,`tool_${id}.png`)}
 const ava=`data:image/png;base64,${av}`;
 const sub=(state)=>`<div style="width:1460px;height:230px;border-radius:115px;background:${BG}ee;border:4px solid #3a3733;display:flex;align-items:center;gap:38px;padding:0 40px;color:${CR}"><img src="${ava}" style="width:160px;height:160px;border-radius:50%"><div style="flex:1"><div style="font-size:70px">${B.name||'اسمك'}</div><div dir=ltr style="font:600 40px 'Segoe UI';color:#a8a198;text-align:right">${B.handle||''}</div></div><div style="padding:30px 60px 42px;border-radius:70px;font-size:70px;background:${state?'#3a3733':'#ff0000'};color:#fff">${state?'مشترك ✓':'اشتراك'}</div>${state>1?'<div style="font-size:90px">🔔</div>':''}</div>`;
 for(let s=0;s<3;s++)await shot(sub(s),1460,230,`sub${s}.png`);
 const like=(s)=>`<div style="width:900px;height:250px;border-radius:125px;background:${BG}ee;border:4px solid ${s?OR:'#3a3733'};display:flex;align-items:center;justify-content:center;gap:40px;color:${CR};font-size:84px"><div style="font-size:130px;transform:scale(${s?1.2:1})">👍</div><div>${s?'شكرًا لك':'لا تنسى اللايك'}</div></div>`;
 for(let s=0;s<2;s++)await shot(like(s),900,250,`like${s}.png`);
 const vcard=(s)=>`<div style="width:262px;height:560px;margin:2px 3px;border-radius:40px;background:#201e1c;border:4px solid ${OR};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;color:${CR};text-align:center"><img src="${ava}" style="width:170px;height:170px;border-radius:50%"><div style="font-size:50px;line-height:1.2">عجبك الشرح؟</div><div style="padding:20px 26px 28px;border-radius:40px;font-size:48px;background:${s?'#3a3733':'#ff0000'};color:#fff">${s?'مشترك ✓':'اشترك'}</div></div>`;
 for(let s=0;s<2;s++)await shot(vcard(s),269,570,`vcard${s}.png`);
 const end=(s)=>`<div style="width:3840px;height:2160px;background:${BG};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:90px;color:${CR}"><img src="${ava}" style="width:520px;height:520px;border-radius:50%;border:12px solid ${OR}"><div style="font-size:210px">تابعني للمزيد من الشروحات</div><div style="display:flex;gap:70px;align-items:center"><div style="padding:50px 130px 76px;border-radius:120px;background:${s?'#3a3733':'#ff0000'};color:#fff;font-size:130px">${s?'مشترك ✓':'اشتراك'}</div><div style="padding:50px 130px 76px;border-radius:120px;background:${OR};color:${BG};font-size:130px">+ متابعة</div></div><div style="font-size:90px;color:${BE}">والقادم أقوى</div></div>`;
 for(let s=0;s<2;s++)await shot(end(s),3840,2160,`end${s}.png`);
 await b.close();console.log('ok',caps.length)
})();
