// HTML 장표를 읽어 장마다 글, 표, 도형, 그림의 위치를 뽑는다(html2pptx.py가 이어서 PPTX로 만든다)
//   node extract.mjs <html> <폭> <높이> <나올 폴더>     playwright가 필요하다(npm i playwright)
import {mkdirSync,writeFileSync,globSync} from 'node:fs';import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
const {chromium}=await import(process.env.PLAYWRIGHT||'playwright');
const [html,W,H,out]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];mkdirSync(out,{recursive:true});
const exe=globSync(process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell').sort().at(-1);
let b;for(const o of [...(exe?[{executablePath:exe}]:[]),{channel:'chrome'},{channel:'msedge'},{}]){try{b=await chromium.launch(o);break}catch{}}if(!b){console.error('Chrome이나 Edge를 설치한 뒤 다시 실행해 주세요.');process.exit(1)}const p=await b.newPage({viewport:{width:W,height:H+200},deviceScaleFactor:1.5});
await p.goto(pathToFileURL(resolve(html)).href,{waitUntil:'networkidle'});
await p.addStyleTag({content:`*{animation:none!important;transition:none!important}#bar,#toc,#lb,#w>footer,.note,.cp:not(div),.btn[data-cp],button[data-cp],.vh{display:none!important}
 html,body,#w,main,#st{background:transparent!important}[data-go],.fd{display:none!important}main{overflow:visible!important}#st{position:absolute!important;transform:none!important;left:0!important;top:0!important;width:${W}px!important;height:${H}px!important}#w{position:static!important}
 .sp,.step{opacity:1!important;transform:none!important}
 body.shot *{visibility:hidden!important}body.shot .shotme,body.shot .shotme.deep *{visibility:visible!important}body.shot .shotme.deep :is(h2,h3,p,small,b,figcaption,.no):not(.keep *){visibility:hidden!important}body.shot .sl{background:transparent!important}`});
await p.evaluate(()=>{document.body.classList.add('all');document.querySelectorAll('img').forEach(i=>i.loading='eager');return Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))).then(()=>document.fonts.ready)});
const n=await p.evaluate(()=>document.querySelectorAll('.sl').length);const slides=[];let shots=0;
const only=process.env.ONLY?process.env.ONLY.split(',').map(x=>x-1):null;
for(let i=0;i<n;i++){ if(only&&!only.includes(i))continue;
 const states=await p.evaluate(i=>{const S=[...document.querySelectorAll('.sl')];S.forEach((s,j)=>{s.classList.toggle('on',i===j);s.hidden=i!==j});const s=S[i];document.getElementById('w')?.classList.toggle('dk',s.classList.contains('t-d'));
  const f=s.querySelectorAll('.fs figure,.fr').length;if(f>1)return f;const t=s.querySelectorAll('button[data-t]').length;if(t>1)return t;if(s.querySelector('.cards,.find,.ab,.cmp'))return 2;return 1},i);
 for(let k=0;k<states;k++){
  const items=await p.evaluate(([i,k])=>{
   const s=document.querySelectorAll('.sl')[i],on=(q,k)=>s.querySelectorAll(q).forEach((x,j)=>x.classList.toggle('on',j===k));
   s.querySelectorAll('.cmp').forEach(x=>{x.style.setProperty('--c',k?'0%':'100%');[...x.querySelectorAll('span')].forEach((y,j)=>y.style.display=j===k?'':'none');x.querySelectorAll(':scope>i').forEach(y=>y.style.display='none')});on('.fs figure',k);on('.fb button',k);on('.fr',k);on('[data-fr]',k);
   const T=[...s.querySelectorAll('button[data-t]')];if(T.length>1)T[k].click();
   if(s.querySelector('.cards,.find,.ab')){s.querySelectorAll('.cards button').forEach(x=>x.classList.toggle('op',!!k));s.querySelectorAll('.er').forEach(x=>{if(k)x.click()});s.querySelectorAll('.ab').forEach(x=>x.classList.toggle('dn',!!k))}
   // 가짜 요소(번호, 체크 표시)를 진짜 글자로 바꾼다
   if(!s._ps){s._ps=1;const L=[];s.querySelectorAll('*').forEach(x=>{if(x.closest('svg'))return;for(const w of ['before','after']){const c=getComputedStyle(x,'::'+w);if(/open-quote|close-quote/.test(c.content)||c.content==='none'||c.content==='normal'||c.display==='none')continue;let t=c.content;if(/^counter/.test(t))t=[...x.parentNode.children].indexOf(x)+1+'';else t=t.replace(/^"|"( \/ .*)?$/g,'');const css=[...c].map(q=>q+':'+c.getPropertyValue(q)).join(';');L.push([x,w,t,css])}});
    const st=document.createElement('style');st.textContent='.nops::before,.nops::after{display:none!important}';document.head.append(st);
    L.forEach(([x,w,t,css])=>{const e=document.createElement('x-p');e.style.cssText=css;e.textContent=t;e.style.content='normal';x.classList.add('nops');w==='before'?x.prepend(e):x.append(e)})}
   document.querySelectorAll('.shotid').forEach(x=>{x.classList.remove('shotid');delete x.dataset.sid});
   const O=[];let sid=0;const o0=s.getBoundingClientRect();
   const R=r=>[r.left-o0.left,r.top-o0.top,r.width,r.height];
   const rgba=c=>{const m=c.match(/[\d.]+/g);return m?[+m[0],+m[1],+m[2],m[3]===undefined?1:+m[3]]:[0,0,0,0]};
   const alpha=x=>{let a=1;for(let e=x;e&&e!==s.parentNode;e=e.parentElement)a*=+getComputedStyle(e).opacity;return a};
   const run=(node,host)=>{const c=getComputedStyle(node.parentElement),a=node.parentElement.closest('a'),mk=node.parentElement!==host&&rgba(c.backgroundColor)[3]>0?rgba(c.backgroundColor):null;return{t:node.textContent,s:parseFloat(c.fontSize),w:+c.fontWeight,c:rgba(c.color),i:c.fontStyle==='italic',u:/underline/.test(c.textDecorationLine)&&!a,ls:parseFloat(c.letterSpacing)||0,f:/Myeongjo/.test(c.fontFamily)?'serif':/mono/i.test(c.fontFamily.split(',')[0])?'mono':'',h:a&&/^(https?:|mailto:)/.test(a.href)?a.href:'',mk}};
   const runs=(host)=>{const out=[],pre=/^pre/.test(getComputedStyle(host).whiteSpace);const w=document.createTreeWalker(host,5);let x;while(x=w.nextNode()){if(x.nodeType===1){if(x.tagName==='BR')out.push({br:1});continue}const c=getComputedStyle(x.parentElement);if(c.display==='none'||c.visibility==='hidden')continue;const r=run(x,host);const g=document.createRange();g.selectNode(x);const q=[...g.getClientRects()].filter(v=>v.width>.5);if(q.length){const L=out._q;if(L&&!pre&&Math.abs(L.bottom-q[0].bottom)<q[0].height&&q[0].left-L.right>r.s*.2&&!/\s$/.test(out.at(-1)?.t||' '))r.pad=Math.min(8,Math.round((q[0].left-L.right)/(r.s*.25)));out._q=q.at(-1)}if(!pre)r.t=r.t.replace(/[\n\t ]+/g,' ');if(r.t){if(r.pad)r.t=' '.repeat(r.pad)+r.t;out.push(r)}}
     if(!pre){if(out[0]?.t)out[0].t=out[0].t.trimStart();const l=out.at(-1);if(l?.t)l.t=l.t.trimEnd()}return out.filter(r=>r.br||r.t)};
   const lines=r=>{const y=[];for(const q of r.getClientRects())if(q.width>1&&!y.some(v=>Math.abs(v-q.bottom)<q.height*.5))y.push(q.bottom);return y.length};
   const text=(el,node)=>{const r=document.createRange();node?r.selectNode(node):r.selectNodeContents(el);const q=r.getBoundingClientRect();if(q.width<1||q.height<1)return;const c=getComputedStyle(el),e=el.getBoundingClientRect(),pl=parseFloat(c.paddingLeft)+parseFloat(c.borderLeftWidth),pr=parseFloat(c.paddingRight)+parseFloat(c.borderRightWidth);
     const al=c.textAlign==='center'||(/flex|grid/.test(c.display)&&/center/.test(c.justifyContent+c.justifyItems+c.placeContent)&&!node)?'center':/right|end/.test(c.textAlign)?'right':'left';const rr=node?[run(node,el)].map(x=>({...x,t:x.t.replace(/\s+/g,' ').trim()})):runs(el);if(!rr.some(x=>x.t))return;
     const inl=c.display==='inline'||node;const box=inl?R(q):[e.left-o0.left+pl,q.top-o0.top,e.width-pl-pr,q.height];O.push({k:'t',b:box,q:R(q),al,n:lines(r),lh:Math.max(...rr.map(x=>x.s||0))>(parseFloat(c.lineHeight)||0)*.9?q.height/lines(r):parseFloat(c.lineHeight)||0,r:rr,o:alpha(el)})};
   const shot=(el,deep,png)=>{const r=el.getBoundingClientRect();if(r.width<2||r.height<2)return;el.classList.add('shotid');el.dataset.sid=++sid;O.push({k:'p',b:R(r),sid,deep:!!deep,png:!!png,alt:el.alt||el.getAttribute('aria-label')||''})};
   const box=(el,c)=>{const bg=rgba(c.backgroundColor),r=el.getBoundingClientRect(),bw=['Top','Right','Bottom','Left'].map(d=>c['border'+d+'Style']==='none'?0:parseFloat(c['border'+d+'Width'])),bc=['Top','Right','Bottom','Left'].map(d=>rgba(c['border'+d+'Color']));if(r.width<1||r.height<.5)return;
     const same=bw.every(v=>v===bw[0])&&bw[0]>0&&bc.every(v=>v+''===bc[0]+'')&&bc[0][3]>0;if(bg[3]>0||same)O.push({k:'r',b:R(r),c:bg,o:alpha(el),rad:Math.min(parseFloat(c.borderTopLeftRadius)||0,r.height/2,r.width/2)*(c.borderTopLeftRadius.includes('%')?0:1)||(c.borderTopLeftRadius==='50%'?Math.min(r.width,r.height)/2:0),ln:same?[bw[0],bc[0]]:null});
     if(!same){const [x,y,w,h]=R(r);[[x,y,w,bw[0]],[x+w-bw[1],y,bw[1],h],[x,y+h-bw[2],w,bw[2]],[x,y,bw[3],h]].forEach((q,j)=>{if(bw[j]>0&&bc[j][3]>0)O.push({k:'r',b:q,c:bc[j],o:alpha(el),rad:0,ln:null})})}};
   const table=el=>{const rows=[...el.rows].map(r=>({h:r.getBoundingClientRect().height,c:[...r.cells].map(x=>{const c=getComputedStyle(x);return{w:x.getBoundingClientRect().width,r:runs(x),p:[c.paddingTop,c.paddingRight,c.paddingBottom,c.paddingLeft].map(parseFloat),bb:[parseFloat(c.borderBottomWidth),rgba(c.borderBottomColor)],lh:parseFloat(c.lineHeight)}})}));O.push({k:'tb',b:R(el.getBoundingClientRect()),rows})};
   const walk=el=>{if(el.nodeType!==1)return;const c=getComputedStyle(el);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0||/^(SCRIPT|STYLE|INPUT|ASIDE)$/.test(el.tagName))return;
     if(el.tagName==='IMG'||el.tagName==='svg'){shot(el,el.tagName==='svg',el.tagName==='svg');return}
     if(el.matches('.cmp')){shot(el,1);el.classList.add('keep');return}
     if(el.matches('figure')&&el.querySelector('.hb')){shot(el,1);return}
     if(el.tagName==='TABLE'){table(el);return}
     const hb=el.matches('header')&&el.querySelector(':scope>.hb');
     if(hb)shot(el,1);else if(el!==s){if(/gradient|url/.test(c.backgroundImage)||c.clipPath!=='none'||c.transform!=='none'&&!/^matrix\(1, 0, 0, 1/.test(c.transform)&&!el.textContent.trim())shot(el,0,1);else if(c.display!=='inline')box(el,c)}
     const kids=[...el.childNodes].filter(x=>x.nodeType===1?(getComputedStyle(x).display!=='none'&&!(hb&&(x===hb||x.tagName==='X-P'))):x.nodeType===3&&x.textContent.trim());if(!kids.length)return;
     const inl=x=>x.nodeType===3||x.tagName==='BR'||(/^inline/.test(getComputedStyle(x).display)&&getComputedStyle(x).position!=='absolute'&&!x.querySelector('img,svg')&&!/^(IMG|svg)$/.test(x.tagName)&&[...x.childNodes].every(inl));
     const fg=/flex|grid/.test(c.display);
     if(kids.every(inl)&&kids.some(x=>x.textContent.trim())&&(!fg||kids.every(x=>x.nodeType===3))){text(el);return}
     const back=x=>x.nodeType===1&&x.tagName==='svg'&&getComputedStyle(x).position==='absolute'?0:1;kids.sort((a,b)=>back(a)-back(b));kids.forEach(x=>x.nodeType===3?text(el,x):walk(x))};
   walk(s);const c=getComputedStyle(s);return{bg:rgba(c.backgroundColor),title:s.getAttribute('aria-label')||'',note:s.querySelector('.note')?.textContent||'',items:O}},[i,k]);
  for(const x of items.items.filter(x=>x.k==='p')){const [l,t,w,h]=x.b,L=Math.max(0,l),T=Math.max(0,t),Rr=Math.min(W,l+w),B=Math.min(H,t+h);if(Rr-L<2||B-T<2){x.skip=1;continue}
   await p.evaluate(([i,sid,deep])=>{const e=document.querySelectorAll('.sl')[i].querySelector(`[data-sid="${sid}"]`);document.body.classList.add('shot');e.classList.add('shotme');e.classList.toggle('deep',deep)},[i,x.sid,x.deep]);
   x.f=`${out}/${String(++shots).padStart(4,'0')}.${x.png?'png':'jpg'}`;x.b=[L,T,Rr-L,B-T];
   await p.screenshot({path:x.f,clip:{x:L,y:T,width:Rr-L,height:B-T},...(x.png?{omitBackground:true}:{type:'jpeg',quality:82})});
   await p.evaluate(()=>{document.body.classList.remove('shot');document.querySelectorAll('.shotme').forEach(e=>e.classList.remove('shotme','deep'))})}
  slides.push({i,k,...items})}}
writeFileSync(out+'/slides.json',JSON.stringify({W,H,slides}));await b.close();console.log('장',n,'나온 쪽',slides.length,'그림',shots);
