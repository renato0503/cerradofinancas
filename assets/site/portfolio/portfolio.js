(()=>{
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)],R=document.documentElement;R.classList.add("js");
const calmo=matchMedia("(prefers-reduced-motion:reduce)"),largo=matchMedia("(min-width:1001px)");
const hb=$(".hb"),menu=$("#menu"),abre=v=>{menu.classList.toggle("on",v);hb.setAttribute("aria-expanded",v)};hb.onclick=()=>abre(!menu.classList.contains("on"));menu.onclick=e=>e.target.closest("a")&&abre(false);addEventListener("keydown",e=>{if(e.key=="Escape"&&menu.classList.contains("on")){abre(false);hb.focus()}});
/* a esteira anda com a rolagem */
const li=$(".linha"),im=$("img",li);let x=0,r=0,t0=0;
const passo=t=>{const f=Math.max(0,im.offsetWidth-li.clientWidth),a=calmo.matches?0:Math.min(1,scrollY/(innerHeight*.9))*f*.8,k=1-Math.exp(-Math.min(64,Math.max(0,t-t0))/120);t0=t;x+=(a-x)*k;if(Math.abs(a-x)<.2)x=a;im.style.transform=`translate3d(${-x}px,0,0)`;r=x!=a?requestAnimationFrame(passo):0};
const anda=()=>{if(!r){t0=performance.now();r=requestAnimationFrame(passo)}};addEventListener("scroll",anda,{passive:true});addEventListener("resize",anda);
/* vitrine: o desenho da peça aberta */
const P=$$(".gr details"),V=$(".vitrine"),Z=new Map;P.forEach(d=>{const s=$("svg",d).cloneNode(true);s.removeAttribute("role");V.append(s);Z.set(d,s)});
let atual=null;const mostra=d=>{const s=Z.get(d);if(!s||s===atual)return;V.querySelectorAll(".sai").forEach(z=>z.classList.remove("sai"));if(atual){atual.classList.remove("on");atual.classList.add("sai")}s.classList.add("on");atual=s};
mostra(P[0]);
/* na rolagem, a vitrine acompanha a peça que passa no meio da tela; o mouse manda mais */
let sob=null,agenda=0;const segue=()=>{agenda=0;if(!largo.matches||sob)return;const y=innerHeight*.45,d=P.find(d=>{const b=d.getBoundingClientRect();return b.height&&b.top<=y&&b.bottom>y});if(d)mostra(d)};addEventListener("scroll",()=>{if(!agenda)agenda=requestAnimationFrame(segue)},{passive:true});
matchMedia("(hover:hover)").matches&&P.forEach(d=>{d.onmouseenter=()=>{sob=d;mostra(d)};d.onmouseleave=()=>{sob=null}});
P.forEach(d=>{d.addEventListener("toggle",()=>{if(d.open){P.forEach(o=>o!==d&&(o.open=false));mostra(d)}});
 const s=$("summary",d);s.addEventListener("click",()=>{if(d.open)return;const y=s.getBoundingClientRect().top;requestAnimationFrame(()=>requestAnimationFrame(()=>scrollBy({top:s.getBoundingClientRect().top-Math.min(y,Math.max(110,innerHeight*.3)),behavior:"instant"})))})});
const doEnd=()=>{const d=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(d&&Z.has(d)){filtra("");d.open=true;d.scrollIntoView()}};
/* filtro */
const F=$$(".filtros button"),G=$$(".gr");function filtra(f){F.forEach(b=>b.setAttribute("aria-pressed",b.dataset.f==f));G.forEach(g=>g.hidden=!!f&&g.dataset.g!=f);const a=P.find(d=>d.open);if(f&&(!a||a.closest(".gr").hidden)){const d=$(`.gr[data-g="${f}"] details`);d.open=true}}
F.forEach(b=>b.onclick=()=>filtra(b.dataset.f));addEventListener("hashchange",doEnd);doEnd();
/* minha lista */
const C=$("#cesto"),ul=$("ul",C),tx=$("p",C),en=$("#envia"),L=new Map,junta=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+" e "+a.at(-1);
const atualiza=()=>{const n=[...L.keys()];C.hidden=!n.length;R.classList.toggle("com-cesto",!!n.length);tx.textContent=n.length>3?`${n.length} peças na sua lista`:junta(n);en.href="https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(`Olá! Montei uma lista no portfólio da Cerrado Tech: ${junta(n)}. Quero conversar sobre o meu caso.`)};
$$(".por").forEach(b=>b.onclick=()=>{const n=b.dataset.n,tem=L.has(n);if(tem){L.get(n).remove();L.delete(n)}else{const l=document.createElement("li");l.append($("svg",b.closest("details")).cloneNode(true));l.setAttribute("aria-hidden","true");ul.append(l);L.set(n,l)}b.setAttribute("aria-pressed",!tem);$("span",b).textContent=tem?"Pôr na minha lista":"Na lista. Tirar?";atualiza()});
$("#limpa").onclick=()=>{L.forEach(l=>l.remove());L.clear();$$(".por").forEach(b=>{b.setAttribute("aria-pressed",false);$("span",b).textContent="Pôr na minha lista"});atualiza()};
})();
