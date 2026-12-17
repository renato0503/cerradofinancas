/* quadro de chaves: cada módulo ligado acende a luz e mostra com quem conversa */
(()=>{
const $$=s=>[...document.querySelectorAll(s)],$=s=>document.querySelector(s),B=$$(".tq"),L=$$(".lig"),D=$$(".faz dl div"),on=new Set,fala=$("#fala"),lig=$("#lig"),zap=$("#zap"),base=zap.href.split("&text=")[0];
/* 0 financeiro 1 compras 2 estoque 3 vendas 4 produção 5 nota 6 filiais 7 painéis */
const J=[[3,2,"A venda baixa o saldo na hora."],[3,5,"O pedido vira nota sem digitar de novo."],[3,0,"A venda entra no contas a receber."],[1,2,"A mercadoria que chega soma no saldo."],[1,0,"A compra entra no contas a pagar."],[4,2,"A ordem de produção consome o material."],[4,1,"O material que falta vira pedido de compra."],[6,0,"Cada unidade separada, e o grupo somado."],[6,2,"A transferência sai de uma filial e entra na outra."],[7,0,"O caixa do dia aparece no gráfico."],[7,3,"A meta do mês se atualiza a cada pedido."]];
const nome=n=>B[n].getAttribute("aria-label");
function mostra(n){B.forEach((b,k)=>{const v=on.has(k);b.setAttribute("aria-pressed",v);L[k].classList.toggle("on",v);D[k].classList.toggle("on",v)});
 const c=[...on].sort(),li=J.filter(j=>on.has(j[0])&&on.has(j[1]));
 fala.textContent=on.has(n)?`${nome(n)}: ${D[n].querySelector("dd").textContent}`:c.length?`${nome(n)} desligado. Ficaram ${c.length} no quadro.`:"Tudo desligado. Toque nas chaves do quadro e veja o que cada uma liga.";
 const tem=new Set([...lig.children].map(l=>l.dataset.k));[...lig.children].forEach(l=>li.some(j=>j[0]+"-"+j[1]==l.dataset.k)||l.remove());
 li.forEach(j=>{const k=j[0]+"-"+j[1];if(tem.has(k))return;const l=document.createElement("li"),b=document.createElement("b");l.dataset.k=k;b.textContent=`${nome(j[0])} e ${nome(j[1])}: `;l.append(b,j[2]);lig.append(l)});
 $("#vaz").hidden=li.length>0;$("#vaz").textContent=c.length>1?"Entre essas chaves não há ligação direta. Ligue mais uma.":"Ligue duas chaves ou mais no quadro para ver as ligações.";
 zap.href=base+"&text="+encodeURIComponent(c.length?"Olá! Quero um ERP com "+c.map(nome).join(", ")+".":"Olá! Quero um ERP sob medida.")}
B.forEach((b,n)=>b.onclick=()=>{on.has(n)?on.delete(n):on.add(n);mostra(n)});
})();
