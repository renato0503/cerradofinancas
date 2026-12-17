/* vender por qualquer canal tira a mesma caneca da prateleira */
(()=>{
const $=s=>document.querySelector(s),C=[...document.querySelectorAll(".can")],B=[...document.querySelectorAll(".can-b button")],log=$("#log"),ordem=[2,5,0,4,1,3];let n=0;
function ver(){const q=C.length-n;$("#est").textContent=q;$("#est-t").textContent=q==1?"caneca em todos os canais":q?"canecas em todos os canais":"canecas: saiu de venda nos quatro canais";B.forEach(b=>b.disabled=!q);$("#repor").hidden=!n}
B.forEach(b=>b.onclick=()=>{if(n>=C.length)return;C[ordem[n++]].classList.add("foi");if(n==1)log.textContent="";const l=document.createElement("li");l.textContent=`Venda ${n}, ${b.dataset.c}: saldo ${C.length-n} em todos`;log.prepend(l);while(log.children.length>3)log.lastChild.remove();ver()});
$("#repor").onclick=()=>{ordem.slice(0,n).forEach((k,i)=>{const c=C[k];c.classList.add("volta");c.classList.remove("foi");setTimeout(()=>{c.offsetWidth;c.classList.remove("volta")},40+i*70)});n=0;log.innerHTML="<li>Reposição: 6 canecas em todos os canais.</li>";ver();B[0].focus()};ver();
})();
