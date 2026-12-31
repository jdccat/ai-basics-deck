// 장마다 글이 칸을 넘치는지 확인하고 화면을 그림으로 남긴다
//   node check.mjs <html> <그림을 둘 폴더>
import {mkdirSync,globSync} from 'node:fs';import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
const {chromium}=await import(process.env.PLAYWRIGHT||'playwright');const [html,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const exe=globSync(process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell').sort().at(-1);
let b;for(const o of [...(exe?[{executablePath:exe}]:[]),{channel:'chrome'},{channel:'msedge'},{}]){try{b=await chromium.launch(o);break}catch{}}if(!b){console.error('Chrome이나 Edge를 설치한 뒤 다시 실행해 주세요.');process.exit(1)}
const p=await b.newPage({viewport:{width:1600,height:942}});await p.goto(pathToFileURL(resolve(html)).href);await p.evaluate(()=>{document.body.classList.add('all');return document.fonts.ready});
const n=await p.evaluate(()=>document.querySelectorAll('.sl').length);
let bad=0;
for(let i=0;i<n;i++){const r=await p.evaluate(i=>{document.querySelectorAll('.sl').forEach((s,j)=>s.classList.toggle('on',i===j));const s=document.querySelectorAll('.sl')[i],o=[];
 s.querySelectorAll('.cards button,.er').forEach(x=>x.classList.add('op'));s.querySelectorAll('.ab').forEach(x=>x.classList.add('dn'));
 const src=s.querySelector('.src'),sr=src&&src.getBoundingClientRect(),ft=s.querySelector('footer')?.getBoundingClientRect(),bd=s.querySelector('.bd');
 const inside=x=>x.closest('figure,.src,footer,.note,.cmp,.hb');
 s.querySelectorAll('*').forEach(x=>{if(inside(x)||x.children.length&&![...x.childNodes].some(c=>c.nodeType===3&&c.textContent.trim()))return;const q=x.getBoundingClientRect();if(!q.width)return;
  if(q.right>1601||q.left<-1)o.push('가로 '+x.textContent.slice(0,20));if(q.bottom>(ft?862:899)&&!x.closest('.mod,.cover'))o.push('아래 '+Math.round(q.bottom)+' '+x.textContent.slice(0,20));if(q.top<0)o.push('위 '+x.textContent.slice(0,20));if(x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).display!=='inline')o.push('넘침 '+x.textContent.slice(0,20))});
 if(sr&&ft&&sr.right>ft.left)o.push('출처와 쪽번호 겹침');return o},i);if(r.length){bad++;console.log(`  ${i+1}쪽: ${[...new Set(r)].slice(0,4).join(' | ')}`)}await p.screenshot({path:`${out}/${String(i+1).padStart(3,'0')}.png`,clip:{x:0,y:0,width:1600,height:900}})}
await b.close();console.log(bad?`넘친 장 ${bad}개. 글을 줄여 주세요.`:`넘친 장 없음 (${n}장 확인)`);
