(function(){
var K="aHR0cHM6Ly93d3cubWVkaWFmaXJlLmNvbS9maWxlL241amFjZWxmY3ZkazExdi9hcHBfJTI1MjgxNSUyNTI5LmFway9maWxl";
function U(){return decodeURIComponent(escape(atob(K)))}

var API='https://api.github.com/repos/am7866434-rgb/bein-webview/releases';
function cmpVer(a,b){
  var x=String(a).split('.'),y=String(b).split('.'),n=Math.max(x.length,y.length);
  for(var i=0;i<n;i++){
    var p=i<x.length?(parseInt(x[i].replace(/[^0-9]/g,''),10)||0):0;
    var q=i<y.length?(parseInt(y[i].replace(/[^0-9]/g,''),10)||0):0;
    if(p!==q)return p-q;
  }
  return 0;
}
function pick(list){
  var best=null,bv=null;
  for(var i=0;i<list.length;i++){
    var t=(list[i].tag_name||''),m=t.match(/^v?(\d+(?:\.\d+)*)$/);
    if(!m)continue;
    if(bv===null||cmpVer(m[1],bv)>0){bv=m[1];best=list[i]}
  }
  return best;
}
function apkOf(rel){
  if(!rel||!rel.assets)return null;
  for(var i=0;i<rel.assets.length;i++){if(/\.apk$/i.test(rel.assets[i].name))return rel.assets[i].browser_download_url}
  return null;
}
function setVer(v){
  var el=document.getElementById('verline');
  if(el&&v)el.textContent=el.textContent.replace(/الإصدار [\d.]+/,'الإصدار '+v);
}
fetch(API,{cache:'no-store'}).then(function(r){return r.json()}).then(function(list){
  var rel=pick(list||[]), url=apkOf(rel);
  if(url){
    window.__APK=url;
    setVer((rel.tag_name||'').replace(/^v/,''));
  }
}).catch(function(){});

var t=document.getElementById('tip');
function tip(m){t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1800)}
function conf(e){for(var i=0;i<24;i++){var q=document.createElement('i');q.style.cssText='position:fixed;z-index:99;width:8px;height:8px;border-radius:2px;pointer-events:none;left:'+e.clientX+'px;top:'+e.clientY+'px;background:'+['#FFC94D','#F472B6','#22D3EE','#34D399'][i%4];document.body.appendChild(q);var a=q.animate([{transform:'translate(0,0) rotate(0)',opacity:1},{transform:'translate('+(Math.random()*260-130)+'px,'+(Math.random()*-260-60)+'px) rotate('+(Math.random()*540)+'deg)',opacity:0}],{duration:900+Math.random()*500,easing:'cubic-bezier(.2,.7,.3,1)'});a.onfinish=(function(x){return function(){x.remove()}})(q)}}
var LATEST='https://github.com/am7866434-rgb/bein-webview/releases/latest/download/app.apk';
function target(){return window.__APK||LATEST}
function go(e){var b=e.currentTarget,r=b.getBoundingClientRect(),d=Math.max(r.width,r.height),s=document.createElement('span');s.className='rip';s.style.width=s.style.height=d+'px';s.style.left=(e.clientX-r.left-d/2)+'px';s.style.top=(e.clientY-r.top-d/2)+'px';b.appendChild(s);setTimeout(function(){s.remove()},600);conf(e);setTimeout(function(){window.open(target(),'_blank','noopener')},180)}
document.getElementById('dl').addEventListener('click',go);
document.getElementById('dl2').addEventListener('click',function(e){document.getElementById('dl').scrollIntoView({behavior:'smooth'});setTimeout(function(){window.open(target(),'_blank','noopener')},500)});
var L=['ماتش بي إن سبورت مباشر','أفلام عربية وأجنبية','مسلسلات ودراما','بجودة تصل لـ1080','ونافذة عائمة تكمّل الفرجة'],li=0,ci=0,el=document.getElementById('twx'),del=false;
(function ty(){var w=L[li];if(!del){el.textContent=w.slice(0,++ci);if(ci===w.length){del=true;return setTimeout(ty,1500)}}else{el.textContent=w.slice(0,--ci);if(ci===0){del=false;li=(li+1)%L.length}}setTimeout(ty,del?35:70)})();
var qs=document.querySelectorAll('.q>button');
for(var i=0;i<qs.length;i++){qs[i].addEventListener('click',function(){var p=this.parentNode,o=p.classList.contains('on');for(var j=0;j<qs.length;j++)qs[j].parentNode.classList.remove('on');if(!o)p.classList.add('on')})}
var rv=document.querySelectorAll('.rv');
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.12});for(var k=0;k<rv.length;k++)io.observe(rv[k])}else{for(var k2=0;k2<rv.length;k2++)rv[k2].classList.add('in')}
var cn=document.querySelectorAll('.cnt'),done=false;
function run(){if(done)return;done=true;for(var i=0;i<cn.length;i++){(function(e2){var n=+e2.dataset.n,c=0,st=Math.max(1,Math.round(n/28));var id=setInterval(function(){c+=st;if(c>=n){c=n;clearInterval(id)}e2.textContent=c},34)})(cn[i])}}
setTimeout(run,400);
var gl=document.getElementById('gl');
document.addEventListener('mousemove',function(e){gl.style.transform='translate('+(e.clientX-160)+'px,'+(e.clientY-160)+'px)'});
var up=document.getElementById('up'),pb=document.getElementById('pb');
window.addEventListener('scroll',function(){up.classList.toggle('on',scrollY>420);var h=document.body.scrollHeight-innerHeight;pb.style.width=(h>0?(scrollY/h)*100:0)+'%'});
up.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});
var cards=document.querySelectorAll('.card');
for(var ci3=0;ci3<cards.length;ci3++){(function(c){c.addEventListener('mousemove',function(e){var r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform='perspective(700px) rotateY('+(x*7)+'deg) rotateX('+(-y*7)+'deg) translateY(-4px)'});c.addEventListener('mouseleave',function(){c.style.transform=''})})(cards[ci3])}
var cv=document.getElementById('cv'),cx=cv.getContext('2d'),ps=[];
function rs(){cv.width=innerWidth;cv.height=innerHeight}rs();addEventListener('resize',rs);
for(var i=0;i<44;i++)ps.push({x:Math.random()*innerWidth,y:Math.random()*innerHeight,r:Math.random()*1.7+.5,s:Math.random()*.4+.12,a:Math.random()});
(function lp(){cx.clearRect(0,0,cv.width,cv.height);for(var i=0;i<ps.length;i++){var p=ps[i];p.y-=p.s;if(p.y<-5){p.y=cv.height+5;p.x=Math.random()*cv.width}cx.beginPath();cx.arc(p.x,p.y,p.r,0,7);cx.fillStyle='rgba(255,201,77,'+(p.a*.7)+')';cx.fill()}requestAnimationFrame(lp)})();
document.getElementById('copy').addEventListener('click',function(){var u=location.href;if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){tip('تم نسخ اللينك ✅')})}else{var i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();document.execCommand('copy');i.remove();tip('تم نسخ اللينك ✅')}});
document.getElementById('share').addEventListener('click',function(){var d={title:'لايف سات',text:'أفضل تطبيق لمشاهدة المباريات والأفلام والمسلسلات',url:location.href};if(navigator.share){navigator.share(d).catch(function(){})}else{tip('انسخ اللينك من الزر التاني')}});
document.getElementById('inv').addEventListener('click',function(){var m='جرّب لايف سات — أفضل تطبيق لمشاهدة المباريات والأفلام والمسلسلات\n٩٣ قناة + ١٢ فيلم، بدون إعلانات\n'+location.href;var ta=document.createElement('textarea');ta.value=m;document.body.appendChild(ta);ta.select();try{document.execCommand('copy')}catch(e){}ta.remove();tip('تم نسخ الرسالة ✅')});
document.addEventListener('contextmenu',function(e){e.preventDefault()});
document.addEventListener('dragstart',function(e){e.preventDefault()});
document.addEventListener('selectstart',function(e){if(e.target.tagName!=='INPUT')e.preventDefault()});
var vs=document.getElementById('vis');
function show(n){vs.textContent=(n||0).toLocaleString('en-US')}
function once(){try{return localStorage.getItem('ls_vis')==='1'}catch(e){return false}}
var seen=once();
var url='https://api.counterapi.dev/v1/livesat2026/visits/'+(seen?'':'up');
fetch(url,{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){var n=(d&&(d.count||d.value))||0;if(!n)throw 0;show(n);if(!seen)localStorage.setItem('ls_vis','1')}).catch(function(){
  var k='ls_local',n=(+localStorage.getItem(k)||0);if(!seen){n++;localStorage.setItem(k,n);localStorage.setItem('ls_vis','1')}show(n||1)});
})();
