(()=>{
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)],R=document.documentElement;
R.classList.add("js");
const calmo=matchMedia("(prefers-reduced-motion:reduce)"),emPe=matchMedia("(max-aspect-ratio:1/1)");
const A="/assets/site/cerraai/",N=45;

/* menu */
const hb=$(".hb"),menu=$("#menu"),abre=v=>{menu.classList.toggle("on",v);hb.setAttribute("aria-expanded",v);topo.classList.toggle("fundo",v||scrollY>30)},topo=$("#topo");
hb.onclick=()=>abre(!menu.classList.contains("on"));menu.onclick=e=>e.target.closest("a")&&abre(false);
addEventListener("keydown",e=>{if(e.key=="Escape"&&menu.classList.contains("on")){abre(false);hb.focus()}});
addEventListener("scroll",()=>topo.classList.toggle("fundo",menu.classList.contains("on")||scrollY>(R.classList.contains("vivo")?innerHeight*1.6:20)),{passive:true});

/* conversa */
const Q=[["Qual é a multa se a gente encerrar o contrato antes?","Dois por cento ao mês sobre o saldo devedor, com aviso de 30 dias. Está na cláusula 8.2.","contrato.pdf, p. 12"],
["Até quando o cliente pode devolver a peça?","Até 7 dias corridos depois da entrega. Está no item 3 da página de trocas.","manual.docx, p. 5"],
["O que ficou combinado na reunião de segunda?","A Ana manda o orçamento até quinta e o Paulo confirma o prazo com o fornecedor.","reuniao.m4a, 12:40"]];
const per=$("#per"),res=$("#res"),cita=$("#cita");let digita=0;
function pergunta(i,anima=true){
  $$(".pergs button").forEach((b,k)=>b.setAttribute("aria-pressed",k==i));per.textContent=Q[i][0];cita.textContent=Q[i][2];cita.dataset.i=i;
  clearInterval(digita);res.classList.remove("esc");cita.classList.remove("some");
  if(!anima||calmo.matches){res.textContent=Q[i][1];return}
  const w=Q[i][1].split(" ");let n=0;res.textContent="";res.classList.add("esc");cita.classList.add("some");
  digita=setInterval(()=>{res.textContent=w.slice(0,++n).join(" ");if(n>=w.length){clearInterval(digita);res.classList.remove("esc");cita.classList.remove("some")}},62);
}
$$(".pergs button").forEach((b,i)=>b.onclick=()=>pergunta(i));cita.dataset.i=0;cita.addEventListener("click",()=>mostra(+cita.dataset.i));

/* documentos */
const docs=$$(".docs .doc"),abas=$$(".etiq [role=tab]");
function mostra(i,foco){docs.forEach((d,k)=>d.classList.toggle("on",k==i));abas.forEach((b,k)=>{b.setAttribute("aria-selected",k==i);b.tabIndex=k==i?0:-1});if(foco)abas[i].focus()}
abas.forEach((b,i)=>{b.onclick=()=>mostra(i);b.onkeydown=e=>{const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];if(d){e.preventDefault();mostra((i+d+3)%3,true)}}});mostra(0);
const ve=(els,fn,o)=>{const io=new IntersectionObserver(L=>L.forEach(x=>{if(x.isIntersecting){fn(x.target);io.unobserve(x.target)}}),o);els.forEach(e=>io.observe(e))};
ve([$(".docs")],()=>docs.forEach(d=>d.classList.add("lido")),{threshold:.35});
ve($$(".passos li"),e=>setTimeout(()=>e.classList.add("on"),$$(".passos li").indexOf(e)*220),{threshold:.6});

/* tarjas */
const tj=$$(".tj"),todas=$("#todas"),vira=(b,v)=>{b.dataset.t??=b.textContent;b.classList.toggle("ab_",v);b.textContent=v?b.dataset.v:b.dataset.t;b.setAttribute("aria-pressed",v)};
const diz=()=>{const v=tj.every(b=>b.classList.contains("ab_"));todas.textContent=v?"Cobrir tudo":"Descobrir tudo";todas.setAttribute("aria-pressed",v)};
tj.forEach(b=>b.onclick=()=>{vira(b,!b.classList.contains("ab_"));diz()});
todas.onclick=()=>{const v=!tj.every(b=>b.classList.contains("ab_"));tj.forEach((b,k)=>setTimeout(()=>{vira(b,v);diz()},k*90))};

/* zero: há quanto tempo a pessoa está aqui */
const rel=$("#relogio"),t0=Date.now();const tic=()=>{const s=Math.round((Date.now()-t0)/1000),m=s/60|0;rel.textContent=`Você está nesta página há ${m?m+" min e ":""}${s%60} s. Na sua empresa, a conta ainda seria 0.`};
let anda=0;new IntersectionObserver(([x])=>{clearInterval(anda);if(x.isIntersecting){tic();anda=setInterval(tic,1000)}}).observe(rel);

