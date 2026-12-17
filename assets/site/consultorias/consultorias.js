/* quatro perguntas, do centro para fora: cada sim acende um anel */
(()=>{
const $=s=>document.querySelector(s),L=[...document.querySelectorAll("#tes li")],C=[...document.querySelectorAll("#alvo circle:not(.c)")].reverse(),V=[null,null,null,null],z=$("#an-z"),base=z.href.split("&text=")[0];
const N=["financeiro em ordem","números para decidir","imposto bem planejado","estrutura para escalar"];
function ver(){let k=V.findIndex(v=>v!==1);if(k<0)k=4;C.forEach((c,i)=>{c.classList.toggle("on",i<k);c.classList.toggle("aqui",i==k&&V[k]===0)});L.forEach((l,i)=>l.classList.toggle("espera",i>k));
 const o=$("#an-r"),fim=k==4||V[k]===0;z.hidden=!fim;
 o.textContent=k==4?"Os quatro anéis estão firmes. O próximo passo é manter o ritmo e olhar para o grupo.":V[k]===0?`Comece pelo anel ${k+1}: ${N[k]}.`+(k>1?" Os de dentro já sustentam esse passo.":k?" O de dentro já sustenta esse passo.":" Os outros dependem dele."):k?`${k} ${k==1?"anel firme":"anéis firmes"}. Responda a próxima.`:"Responda para acender os anéis.";
 z.href=base+"&text="+encodeURIComponent(k==4?"Olá! Fiz o teste dos anéis e os quatro estão firmes. Quero conversar sobre o próximo passo.":`Olá! Fiz o teste dos anéis e a minha empresa está em: ${N[k]}.`)}
L.forEach((l,i)=>l.querySelectorAll("button").forEach(b=>b.onclick=()=>{V[i]=+b.dataset.v;l.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x==b));ver()}));ver();
})();
