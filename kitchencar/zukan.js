(function(){
var K="tm_pick",d=document;
var mb=d.getElementById("mb");if(mb)mb.onclick=function(){mb.previousElementSibling.classList.add("all")};
function get(){try{var a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a.filter(function(x){return /^[a-z0-9]+$/.test(x)}):[]}catch(e){return[]}}
function set(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
function ev(n,p){if(window.gtag)gtag("event",n,p||{})}
var mem=get();
function draw(){
  d.querySelectorAll("[data-pick]").forEach(function(b){var on=mem.indexOf(b.dataset.pick)>=0;b.setAttribute("aria-pressed",on);b.firstElementChild.textContent=on?"選択中":b.dataset.l});
  var bar=d.querySelector(".pickbar");if(!bar)return;
  bar.hidden=!mem.length;d.body.classList.toggle("has-pick",!!mem.length);
  bar.querySelector("[data-n]").textContent=mem.length;
  var a=bar.querySelector("[data-go]");a.href=a.getAttribute("href").split("?")[0]+"?cars="+mem.join(",");
}
d.addEventListener("click",function(e){
  var b=e.target.closest("[data-pick]");
  if(b){var i=mem.indexOf(b.dataset.pick);if(i>=0)mem.splice(i,1);else{mem.push(b.dataset.pick);ev("zukan_pick",{car:b.dataset.pick})}set(mem);draw();return}
  var c=e.target.closest("[data-call]");if(c)ev("zukan_consult",{car:c.dataset.call});
  if(e.target.closest("[data-go]"))ev("zukan_consult",{car:mem.join(",")});
});
window.addEventListener("pageshow",function(){mem=get();draw()});
draw();
d.querySelectorAll(".one").forEach(function(o){
  var x=o.querySelector(".lbx"),im=x.querySelector("img"),cp=x.querySelector("figcaption"),P=[].slice.call(o.querySelectorAll(".ph [data-z] img,.film [data-z] img")),n=0;
  function show(k){n=(k+P.length)%P.length;im.src=P[n].currentSrc||P[n].src;im.alt=P[n].alt;cp.textContent=P[n].alt}
  o.addEventListener("click",function(e){var z=e.target.closest("[data-z]"),b=e.target.closest("[data-x]"),l=e.target.closest("[data-lot]");
    if(z){show(+z.dataset.z);x.showModal();ev("zukan_photo");return}
    if(b){if(b.dataset.x==="0")x.close();else show(n+(+b.dataset.x));return}
    if(l){var L=l.closest(".lot");L.dataset.now=l.dataset.lot;L.querySelectorAll("[data-lot]").forEach(function(q){q.setAttribute("aria-pressed",q===l)});L.querySelectorAll("[data-lt]").forEach(function(q){q.hidden=q.dataset.lt!==l.dataset.lot});return}
    if(e.target===x||e.target.tagName==="FIGURE")x.close()});
  x.addEventListener("keydown",function(e){if(e.key==="ArrowRight")show(n+1);if(e.key==="ArrowLeft")show(n-1)});
  var sx=0;x.addEventListener("touchstart",function(e){sx=e.changedTouches[0].clientX},{passive:true});x.addEventListener("touchend",function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>45)show(n+(dx<0?1:-1))},{passive:true});
});
var sl=d.getElementById("sl");
if(sl){var sw=sl.parentNode,tm=0,hold=false;
  function step(v){var w=sl.children[2].offsetLeft-sl.children[0].offsetLeft,m=sl.scrollWidth-sl.clientWidth,c=sl.scrollLeft,k=v*w;
    if(v>0&&c>=m-4)sl.scrollTo({left:0,behavior:"smooth"});else if(v<0&&c<=4)sl.scrollTo({left:m,behavior:"smooth"});else sl.scrollBy({left:k,behavior:"smooth"})}
  function stop(){clearInterval(tm);tm=0}
  sw.addEventListener("click",function(e){var b=e.target.closest("[data-s]");if(b){stop();step(+b.dataset.s*2)}else if(e.target.closest("a"))ev("zukan_slide")});
  ["pointerdown","touchstart","wheel","keydown","focusin"].forEach(function(n){sw.addEventListener(n,stop,{passive:true})});
  sw.addEventListener("mouseenter",function(){hold=true});sw.addEventListener("mouseleave",function(){hold=false});
  if(!matchMedia("(prefers-reduced-motion:reduce)").matches)tm=setInterval(function(){if(!hold&&!d.hidden&&sl.getBoundingClientRect().bottom>0)step(1)},2800)}
var g=d.getElementById("grid");if(!g)return;
var f={size:""},q=d.getElementById("q"),bs=d.getElementById("base"),cards=[].slice.call(g.children),tile="";
function norm(s){return s.toLowerCase().normalize("NFKC").replace(/[\u3041-\u3096]/g,function(c){return String.fromCharCode(c.charCodeAt(0)+96)})}
cards.forEach(function(c){c._w=norm(c.dataset.words)});
var open=false,ga=d.getElementById("ga");ga.addEventListener("click",function(){open=true;run();cards[16].querySelector("a").focus({preventScroll:true})});
function run(){var t=norm(q.value.trim()).split(/\s+/),any=tile?norm(tile).split("|"):null,n=0,all=!open&&!f.size&&!bs.value&&!t[0]&&!any&&cards.length>18;g.classList.toggle("cut",all);ga.hidden=!all;
  cards.forEach(function(c){var ok=(!f.size||c.dataset.size===f.size)&&(!bs.value||c.dataset.base===bs.value)&&t.every(function(x){return c._w.indexOf(x)>=0})&&(!any||any.some(function(x){return c._w.indexOf(x)>=0}));c.hidden=!ok;if(ok)n++});
  d.getElementById("cnt").textContent=n;d.getElementById("none").hidden=n>0}
q.addEventListener("input",run);bs.addEventListener("change",run);
d.querySelectorAll("[data-q]").forEach(function(b){b.addEventListener("click",function(){tile=tile===b.dataset.q?"":b.dataset.q;d.querySelectorAll("[data-q]").forEach(function(x){x.setAttribute("aria-pressed",x.dataset.q===tile)});run();if(tile)ev("zukan_dish",{dish:tile})})});
d.querySelectorAll("[data-f]").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.f,on=f[k]===b.dataset.v;f[k]=on?"":b.dataset.v;
  d.querySelectorAll('[data-f="'+k+'"]').forEach(function(x){x.setAttribute("aria-pressed",f[k]===x.dataset.v)});run()})});