/* vídeos só carregam ao tocar */
$$("figure a").forEach(a=>a.onclick=e=>{e.preventDefault();$$(".fila video").forEach(v=>v.pause());const v=document.createElement("video");Object.assign(v,{src:a.parentNode.dataset.v,poster:a.firstElementChild.src,controls:true,playsInline:true,autoplay:true});a.replaceWith(v);v.focus()});

/* pedido */
const area=$("#area"),doc=$("#doc"),msg=$("#msg"),escreve=()=>msg.value=`Olá! Trabalho com ${area.value} e quero ver a Cerra.AI respondendo sobre ${doc.value}.`;
area.onchange=doc.onchange=escreve;escreve();$("#pedido").onsubmit=e=>{e.preventDefault();open("https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(msg.value),"_blank","noopener")};$$(".areas details").forEach(d=>d.addEventListener("toggle",()=>{if(d.open&&d.dataset.mexeu){area.value=d.dataset.a;escreve()}}));$$(".areas summary").forEach(s=>s.addEventListener("click",()=>s.parentNode.dataset.mexeu=1));

/* o cabo */
const palco=$(".palco"),cena=$(".cena"),tela=$("#filme"),cx=tela.getContext("2d"),luz=$("#luz"),pega=$("#pega"),poster=$("#poster");
let Im=[],lado="",atual=-1,solto=false;
const url=(k,l=lado)=>`${A}cabo-${l}/${String(k).padStart(2,"0")}.webp`;
/* celular em pé: página corrida; o cabo (sete fotos no lugar das 45) sai enquanto a abertura sobe, sem cena presa */
const LV=[0,8,16,24,32,38,44],leves=[poster],eLeve=()=>R.classList.contains("leve");let pediu=false;
const gesto=new Promise(r=>{if(scrollY>10)r();["scroll","pointerdown","wheel","touchstart","keydown"].forEach(e=>addEventListener(e,r,{once:true,passive:true}))});
function busca(){if(pediu)return;pediu=true;[6,1,2,3,4,5].forEach(i=>{const m=new Image;m.alt="";m.className="lv";m.decoding="async";m.onload=()=>{leves[i]=m;tela.before(m);m.offsetWidth;leve()};m.src=url(LV[i],"m")})}
function leve(){const k=alvo();let i=0;LV.forEach((q,j)=>{if(Math.abs(q-k)<Math.abs(LV[i]-k))i=j});while(i>0&&!leves[i])i--;leves.forEach((m,j)=>j&&m.classList.toggle("on",j==i))}
gesto.then(()=>eLeve()&&busca());
let puxou=0;const segue=()=>{if(scrollY<4&&!viagem)puxou=0;p1=Math.max(puxou,Math.min(1,Math.max(0,scrollY-10)/(innerHeight*.3)));leve();sinal(p1<.3)};
const desl=$(".conversa .desl"),sinal=v=>{if(desl.classList.contains("lig")!=v){desl.classList.toggle("lig",v);desl.lastChild.textContent="internet: "+(v?"ligada":"desligada")}};
function carrega(){
  const l=emPe.matches?"m":"w";if(l==lado)return;lado=l;const I=Im=[];atual=-1;
  /* primeiro o último quadro e os espaçados, depois o resto: já dá para puxar antes de tudo chegar */
  const ordem=[0,N-1,...[8,4,2,1].flatMap(p=>Array.from({length:N/p|0},(_,k)=>k*p))].filter((k,i,v)=>v.indexOf(k)==i);let i=0;
  const prox=async()=>{while(i<ordem.length&&I===Im){const k=ordem[i++],m=new Image;m.src=url(k,l);try{await m.decode();if(I===Im){I[k]=m;if(k==0||Math.abs(k-alvo())<9)pinta(true)}}catch{}}};
  for(let k=0;k<5;k++)prox();
}
const alvo=()=>Math.round(p1*(N-1));let p1=0,p=0,topoP=0,curso=1;
function pinta(forca){
  let k=alvo(),m=Im[k];if(!m)for(let d=1;d<N&&!m;d++)m=Im[k-d]||Im[k+d];if(!m||(m===atual&&!forca))return;atual=m;
  const w=tela.width,h=tela.height,e=Math.max(w/m.width,h/m.height),px=emPe.matches?.5:1;cx.drawImage(m,(w-m.width*e)*px,(h-m.height*e)/2,m.width*e,m.height*e);
}
function mede(){const d=Math.min(devicePixelRatio||1,emPe.matches?2:1.5);tela.width=cena.clientWidth*d;tela.height=cena.clientHeight*d;topoP=palco.offsetTop;curso=Math.max(1,palco.offsetHeight-innerHeight);carrega();pinta(true)}
function estado(){const off=p1>.15;cena.classList.toggle("fora",off);luz.classList.toggle("off",off);luz.lastElementChild.textContent=off?"internet: desligada":"internet: ligada";const s=p1>.93;if(s!=solto){solto=s;cena.classList.toggle("solto",s);if(s)pergunta(+cita.dataset.i);else clearInterval(digita)}}
const FIM=.62; /* parte da rolagem presa em que o cabo sai; o resto é para ler a conversa */
let ult=0,rod=0;
function quadro(t){const dt=Math.min(64,Math.max(0,t-ult));ult=t;p=Math.min(1,Math.max(0,(scrollY-topoP)/curso/FIM));p1+=(p-p1)*(1-Math.exp(-dt/90));if(Math.abs(p-p1)<.0008)p1=p;pinta();estado();rod=p1!=p?requestAnimationFrame(quadro):0}
const acorda=()=>{if(!rod){ult=performance.now();rod=requestAnimationFrame(quadro)}};
let viagem=0;
function vai(y,ms){cancelAnimationFrame(viagem);const a=scrollY,i=performance.now();const f=t=>{const u=Math.min(1,Math.max(0,(t-i)/ms)),e=u<.5?2*u*u:1-(2-2*u)**2/2;scrollTo({top:a+(y-a)*e,behavior:"instant"});if(u<1)viagem=requestAnimationFrame(f)};viagem=requestAnimationFrame(f)}
["wheel","touchstart","keydown"].forEach(e=>addEventListener(e,()=>cancelAnimationFrame(viagem),{passive:true}));
const ate=()=>topoP+curso*(FIM+.06);
$("#puxar").onclick=()=>{if(eLeve()){busca();const desce=()=>{const y=$("#conversa").getBoundingClientRect().top+scrollY-66;calmo.matches?scrollTo(0,y):vai(y,900)};if(calmo.matches){puxou=1;segue();desce();return}
  cancelAnimationFrame(viagem);const i=performance.now(),f=t=>{puxou=Math.min(1,Math.max(0,(t-i)/650));segue();viagem=puxou<1?requestAnimationFrame(f):0;if(puxou==1)setTimeout(desce,180)};viagem=requestAnimationFrame(f)}
  else if(R.classList.contains("vivo"))vai(ate(),1900);else{p1=1;cena.classList.add("puxado");poster.parentNode.querySelectorAll("source").forEach(s=>s.srcset=url(N-1,"m"));poster.src=url(N-1,emPe.matches?"m":"w");luz.classList.add("off");luz.lastElementChild.textContent="internet: desligada";$("#conversa").scrollIntoView()}};
/* arrastar o plugue rola a página: rolagem, botão e mão contam a mesma história */
let mao=null;
pega.onpointerdown=e=>{cancelAnimationFrame(viagem);mao={x:e.clientX,y:e.clientY,s:scrollY};pega.setPointerCapture(e.pointerId);pega.classList.add("na-mao");cena.classList.add("puxando")};
pega.onpointermove=e=>{if(!mao)return;const d=Math.hypot(e.clientX-mao.x,e.clientY-mao.y)/(Math.min(innerWidth,innerHeight)*.5);scrollTo({top:Math.min(ate(),mao.s+d*curso*FIM),behavior:"instant"})};
pega.onpointerup=pega.onpointercancel=()=>{if(!mao)return;const f=(scrollY-topoP)/curso/FIM;mao=null;pega.classList.remove("na-mao");cena.classList.remove("puxando");vai(f>.22?ate():topoP,f>.22?900*(1.15-Math.min(1,f)):420)};
const baixa=matchMedia("(max-height:520px)"); /* celular deitado: sem cena presa */
function liga(){const l=emPe.matches&&!baixa.matches,v=!calmo.matches&&!baixa.matches&&!l;R.classList.toggle("vivo",v);R.classList.toggle("leve",l);if(l){cena.classList.remove("fora","solto","puxado");if(scrollY>10)busca();segue()}else sinal(false);if(v){mede();p1=p=Math.min(1,Math.max(0,(scrollY-topoP)/curso/FIM));estado();pinta(true);acorda()}else tela.width=0}
addEventListener("scroll",()=>eLeve()?segue():R.classList.contains("vivo")&&acorda(),{passive:true});
let larg=innerWidth;addEventListener("resize",()=>{if(R.classList.contains("vivo")&&(innerWidth!=larg||innerWidth>1000||emPe.matches)){larg=innerWidth;mede();acorda()}});
calmo.addEventListener("change",liga);emPe.addEventListener("change",liga);baixa.addEventListener("change",liga);liga();addEventListener("load",()=>R.classList.contains("vivo")&&mede());
})();
