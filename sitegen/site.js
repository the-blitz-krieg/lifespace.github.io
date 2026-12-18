{
'use strict';
/* LifeSpace Blinds. One small script, no libraries. Text from data is written with textContent only. */
const d=document,root=d.documentElement,ENV=root.dataset.env,LIVE=ENV==='live'||ENV==='staging',CC=root.dataset.country;
const q=(s,c)=>(c||d).querySelector(s),qa=(s,c)=>Array.from((c||d).querySelectorAll(s));
const store={get(k){try{return window.localStorage.getItem(k)}catch(e){return null}},set(k,v){try{window.localStorage.setItem(k,v)}catch(e){}}};
const push=o=>{try{(window.dataLayer=window.dataLayer||[]).push(o)}catch(e){}};
const okPath=u=>typeof u==='string'&&(/^\/(ca-en|in-en)\/[a-z0-9\-\/]*$/.test(u)||/^#[a-z0-9\-]+$/.test(u));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[’']/g,'').replace(/\bst\.?\s/g,'saint ').replace(/[^a-z0-9]+/g,' ').trim();
const el=(t,c,x)=>{const n=d.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;return n};
const lnk=(h,x,c)=>{const n=el('a',c,x);n.setAttribute('href',h);return n};
/* in the review copy, page links point at files; turn a site path into one */
const hrefFor=u=>{if(ENV!=='preview'||!u||u[0]!=='/')return u;const here=location.pathname.replace(/[^\/]*$/,'');const depth=(root.dataset.depth|0);let up='';for(let i=0;i<depth;i++)up+='../';return up+u.slice(1)+(u.endsWith('/')?'index.html':'')};

/* menus: one open at a time; Escape and outside clicks close them */
const dds=qa('details.dd'),mt=q('.mtog'),nav=q('#menu');
const closeMenu=()=>{if(nav&&nav.classList.contains('open')){nav.classList.remove('open');mt.setAttribute('aria-expanded','false');mt.setAttribute('aria-label','Open menu')}};
dds.forEach(x=>x.addEventListener('toggle',()=>{if(x.open)dds.forEach(y=>{if(y!==x&&!y.contains(x))y.open=false})}));
d.addEventListener('click',e=>{dds.forEach(x=>{if(x.open&&!x.contains(e.target))x.open=false})});
d.addEventListener('keydown',e=>{if(e.key!=='Escape')return;dds.forEach(x=>{if(x.open){const f=x.contains(d.activeElement);x.open=false;if(f)q('summary',x).focus()}});if(nav&&nav.classList.contains('open')){closeMenu();mt.focus()}});
if(mt&&nav){mt.setAttribute('role','button');mt.setAttribute('aria-expanded','false');
 mt.addEventListener('click',e=>{e.preventDefault();const o=nav.classList.toggle('open');mt.setAttribute('aria-expanded',String(o));mt.setAttribute('aria-label',o?'Close menu':'Open menu')});
 qa('a[href^="#"]',nav).forEach(x=>x.addEventListener('click',closeMenu));}

/* measurement: names, emails, phone numbers and messages never go to analytics */
qa('[data-country]').forEach(x=>x.addEventListener('click',()=>{try{d.cookie='ls_country='+x.dataset.country+'; Path=/; Max-Age=31536000; SameSite=Lax; Secure'}catch(e){}push({event:'country_switch',to:x.dataset.country})}));
qa('[data-cta]').forEach(x=>x.addEventListener('click',()=>push({event:'cta_click',cta_location:x.dataset.cta,country:CC})));
qa('[data-wa]').forEach(x=>x.addEventListener('click',()=>push({event:'whatsapp_click',country:CC})));
qa('[data-call]').forEach(x=>x.addEventListener('click',()=>push({event:'click_to_call',country:CC})));

/* the hour switch on the country homes opens at the visitor's own hour */
{const fig=q('.hour');if(fig){const h=new Date().getHours(),id=h>=4&&h<9?'h05':h>=9&&h<14?'h12':h>=14&&h<19?'h16':'h21',r=d.getElementById(id);if(r)r.checked=true;
 qa('.hours input').forEach(i=>i.addEventListener('change',()=>push({event:'hour_switch',hour:i.value})))}}

/* your local page (country homes): Cloudflare adds the visitor's city at the edge; then a place they chose; then the time zone */
{const lt=q('#local-t'),la=q('#local-a');if(lt&&la){
 const set=(t,h,x)=>{lt.textContent=t;if(h&&okPath(h)&&x){la.textContent=x;la.setAttribute('href',hrefFor(h));la.hidden=false}else{la.hidden=true}};
 let saved=null;try{const v=JSON.parse(store.get('ls-area-'+CC)||'null');if(v&&okPath(v.u)&&typeof v.n==='string'&&v.n.length<80)saved=v}catch(e){}
 const g=root.dataset,tz=(()=>{try{return Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){return ''}})();
 const ATL={'America/Halifax':['/ca-en/ns/halifax/','Halifax'],'America/Glace_Bay':['/ca-en/ns/sydney/','Sydney'],'America/Moncton':['/ca-en/nb/moncton/','Moncton'],'America/St_Johns':['/ca-en/nl/st-johns/','St. John’s'],'America/Goose_Bay':['/ca-en/nl/happy-valley-goose-bay/','Happy Valley-Goose Bay']};
 const CAZ=/^America\/(Toronto|Montreal|Vancouver|Edmonton|Winnipeg|Regina|Swift_Current|Whitehorse|Dawson|Dawson_Creek|Fort_Nelson|Creston|Yellowknife|Inuvik|Cambridge_Bay|Rankin_Inlet|Iqaluit|Resolute|Atikokan|Thunder_Bay|Nipigon|Rainy_River|Blanc-Sablon|Pangnirtung)$/;
 const USZ=/^(America\/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Juneau|Sitka|Nome|Adak|Boise|Detroit|Menominee|Metlakatla|Yakutat|Indiana\/.+|Kentucky\/.+|North_Dakota\/.+)|Pacific\/Honolulu)$/;
 let c=(g.geoCountry||'').toUpperCase();if(!c){c=ATL[tz]||CAZ.test(tz)?'CA':/^Asia\/(Kolkata|Calcutta)$/.test(tz)?'IN':tz==='Europe/London'?'GB':USZ.test(tz)?'US':''}
 const home=CC==='ca'?'CA':'IN',region=(g.geoRegion||'').toUpperCase(),mine=CC==='ca'?['NS','NB','PE','NL']:['KL','TN','KA'];
 if(saved)set('Your local page:',saved.u,saved.n);
 else if(okPath(g.localUrl)&&g.localName&&g.localName.length<80)set('Near '+g.localName+'?',g.localUrl,'See blinds and shades in '+g.localName);
 else if(c===home&&CC==='ca'&&ATL[tz]){const m=ATL[tz];set('Near '+m[1]+'?',m[0],'See blinds and shades in '+m[1])}
 else if(c===home&&region&&!mine.includes(region))set(CC==='ca'?'We visit homes in Atlantic Canada for now. Tell us where you are and we’ll let you know when we reach you.':'We visit homes in Kerala, Tamil Nadu and Karnataka for now. Tell us where you are and we’ll let you know when we reach you.','#arrange','Leave your details');
 else if(c==='CA'&&CC==='ca'&&!ATL[tz]&&CAZ.test(tz))set('We visit homes in Atlantic Canada for now. Tell us where you are and we’ll let you know when we reach you.','#arrange','Leave your details');
 else if(c==='IN'&&CC==='ca')set('Looking for LifeSpace in India? We visit homes in Kerala, Tamil Nadu and Karnataka.','/in-en/','LifeSpace India');
 else if(c==='CA'&&CC==='in')set('Looking for LifeSpace in Canada? We visit homes across Atlantic Canada.','/ca-en/','LifeSpace Canada');
 else if(c==='US'||c==='GB')set('LifeSpace in the '+(c==='US'?'United States':'United Kingdom')+' is coming soon. For now we visit homes in Atlantic Canada and South India.');
}}

/* area checker: postal codes (Canada) or PIN codes (India) by province or state, then towns and listed communities */
{const boxes=qa('[data-area-checker]');if(boxes.length){
 const CA_P={A:['Newfoundland and Labrador','/ca-en/nl/'],B:['Nova Scotia','/ca-en/ns/'],C:['Prince Edward Island','/ca-en/pei/'],E:['New Brunswick','/ca-en/nb/']};
 const CA_O={G:'Quebec',H:'Quebec',J:'Quebec',K:'Ontario',L:'Ontario',M:'Ontario',N:'Ontario',P:'Ontario',R:'Manitoba',S:'Saskatchewan',T:'Alberta',V:'British Columbia',X:'the Northwest Territories and Nunavut',Y:'Yukon'};
 const PC=/^([abceghjklmnprstvxy])\d[abceghj-nprstv-z](?:\s?\d[abceghj-nprstv-z]\d)?$/i,PIN=/^[1-9]\d{2}\s?\d{3}$/;
 const IN_P=p=>{const n=+p.slice(0,2);if(n>=67&&n<=69)return['Kerala','/in-en/kl/'];if(n>=60&&n<=64)return['Tamil Nadu','/in-en/tn/'];if(n>=56&&n<=59)return['Karnataka','/in-en/ka/'];return null};
 const FERRY=['/ca-en/nb/grand-manan/','/ca-en/nl/fogo-island/','/ca-en/nl/labrador-city/','/ca-en/nl/happy-valley-goose-bay/'];
 const METRO=['/ca-en/ns/halifax/','/ca-en/ns/dartmouth/','/ca-en/ns/bedford/','/ca-en/ns/sackville/','/ca-en/ns/cole-harbour/'];
 let idx=null,busy=null;
 const prep=a=>a.filter(x=>x&&okPath(x.u)&&typeof x.n==='string').map(x=>{const c=Array.isArray(x.c)?x.c.filter(s=>typeof s==='string'):[],s=Array.isArray(x.s)?x.s.filter(s=>typeof s==='string'):[];return{u:x.u,n:x.n,t:String(x.t||''),nn:norm(x.n),n0:norm(x.n.split(',')[0]),c:c,cn:c.map(norm),sn:s.map(norm)}});
 const load=()=>{if(idx)return Promise.resolve(idx);if(busy)return busy;busy=fetch(hrefFor(root.dataset.areas),{credentials:'same-origin'}).then(r=>{if(!r.ok)throw new Error('index');return r.json()}).then(j=>{idx=prep(Array.isArray(j)?j:[]);return idx}).catch(()=>{idx=[];return idx});return busy};
 const find=s=>{const n=norm(s);if(n.length<2)return null;let e=idx.find(x=>x.nn===n||x.n0===n);if(e)return{e:e,name:e.n};
  for(const x of idx){const i=x.cn.indexOf(n);if(i>-1)return{e:x,name:x.c[i]}}
  e=idx.find(x=>x.sn.includes(n));if(e)return{e:e,name:e.n};
  if(n.length>=3){e=idx.find(x=>x.n0.startsWith(n));if(e)return{e:e,name:e.n};for(const x of idx){const i=x.cn.findIndex(v=>v.startsWith(n));if(i>-1)return{e:x,name:x.c[i]}}}
  return null};
 boxes.forEach(box=>{const f=q('[data-area-form]',box),inp=q('[data-area-q]',box),out=q('[data-area-out]',box);if(!f||!inp||!out)return;
  inp.addEventListener('focus',load,{once:true});
  const show=(lines,links,res)=>{out.replaceChildren();lines.forEach((t,i)=>out.append(el('p',i?'':'y',t)));if(links.length){const r=el('p','row');links.forEach(l=>r.append(l));out.append(r)}push({event:'area_check',area_result:res,country:CC})};
  const arr=()=>lnk(q('#arrange')?'#arrange':hrefFor((CC==='ca'?'/ca-en/':'/in-en/')+'light-study/'),'Arrange a Light Study');
  f.addEventListener('submit',e=>{e.preventDefault();const v=inp.value.trim();if(!v){inp.focus();return}
   load().then(()=>{const pc=v.replace(/\s+/g,' ');
    if(CC==='ca'&&PC.test(pc)){const L=pc[0].toUpperCase();
     if(CA_P[L]){show(['Yes, we visit '+CA_P[L][0]+'.','Add your town to see your local page, or arrange a Light Study now.'],[lnk(hrefFor(CA_P[L][1]),'See '+CA_P[L][0]),arr()],'province');return}
     show(['We don’t visit '+(CA_O[L]||'that area')+' yet. Leave your details and we’ll tell you as soon as we do.'],[arr()],'not_yet');return}
    if(CC==='in'&&PIN.test(pc)){const st=IN_P(pc.replace(/\s/g,''));
     if(st){show(['Yes, we visit '+st[0]+'.','Add your town to see your local page, or arrange a Light Study now.'],[lnk(hrefFor(st[1]),'See '+st[0]),arr()],'province');return}
     show(['We don’t visit that area yet. Leave your details and we’ll tell you as soon as we do.'],[arr()],'not_yet');return}
    const m=find(v);
    if(!m){show(['We couldn’t match that. Try your town’s name, or tell us where you are and we’ll let you know.'],[arr()],'not_found');return}
    const lines=['Yes, we visit '+m.name+'.'],place=m.e.n;
    if(FERRY.includes(m.e.u))lines.push('We plan visits to '+place+' around the ferry or flights and confirm a firm date with you.');
    else if(CC==='ca'&&!METRO.includes(m.e.u)&&m.e.t!=='location-city')lines.push('We visit '+place+' on planned days. We’ll agree a date with you when you get in touch.');
    const see=lnk(hrefFor(m.e.u),'See '+place);see.addEventListener('click',()=>store.set('ls-area-'+CC,JSON.stringify({u:m.e.u,n:place})));
    show(lines,[see,arr()],'yes')})})})}}

/* forms: checked in the browser and again by the server; a honeypot and a minimum time stop simple bots */
{const forms=qa('form[data-form]');if(forms.length){
 const PC=/^[abceghjklmnprstvxy]\d[abceghj-nprstv-z](?:\s?\d[abceghj-nprstv-z]\d)?$/i,PIN=/^[1-9]\d{2}\s?\d{3}$/;
 const M={req:'Please fill this in.',email:'Please check your email address.',phone:CC==='in'?'Please check your phone number, including the country code if you’re abroad.':'Please check your phone number, including the area code.',postal:CC==='in'?'Please check your PIN code.':'Please check your postal code.',many:'Please choose up to 5 photos.',size:'That photo is too large. Please choose one under 10 MB.',total:'Those photos are too large to send together. Please choose fewer or smaller ones.',type:'Please choose a JPG, PNG or HEIC photo.',url:'Please check the address of your website.'};
 const utm=(()=>{try{const p=new URLSearchParams(location.search),o=[];['utm_source','utm_medium','utm_campaign','utm_term','utm_content'].forEach(k=>{const v=p.get(k);if(v)o.push(k+'='+v.slice(0,80))});return o.join('&')}catch(e){return ''}})();
 const check=i=>{const v=(i.value||'').trim();
  if(i.type==='file'){const fs=Array.from(i.files||[]);if(fs.length>5)return M.many;if(fs.reduce((t,x)=>t+x.size,0)>38*1048576)return M.total;for(const x of fs){if(x.size>10485760)return M.size;if(!/^image\/(jpeg|png|heic|heif)$/.test(x.type)&&!/\.(jpe?g|png|heic|heif)$/i.test(x.name))return M.type}return ''}
  if(i.required&&!v)return M.req;if(!v)return '';
  if(i.type==='email'&&!/^[^\s@<>()]+@[^\s@<>()]+\.[^\s@<>()]{2,}$/.test(v))return M.email;
  if(i.type==='tel'){const n=v.replace(/\D/g,'');if(n.length<10||n.length>15||/[^0-9+()\-.\s]/.test(v))return M.phone}
  if(i.type==='url'&&!/^(https?:\/\/)?[a-z0-9.\-]+\.[a-z]{2,}(\/\S*)?$/i.test(v))return M.url;
  if(i.dataset.check==='area-ca'&&/^[a-z]\d[a-z]/i.test(v.replace(/\s/g,''))&&!PC.test(v.replace(/\s+/g,' ')))return M.postal;
  if(i.dataset.check==='area-in'&&/^\d+$/.test(v.replace(/\s/g,''))&&!PIN.test(v))return M.postal;
  return ''};
 const mark=(i,m)=>{const e=d.getElementById(i.id+'-e');if(e){e.textContent=m;e.hidden=!m}if(m)i.setAttribute('aria-invalid','true');else i.removeAttribute('aria-invalid')};
 forms.forEach(f=>{f.noValidate=true;
  const fields=qa('input[id],select[id],textarea[id]',f).filter(i=>i.type!=='hidden'&&i.name!=='website');
  fields.forEach(i=>i.addEventListener(i.type==='file'||i.tagName==='SELECT'?'change':'blur',()=>{if(i.value||i.getAttribute('aria-invalid'))mark(i,check(i))}));
  qa('[data-reveal]',f).forEach(cb=>cb.addEventListener('change',()=>{const t=d.getElementById(cb.dataset.reveal);if(t)t.hidden=!cb.checked}));
  const set=(n,v)=>{const x=q('input[name="'+n+'"]',f);if(x)x.value=v};
  set('utm',utm);set('referrer',(d.referrer||'').slice(0,200));
  f.addEventListener('focusin',()=>{set('started',String(Date.now()));push({event:'form_start',form_name:f.dataset.form,country:CC});
   const k=root.dataset.turnstile,slot=q('[data-turnstile-slot]',f);if(LIVE&&k&&slot&&!d.getElementById('ts-js')){const s=d.createElement('script');s.id='ts-js';s.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';s.async=true;s.onload=()=>{qa('[data-turnstile-slot]').forEach(x=>{try{window.turnstile.render(x,{sitekey:k,appearance:'interaction-only'})}catch(e){}})};d.head.append(s)}},{once:true});
  const st=q('[data-status]',f),ok=d.querySelector('[data-ok-for="'+f.id+'"]');
  f.addEventListener('submit',e=>{e.preventDefault();let first=null;
   fields.forEach(i=>{const m=check(i);mark(i,m);if(m&&!first)first=i});
   qa('[data-required-group]',f).forEach(g=>{const any=qa('input',g).some(x=>x.checked),er=g.closest('.f').querySelector('.err');if(er){er.textContent=any?'':M.req;er.hidden=any}if(!any&&!first)first=q('input',g)});
   if(first){const o=first.closest('details');if(o)o.open=true;first.focus();push({event:'form_error',form_name:f.dataset.form});return}
   if(q('input[name="website"]',f).value)return;
   const b=q('button[type=submit]',f),label=b.textContent;b.disabled=true;b.textContent='Sending…';st.hidden=true;
   const done=()=>{push({event:'generate_lead',form_name:f.dataset.form,country:CC});const th=f.dataset.thanks;
    if(th){window.location.assign(hrefFor(th));return}
    const n=(q('input[name="name"]',f)||{value:''}).value.trim().split(/\s+/)[0].slice(0,40);const h=q('h3',ok);if(h&&n)h.textContent='Thank you, '+n+'.';f.hidden=true;ok.hidden=false;
    if(!LIVE){const pn=q('[data-preview-note]',ok);if(pn)pn.hidden=false}ok.focus()};
   if(!LIVE){window.setTimeout(done,700);return}
   prep(f).then(fd=>fetch(f.action,{method:'POST',body:fd,credentials:'same-origin',headers:{'Accept':'application/json'}})).then(r=>{if(!r.ok)throw new Error(String(r.status));done()})
    .catch(()=>{st.textContent=f.dataset.error||'Something went wrong and your request wasn’t sent. Please try again.';st.hidden=false;b.disabled=false;b.textContent=label})})})}}

/* photos are made smaller in the browser before sending (long side 2048 px), so requests stay fast on phones and fit in one email */
const shrink=async file=>{try{if(!/^image\/(jpeg|png|heic|heif|webp)$/.test(file.type)||typeof createImageBitmap!=='function')return file;const b=await createImageBitmap(file,{imageOrientation:'from-image'});const s=Math.min(1,2048/Math.max(b.width,b.height));if(s===1&&file.size<1572864){if(b.close)b.close();return file}const c=d.createElement('canvas');c.width=Math.round(b.width*s);c.height=Math.round(b.height*s);const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(b,0,0,c.width,c.height);if(b.close)b.close();const out=await new Promise(r=>c.toBlob(r,'image/jpeg',0.82));if(!out||out.size>=file.size)return file;return new File([out],(file.name||'photo').replace(/\.[^.]+$/,'')+'.jpg',{type:'image/jpeg'})}catch(e){return file}};
const prep=async f=>{const fd=new FormData(f);let fs=[];try{fs=fd.getAll('photos').filter(x=>x&&x.size)}catch(e){}if(!fs.length)return fd;fd.delete('photos');for(const x of fs)fd.append('photos',await shrink(x));return fd};
/* cookie choices (Consent Mode v2): analytics stays off until the visitor agrees */
{const ck=q('#ck'),dlg=q('#cks'),an=q('#ck-an'),mb=q('#mbar');
 const get=()=>{try{const v=JSON.parse(store.get('ls-consent')||'null');return v&&v.v===1?v:null}catch(e){return null}};
 let heroOut=false,formIn=false;
 const sync=()=>{if(mb)mb.classList.toggle('on',heroOut&&!formIn&&ck.hidden)};
 const save=a=>{store.set('ls-consent',JSON.stringify({v:1,a:!!a,t:Date.now()}));if(typeof window.gtag==='function')window.gtag('consent','update',{analytics_storage:a?'granted':'denied'});push({event:'consent_update',analytics:a?'granted':'denied'});ck.hidden=true;sync()};
 const open=()=>{const c=get();an.checked=!!(c&&c.a);if(typeof dlg.showModal==='function'){try{dlg.showModal();return}catch(e){}}dlg.setAttribute('open','')};
 if(ck&&dlg){if(!get())ck.hidden=false;
  qa('[data-ck]',ck).forEach(b=>b.addEventListener('click',()=>{const v=b.dataset.ck;if(v==='all')save(true);else if(v==='necessary')save(false);else open()}));
  qa('[data-cookie-open]').forEach(b=>b.addEventListener('click',open));
  dlg.addEventListener('close',()=>{if(dlg.returnValue==='save')save(an.checked)})}
 const hc=q('.hero .cta-row')||q('.ph .btnrow')||q('.ph h1'),fa=q('#arrange');
 if(mb&&hc&&'IntersectionObserver' in window){const io=new IntersectionObserver(es=>{es.forEach(x=>{if(x.target===hc)heroOut=!x.isIntersecting&&x.boundingClientRect.top<0;else formIn=x.isIntersecting});sync()});io.observe(hc);if(fa)io.observe(fa)}
}
}