run();
var D=JSON.parse(d.getElementById("kd").textContent),ka=-1,kd=-1,kt=0,kn=d.getElementById("kn"),kl=d.getElementById("kl"),base0=kl.getAttribute("href"),last=D.areas.length,k0=[kn.textContent,d.getElementById("kc").textContent];
function kz(){var col=ka<0?last:ka,M=D.m[kt],mx=Math.max.apply(null,M.map(function(r){return r[col]}))||1,v=kd<0?D.all[kt][col]:M[kd][col];
  d.querySelectorAll("[data-d]").forEach(function(b){var k=+b.dataset.d,x=M[k][col];b.children[1].style.setProperty("--v",x/mx);b.children[2].textContent=x;b.setAttribute("aria-pressed",k===kd)});
  d.querySelectorAll("[data-a]").forEach(function(b){b.setAttribute("aria-pressed",+b.dataset.a===ka)});
  d.querySelectorAll("[data-t]").forEach(function(b){b.setAttribute("aria-pressed",+b.dataset.t===kt)});
  var al=ka<0&&kd<0&&!kt;kn.textContent=al?k0[0]:v;d.getElementById("ku").textContent=al?"店以上":"店";d.getElementById("kc").textContent=al?k0[1]:"登録しているお店の数";d.getElementById("kt").textContent=(ka<0?"全国":D.areas[ka])+"の"+(kd<0?"":"「"+D.dishes[kd]+"」の")+(kt?D.forms[kt]:"お店");
  var p=[];if(ka>=0)p.push("area="+ka);if(kd>=0)p.push("dish="+kd);if(kt)p.push("form="+kt);kl.setAttribute("href",base0+(p.length?"?"+p.join("&"):""))}
d.getElementById("kazu").addEventListener("click",function(e){var a=e.target.closest("[data-a]"),b=e.target.closest("[data-d]"),t=e.target.closest("[data-t]");if(t)kt=+t.dataset.t;else if(a)ka=+a.dataset.a;else if(b)kd=kd===+b.dataset.d?-1:+b.dataset.d;else return;kz();ev("zukan_count",{area:ka,dish:kd,form:kt})});
})();
