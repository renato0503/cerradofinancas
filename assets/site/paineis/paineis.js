(()=>{
const $=s=>document.querySelector(s),P=[...document.querySelectorAll(".pon")],M=$("#mesa"),g=(v,a,b)=>-135+270*(Math.min(b,Math.max(a,v))-a)/(b-a);
const faz=()=>{const v=+$("#ve").value,c=+$("#cu").value,a=+$("#av").value,m=(v-c)/v*100,t=Math.abs(m).toLocaleString("pt-BR",{maximumFractionDigits:1}),o=$("#pa");$("#ve-o").textContent=v+" mil";$("#cu-o").textContent=c+" mil";$("#av-o").textContent=a+"%";
 [g(v,0,200),g(m,-60,60),g(c,0,200)].forEach((x,i)=>P[i].style.setProperty("--a",x+"deg"));const mal=m<a;o.classList.toggle("mal",mal);
 o.textContent=m<0?`Aviso: o mês fechou no vermelho em ${Math.abs(v-c)} mil.`:mal?`Aviso: a margem está em ${t}%, abaixo dos ${a}% que você marcou.`:`Margem de ${t}%: sobram ${v-c} mil. Sem avisos.`};
M.oninput=faz;M.onsubmit=e=>e.preventDefault();faz();
})();
