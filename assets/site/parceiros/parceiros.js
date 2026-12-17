/* comissão: fechamento, todo mês e doze meses de indicação */
(()=>{
const $=s=>document.querySelector(s),L=[...document.querySelectorAll("#its li")],Q=L.map((_,i)=>i?0:1),R=v=>v.toLocaleString("pt-BR",{style:"currency",currency:"BRL",maximumFractionDigits:0}),z=$("#t-z"),base=z.href.split("&text=")[0],bro=$("#bro");
for(let i=0;i<12;i++){const x=document.createElement("i");x.style.setProperty("--i",i);bro.append(x)}
L.forEach((l,i)=>{const n=l.querySelector("b").textContent,d=document.createElement("div");d.innerHTML='<button type="button">−</button><output>0</output><button type="button">+</button>';const [a,o,b]=d.children;a.setAttribute("aria-label","Menos "+n);b.setAttribute("aria-label","Mais "+n);a.onclick=()=>{Q[i]=Math.max(0,Q[i]-1);ver()};b.onclick=()=>{Q[i]=Math.min(20,Q[i]+1);ver()};l.append(d)});
function ver(){let p=0,r=0;L.forEach((l,i)=>{l.querySelector("output").textContent=Q[i];l.classList.toggle("tem",Q[i]>0);p+=Q[i]*l.dataset.p;r+=Q[i]*l.dataset.r});
 $("#t-p").textContent=R(p);$("#t-r").textContent=R(r);const mes=k=>p+r*k,max=Math.max(1,mes(12),3000);[...bro.children].forEach((b,i)=>b.style.setProperty("--h",mes(i+1)/max));
 const t=p*12+r*78;$("#t-a").textContent=t?`Indicando isso todo mês, com todos fechando e ficando, são ${R(t)} somados em doze meses.`:"Toque no + para somar uma indicação.";
 const e=L.filter((_,i)=>Q[i]).map(l=>l.querySelector("b").textContent);z.href=base+"&text="+encodeURIComponent("Olá! Quero ser parceiro da Cerrado."+(e.length?" Posso indicar clientes para: "+e.join(", ")+".":""))}ver();
})();
