(function(){
var K="tm_pick",d=document;
function get(){try{var a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a.filter(function(x){return /^[a-z]+$/.test(x)}):[]}catch(e){return[]}}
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
var g=d.getElementById("grid");if(!g)return;
var f={kind:"",size:""},q=d.getElementById("q"),cards=[].slice.call(g.children);
function norm(s){return s.toLowerCase().normalize("NFKC").replace(/[\u3041-\u3096]/g,function(c){return String.fromCharCode(c.charCodeAt(0)+96)})}
cards.forEach(function(c){c._w=norm(c.dataset.words)});
function run(){var t=norm(q.value.trim()).split(/\s+/),n=0;
  cards.forEach(function(c){var ok=(!f.kind||c.dataset.kind.split(" ").indexOf(f.kind)>=0)&&(!f.size||c.dataset.size===f.size)&&t.every(function(x){return c._w.indexOf(x)>=0});c.hidden=!ok;if(ok)n++});
  d.getElementById("cnt").textContent=n;d.getElementById("none").hidden=n>0}
q.addEventListener("input",run);
d.querySelectorAll("[data-f]").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.f,on=f[k]===b.dataset.v;f[k]=on?"":b.dataset.v;
  d.querySelectorAll('[data-f="'+k+'"]').forEach(function(x){x.setAttribute("aria-pressed",f[k]===x.dataset.v)});run()})});
if(q.value)run();
})();
