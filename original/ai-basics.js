// AI 기본은 하는 법
document.getElementById("st").classList.add("js");
(function(){var W=document.getElementById('w'),$=function(s,r){return (r||W).querySelector(s)},$$=function(s,r){return [].slice.call((r||W).querySelectorAll(s))};
var SL=$$('.sl'),st=$('#st'),main=$('main'),cur=0;
function fit(){W.classList.toggle('full',!!document.fullscreenElement);if(innerWidth<=900){st.style.transform='';return}var r=main.getBoundingClientRect(),k=Math.min(r.width/1280,r.height/720);st.style.transform='translate('+(r.width-1280*k)/2+'px,'+(r.height-720*k)/2+'px) scale('+k+')'}
function fr(s,i){$$('.fr',s).forEach(function(x,j){x.classList.toggle('on',j===i)});$$('[data-fr]',s).forEach(function(x,j){x.classList.toggle('on',j===i)})}
// how: 'next' 처음부터 하나씩, 'back' 마지막 모습, 없으면 다 보임
function go(n,how,keep){n=Math.max(0,Math.min(SL.length-1,n));cur=n;var s=SL[n];SL.forEach(function(x,i){x.hidden=i!==n});$$('.step',s).forEach(function(x){x.classList.toggle('in',how!=='next')});var f=$$('.fr',s).length;if(f)fr(s,how==='back'?f-1:0);
 var c=s.dataset.c;$$('footer nav [data-c]').forEach(function(b){var o=b.dataset.c===c;b.classList.toggle('on',o);if(o&&b.parentNode.scrollWidth>b.parentNode.clientWidth)b.parentNode.scrollLeft=b.offsetLeft-b.parentNode.offsetLeft-120});var T=$$('#toc [data-n]'),k=T.filter(function(b){return +b.dataset.n<=n}).length-1;T.forEach(function(b,i){b.classList.toggle('on',i===k)});$('#ct').innerHTML='<b>'+(n+1)+'</b> / '+SL.length;W.classList.toggle('dk',s.classList.contains('t-d'));W.style.setProperty('--pg',(n+1)/SL.length);$('#pv').disabled=!n;$('#nx').disabled=n===SL.length-1&&!$('.step:not(.in)',s);toc(false);if(!keep){try{history.replaceState(null,'','#'+s.id.slice(2))}catch(e){}if(innerWidth<=900)scrollTo(0,0)}}
function next(){var s=SL[cur],p=$('.step:not(.in)',s);if(p){p.classList.add('in');if(cur===SL.length-1)$('#nx').disabled=!$('.step:not(.in)',s);return}var F=$$('.fr',s),i=F.findIndex(function(x){return x.classList.contains('on')});if(i>=0&&i<F.length-1){fr(s,i+1);return}if(cur<SL.length-1)go(cur+1,'next')}
function prev(){var s=SL[cur],i=$$('.fr',s).findIndex(function(x){return x.classList.contains('on')});if(i>0){fr(s,i-1);return}if(cur)go(cur-1,'back')}
function toc(o){$('#toc').hidden=!o;$('#tc').setAttribute('aria-expanded',o)}
function lb(b){var L=$('#lb'),d=$('div',L);d.innerHTML='';d.appendChild($('img',b).cloneNode());L.hidden=false;$('.btn',L).focus()}
function unlb(){$('#lb').hidden=true}
W.addEventListener('click',function(ev){var t=ev.target,b;
 if(t.closest('#lb')){unlb();return}
 if(!t.closest('#toc')&&!t.closest('#tc'))toc(false);
 if(t.closest('#tc')){toc($('#toc').hidden);return}
 if(t.closest('#fs')){if(document.fullscreenElement)document.exitFullscreen();else if(W.requestFullscreen)W.requestFullscreen().catch(function(){});return}
 if(t.closest('#pv')){prev();return}if(t.closest('#nx')){next();return}
 if(b=t.closest('[data-n]')){go(+b.dataset.n);return}
 if(b=t.closest('[data-fr]')){fr(SL[cur],+b.dataset.fr);return}
 if(b=t.closest('[data-to]')){fr(SL[cur],+b.dataset.to);return}
 if(b=t.closest('[data-go]')){+b.dataset.go>0?next():prev();return}
 if(b=t.closest('[data-tabs] [data-t]')){var g=b.closest('[data-tabs]');$$('[data-t]',g).forEach(function(x){x.classList.toggle('on',x===b)});$$('[data-pane="'+g.dataset.tabs+'"]').forEach(function(p){p.classList.toggle('on',p.dataset.t===b.dataset.t)});if(innerWidth<=900&&b.closest('.bag'))$('.bag').scrollIntoView();return}
 if(b=t.closest('[data-cp]')){var x=(document.getElementById(b.dataset.cp)||b.previousElementSibling).textContent,o=b.dataset.o||(b.dataset.o=b.textContent),ok=function(){b.textContent='복사됨';setTimeout(function(){b.textContent=o},1400)};(navigator.clipboard?navigator.clipboard.writeText(x):Promise.reject()).then(ok,function(){var a=document.createElement('textarea');a.value=x;document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(e){}a.remove();ok()});return}
 if(b=t.closest('[data-zoom]'))lb(b)});
W.addEventListener('input',function(ev){if(ev.target.closest('.cmp'))ev.target.parentNode.style.setProperty('--c',ev.target.value+'%')});
addEventListener('keydown',function(ev){if(ev.metaKey||ev.ctrlKey||ev.altKey)return;if(!$('#lb').hidden){if(ev.key==='Escape')unlb();return}if(ev.key==='Escape')toc(false);if(ev.target.matches&&ev.target.matches('input'))return;
 if(ev.key==='ArrowRight'||ev.key==='PageDown'||(ev.key===' '&&!(ev.target.closest&&ev.target.closest('button,a')))){ev.preventDefault();next()}else if(ev.key==='ArrowLeft'||ev.key==='PageUp'){ev.preventDefault();prev()}else if(ev.key==='Home')go(0,'next');else if(ev.key==='End')go(SL.length-1)});
addEventListener('resize',fit);document.addEventListener('fullscreenchange',fit);addEventListener('hashchange',from);
function from(){var h=location.hash.slice(1),n=SL.findIndex(function(s){return s.id==='s-'+h});go(n<0?0:n,'',true)}
fit();from()})();

// 휴대폰에서 옆으로 밀어 넘기기. 옆으로 움직이는 칸(비교 손잡이, 긴 원문)과 크게 보기에서는 넘기지 않는다
(function(){var m=document.querySelector("#w main"),x,y,ok;if(!m)return;
function side(t){for(;t&&t!==m;t=t.parentElement){if(t.matches("input,.cmp"))return true;if(t.scrollWidth>t.clientWidth+2&&/auto|scroll/.test(getComputedStyle(t).overflowX))return true}return false}
m.addEventListener("touchstart",function(e){ok=e.touches.length===1&&!side(e.target);x=e.touches[0].clientX;y=e.touches[0].clientY},{passive:true});
m.addEventListener("touchend",function(e){if(!ok||String(getSelection()))return;var a=e.changedTouches[0].clientX-x,b=e.changedTouches[0].clientY-y;if(Math.abs(a)>56&&Math.abs(a)>2*Math.abs(b))document.getElementById(a<0?"nx":"pv").click()},{passive:true})})();
