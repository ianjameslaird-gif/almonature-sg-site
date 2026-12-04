(function(){
var b=document.querySelector('.burger'),m=document.getElementById('mnav');
if(b&&m){b.addEventListener('click',function(){var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o)})}
// gallery
document.querySelectorAll('[data-gal]').forEach(function(g){
  var main=g.querySelector('.main'),ths=g.querySelectorAll('.ths button');
  ths.forEach(function(t,i){t.addEventListener('click',function(){main.scrollTo({left:main.clientWidth*i,behavior:'smooth'})})});
  main.addEventListener('scroll',function(){var i=Math.round(main.scrollLeft/main.clientWidth);ths.forEach(function(t,j){t.setAttribute('aria-current',j===i)})},{passive:true});
});
// listing filters
var L=document.querySelector('[data-listing]');
if(!L)return;
var cards=[].slice.call(L.querySelectorAll('.pc')),boxes=[].slice.call(document.querySelectorAll('.filters input[type=checkbox]')),
q=document.getElementById('q'),cnt=document.getElementById('count'),empty=document.getElementById('empty'),tabs=[].slice.call(document.querySelectorAll('[data-type]'));
var type='';
function apply(){
  var sel={};boxes.forEach(function(x){if(x.checked){(sel[x.name]=sel[x.name]||[]).push(x.value)}});
  var term=(q.value||'').trim().toLowerCase(),n=0;
  cards.forEach(function(c){
    var ok=(!type||c.dataset.type===type);
    for(var k in sel){var v=(c.dataset[k]||'').split(' ');if(!sel[k].some(function(s){return v.indexOf(s)>-1})){ok=false;break}}
    if(ok&&term&&c.dataset.s.indexOf(term)<0)ok=false;
    c.hidden=!ok;if(ok)n++;
  });
  cnt.textContent=n+(n===1?' product':' products');empty.hidden=n>0;
  tabs.forEach(function(t){t.setAttribute('aria-pressed',t.dataset.type===type)});
  var p=new URLSearchParams();if(type)p.set('type',type);for(var k in sel)p.set(k,sel[k].join(','));if(term)p.set('q',term);
  var s=p.toString();history.replaceState(null,'',s?'?'+s:location.pathname);
}
var p=new URLSearchParams(location.search);type=p.get('type')||'';
boxes.forEach(function(x){var v=(p.get(x.name)||'').split(',');if(v.indexOf(x.value)>-1){x.checked=true;var d=x.closest('details');if(d)d.open=true}});
if(p.get('q'))q.value=p.get('q');
boxes.forEach(function(x){x.addEventListener('change',apply)});q.addEventListener('input',apply);
tabs.forEach(function(t){t.addEventListener('click',function(e){e.preventDefault();type=t.dataset.type;apply()})});
document.getElementById('clear').addEventListener('click',function(){boxes.forEach(function(x){x.checked=false});q.value='';type='';apply()});
var ft=document.querySelector('.ftoggle'),fw=document.querySelector('.filters-wrap');
if(ft)ft.addEventListener('click',function(){var o=fw.classList.toggle('open');ft.setAttribute('aria-expanded',o)});
apply();
})();
