(()=>{
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)],R$=v=>v.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
/* aceita 10.000,50 e 10000.50 */
const num=s=>{s=String(s).replace(/[^\d.,]/g,"");if(!s)return NaN;if(s.includes(","))s=s.replace(/\./g,"").replace(",",".");else if(/^\d{1,3}(\.\d{3})+$/.test(s))s=s.replace(/\./g,"");return parseFloat(s)};
const P=$$(".pp"),valor=$("#valor"),ver=$("#ver");let texto="";
function conta(){
  const V=num(valor.value),okV=V>0&&V<1e9;valor.classList.toggle("ruim",!okV);
  const L=P.map(p=>{const[ti,ni,fi]=$$("input",p),t=num(ti.value),n=Math.round(num(ni.value)),f=fi.value.trim()?num(fi.value):0,bt=t>=0&&t<=30,bn=n>0&&n<=480,bf=f>=0;ti.classList.toggle("ruim",!bt);ni.classList.toggle("ruim",!bn);fi.classList.toggle("ruim",!bf);
    const ok=okV&&bt&&bn&&bf,i=t/100,pa=ok?(i?V*i/(1-(1+i)**-n):V/n):0,to=pa*n+f;$(".pa",p).textContent=ok?`${n} x ${R$(pa)}`:"-";$(".cu",p).textContent=ok?R$(to-V):"-";$(".to",p).textContent=ok?R$(to):"-";return{p,l:p.dataset.p,ok,t,n,f,pa,to,cu:to-V}});
  const B=L.filter(x=>x.ok).sort((a,b)=>a.cu-b.cu),m=B[0];P.forEach(p=>p.classList.toggle("vence",B.length>1&&p==m.p&&B[1].cu-m.cu>.005));
  if(B.length<2)ver.textContent="Preencha ao menos duas propostas para comparar.";
  else if(B[1].cu-m.cu<=.005)ver.textContent="As propostas mais baratas empatam no custo.";
  else{const u=B.at(-1),menor=[...B].sort((a,b)=>a.t-b.t)[0],cara=[...B].sort((a,b)=>b.pa-a.pa)[0];ver.textContent=`A proposta ${m.l} custa ${R$(u.cu-m.cu)} a menos que a ${u.l} até a última parcela.`+(menor.l!=m.l&&menor.t<m.t?` E a ${menor.l} tem a menor taxa.`:"")+(cara.l==m.l&&m.n<u.n?" Como o prazo é menor, confira se a parcela cabe no mês.":"")}
  texto=`Olá! Quero comparar propostas de crédito de ${okV?R$(V):"valor a definir"}:\n`+B.sort((a,b)=>a.l<b.l?-1:1).map(x=>`- Proposta ${x.l}: ${String(x.t).replace(".",",")}% ao mês, ${x.n} parcelas, tarifas ${R$(x.f)}, total ${R$(x.to)}`).join("\n")}
$("#comp").oninput=conta;conta();$("#comp").onsubmit=e=>{e.preventDefault();open("https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(texto),"_blank","noopener")};
})();
