(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],calmo=matchMedia("(prefers-reduced-motion:reduce)");
/* calculadora: cada tecla trava embaixo e imprime uma linha; apertar de novo solta e tira a linha */
const T=$$(".maq button"),I=$$(".maq .ap"),fita=$("#fita"),lin=$("#linhas"),visor=$("#visor"),maq=$(".maq"),on=new Set;
const busca=()=>I.forEach(i=>i.src||(i.src=i.dataset.src));"requestIdleCallback"in window?requestIdleCallback(busca,{timeout:2500}):setTimeout(busca,900);
const li=t=>{const e=document.createElement("li");e.textContent=t;return e},vazia=()=>{lin.replaceChildren(li("> aperte uma tecla"))};vazia();visor.textContent="OLÁ";
const sobe=h=>!calmo.matches&&h>0&&fita.animate([{transform:`translateY(${h}px)`},{transform:"none"}],{duration:420,easing:"steps(9)"});
function escreve(novo){const a=fita.offsetHeight;if(!on.size)vazia();else lin.replaceChildren(...[...on].map(n=>li("+ "+T[n].dataset.l)));sobe(fita.offsetHeight-a)}
const pulsa=n=>{I[n]?.classList.add("on");setTimeout(()=>I[n]?.classList.remove("on"),170)};
const limpa=()=>{on.forEach(n=>{I[n]?.classList.remove("on");T[n].setAttribute("aria-pressed",false)});on.clear()};
T.forEach((b,n)=>b.onclick=()=>{
  busca();const t=b.dataset.t;
  if(t=="C"){pulsa(n);limpa();escreve();visor.textContent="0";return}
  if(t=="="){pulsa(n);const L=[...on].map(k=>T[k].dataset.l),s=L.length?"Olá! A minha empresa precisa de:\n"+L.map(x=>"- "+x).join("\n"):"Olá! Quero falar sobre contabilidade.";visor.textContent="ENVIADO";open("https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(s),"_blank","noopener");maq.classList.add("rasga");setTimeout(()=>{maq.classList.remove("rasga");limpa();vazia();sobe(fita.offsetHeight)},calmo.matches?0:800);return}
  const v=!on.has(n);v?on.add(n):on.delete(n);I[n]?.classList.toggle("on",v);b.setAttribute("aria-pressed",v);visor.textContent=v?t:on.size+(on.size==1?" ITEM":" ITENS");escreve()});
/* o mês: o carimbo cai quando a linha chega ao meio da tela */
const io=new IntersectionObserver(E=>E.forEach(e=>{if(e.isIntersecting){e.target.classList.add("ok");io.unobserve(e.target)}}),{rootMargin:"0px 0px -28% 0px"});$$(".rolo li").forEach(e=>io.observe(e));
/* auditoria */
const par=$(".par"),res=$("#res"),fim=res.textContent;res.textContent="";
$$(".tira button").forEach(b=>b.onclick=()=>{const l=b.parentNode;if(l.classList.contains("dif")){par.classList.add("achou");res.textContent=fim}else if(!par.classList.contains("achou")){l.classList.add("certo");res.textContent=b.firstChild.textContent+" confere. Procure outra."}});
})();
