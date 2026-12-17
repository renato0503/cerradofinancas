(()=>{
const $=s=>document.querySelector(s),num=v=>Math.max(0,parseFloat(String(v).replace(/[^\d,]/g,"").replace(",","."))||0),R=v=>v.toLocaleString("pt-BR",{style:"currency",currency:"BRL",maximumFractionDigits:0});
const faz=()=>{const a=+$("#r1").value,b=+$("#r2").value,c=num($("#r3").value),n=Math.round(a*b/10);$("#o1").textContent=a;$("#o2").textContent=b;const o=$("#ro");o.textContent="";const t=document.createElement("b");t.textContent=R(n*c);o.append(t,n?`em ${n} ${n==1?"proposta que ficou":"propostas que ficaram"} sem resposta neste mês. Nem todas fechariam, mas ninguém voltou a perguntar.`:"parado. Aqui ninguém fica sem retorno.")};
$("#ret").oninput=faz;$("#ret").onsubmit=e=>e.preventDefault();$("#r3").onblur=e=>{e.target.value=num(e.target.value).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});faz()};faz();
})();
