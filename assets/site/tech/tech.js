(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
/* cada peça acende quando o robô encaixa */
const mods=$$(".mods li");$(".palco").addEventListener("passo",e=>mods.forEach((m,i)=>m.classList.toggle("ok",e.detail>=.30+.073*(i+.82))));if(!document.documentElement.classList.contains("vivo"))mods.forEach(m=>m.classList.add("ok"));
/* mapa e lista apontam um para o outro */
const K=$$(".gov [data-k]"),liga=(k,v)=>K.forEach(a=>a.classList.toggle("on",v&&a.dataset.k==k));K.forEach(a=>{a.onpointerenter=a.onfocus=()=>liga(a.dataset.k,1);a.onpointerleave=a.onblur=()=>liga(a.dataset.k,0)});
/* monte o seu */
const C=$$("#pedido input[type=checkbox]"),S=$$(".chassi li"),msg=$("#msg"),pre=$("#previa"),junta=L=>L.length<2?L.join(""):L.slice(0,-1).join(", ")+" e "+L.at(-1);
const escreve=()=>{const L=C.filter(c=>c.checked).map(c=>c.value);C.forEach((c,i)=>S[i].classList.toggle("on",c.checked));$("#conta").textContent=`${L.length} de 9 peças`;$(".chassi").classList.toggle("cheio",L.length>0);msg.value=L.length?`Olá! Quero um sistema sob medida com ${junta(L)}.`:"Olá! Quero um sistema sob medida.";pre.textContent=L.length?"“"+msg.value+"”":"A mensagem vai pronta, com as peças que você marcar."};
C.forEach(c=>c.onchange=escreve);escreve();$("#pedido").onsubmit=e=>{e.preventDefault();open("https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(msg.value),"_blank","noopener")};
})();
