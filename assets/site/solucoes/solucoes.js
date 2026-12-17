/* estante: filtrar puxa as gavetas do ramo, tocar abre a gaveta e troca o letreiro */
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],D=JSON.parse($("#dados").textContent),B=$$(".est .tq"),G=B.map((_,n)=>$(`.gv[data-n="${n}"]`)),R=$$(".ramos button"),calmo=matchMedia("(prefers-reduced-motion:reduce)"),em=G.map(()=>0),alvo=G.map(()=>0);let aberta=-1,ramo="",tic=0;
/* a gaveta vai de 0 (fechada) a 4 (toda aberta), um quadro por vez */
function pinta(n){if(G[n])[...G[n].children].forEach((i,k)=>i.classList.toggle("v",k==em[n]-1))}
function anda(){let mexe=0;em.forEach((e,n)=>{if(e!=alvo[n]){em[n]=calmo.matches?alvo[n]:e+Math.sign(alvo[n]-e);pinta(n);mexe=1}});tic=mexe?setTimeout(anda,55):0}
function manda(){G.forEach((g,n)=>{const max=g?g.children.length:0;alvo[n]=n==aberta?max:ramo&&B[n].dataset.r==ramo?Math.min(3,max):0;g?.classList.toggle("frente",n==aberta);B[n].setAttribute("aria-pressed",n==aberta)});if(!tic)anda()}
function abre(n){aberta=n;const v=n>=0,d=D[n],a=$("#abg");$("#dz").classList.toggle("sai",v);a.hidden=!v;if(v){$("#g-n").textContent=d.n;$("#g-t").textContent=`${d.t}. ${d.d}`;$("#g-i").replaceChildren(...d.i.map(t=>Object.assign(document.createElement("li"),{textContent:t})));$("#g-u").href=d.u;$("#g-u").setAttribute("aria-label","Conhecer "+d.n)}manda()}
B.forEach((b,n)=>b.onclick=()=>abre(aberta==n?-1:n));$("#g-f").onclick=()=>{const n=aberta;abre(-1);B[n]?.focus({preventScroll:true})};
R.forEach(r=>r.onclick=()=>{ramo=r.dataset.r;R.forEach(x=>x.setAttribute("aria-pressed",x==r));abre(-1);const p=B.find(b=>b.dataset.r==ramo),c=$(".rola");if(p&&c.scrollWidth>c.clientWidth)c.scrollTo({left:p.offsetLeft-30,behavior:calmo.matches?"auto":"smooth"})});
const liga=(k,v)=>$$(`.gov-t [data-k="${k}"]`).forEach(e=>e.classList.toggle("on",v));$$(".gov-t [data-k]").forEach(e=>{["pointerenter","focus"].forEach(t=>e.addEventListener(t,()=>liga(e.dataset.k,true)));["pointerleave","blur"].forEach(t=>e.addEventListener(t,()=>liga(e.dataset.k,false)))});
})();
