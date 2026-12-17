/* cada ação bate o carimbo e entra no histórico com a hora do aparelho */
(()=>{
const $=s=>document.querySelector(s),img=$("#car"),log=$("#log"),calmo=matchMedia("(prefers-reduced-motion:reduce)"),F=[];let id=0,vez=0;
const carrega=()=>{for(let k=0;k<18;k++){const m=new Image;m.src=`/assets/site/compliance/carimbo/${String(k).padStart(3,"0")}.webp`;m.decode().then(()=>F[k]=m,()=>{})}};
document.readyState=="complete"?carrega():addEventListener("load",carrega);
function bate(){if(calmo.matches)return;cancelAnimationFrame(id);const t0=performance.now(),p=t=>{const s=(t-t0)/1000,k=s<.75?Math.floor(s/.75*11):s<1.3?10:Math.min(18,11+Math.floor((s-1.3)/.45*7));const m=F[k>17?0:k];if(m)img.src=m.src;if(k<18)id=requestAnimationFrame(p)};id=requestAnimationFrame(p)}
document.querySelectorAll(".acoes button").forEach(b=>b.onclick=()=>{if(!vez++)log.textContent="";const l=document.createElement("li"),t=document.createElement("time"),s=document.createElement("span"),d=new Date;t.dateTime=d.toISOString();t.textContent=d.toLocaleTimeString("pt-BR");s.textContent=b.dataset.x?"Você tentou apagar o histórico. Recusado, e a tentativa ficou registrada.":`Você ${b.dataset.a}.`;if(b.dataset.x)s.className="x";l.append(t,s);log.prepend(l);while(log.children.length>6)log.lastChild.remove();bate()});
})();
