(()=>{
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)],R=document.documentElement;R.classList.add("js");
const calmo=matchMedia("(prefers-reduced-motion:reduce)"),emPe=matchMedia("(max-aspect-ratio:1/1)"),baixa=matchMedia("(max-height:520px)"),A="/assets/site/inicio/",N=101;
/* menu */
const hb=$(".hb"),menu=$("#menu"),topo=$("#topo"),palco=$(".palco"),cena=$(".cena");
const fundo=()=>topo.classList.toggle("fundo",menu.classList.contains("on")||scrollY>(R.classList.contains("vivo")?palco.offsetHeight-innerHeight*.5:20));
const abre=v=>{menu.classList.toggle("on",v);hb.setAttribute("aria-expanded",v);fundo()};
hb.onclick=()=>abre(!menu.classList.contains("on"));menu.onclick=e=>e.target.closest("a")&&abre(false);
addEventListener("keydown",e=>{if(e.key=="Escape"&&menu.classList.contains("on")){abre(false);hb.focus()}});addEventListener("scroll",fundo,{passive:true});
/* mecanismo: um quadro para cada pedaço da rolagem */
const tela=$("#filme"),cx=tela.getContext("2d"),Q=$$(".q").map(e=>({e,de:+e.dataset.de,ate:+e.dataset.ate,p:+e.dataset.p||0})),G=$$(".rodas a");
let Im=[],lado="",atual=null,p=0,p1=0,topoP=0,curso=1,rod=0,ult=0,viagem=0;
/* só o esqueleto da sequência carrega antes do primeiro gesto */
const gesto=new Promise(r=>{if(scrollY>10)r();["scroll","pointerdown","wheel","touchstart","keydown"].forEach(e=>addEventListener(e,r,{once:true,passive:true}))});
const url=(k,l=lado)=>`${A}mec-${l}/${String(k).padStart(3,"0")}.webp`,alvo=()=>Math.round(p1*(N-1));
function carrega(){
  const l=emPe.matches?"m":"w";if(l==lado)return;lado=l;const I=Im=[];atual=null;
  const poupa=navigator.connection?.saveData,passos=poupa?[12,4]:[12,6,3,1],base=Math.ceil(N/12);
  const ordem=passos.flatMap(s=>Array.from({length:Math.ceil(N/s)},(_,k)=>Math.min(N-1,k*s))).filter((k,i,v)=>v.indexOf(k)==i);let i=0;
  const prox=async()=>{while(i<ordem.length&&I===Im){if(i>=base){await gesto;if(I!==Im||i>=ordem.length)return}const k=ordem[i++],m=new Image;m.src=url(k,l);try{await m.decode();if(I===Im){I[k]=m;pinta()}}catch{}}};for(let k=0;k<6;k++)prox();
}
function pinta(forca){let k=alvo(),m=Im[k];for(let d=1;d<N&&!m;d++)m=Im[k-d]||Im[k+d];if(!m||(m===atual&&!forca))return;atual=m;const w=tela.width,h=tela.height,e=Math.max(w/m.width,h/m.height);cx.drawImage(m,(w-m.width*e)*(emPe.matches?.5:1),(h-m.height*e)/2,m.width*e,m.height*e)}
function estado(){let a=-1;Q.forEach((q,i)=>{const on=p1>=q.de&&p1<q.ate;if(on)a=i;q.e.classList.toggle("on",on);q.e.classList.toggle("foi",p1>=q.ate)});cena.classList.toggle("longe",p1<.1||p1>.93);cena.classList.toggle("abre",p1<.12);cena.classList.toggle("fim",p1>.93);
  const s=(a,b)=>{const u=Math.min(1,Math.max(0,(p1-a)/(b-a)));return u*u*(3-2*u)};cena.style.setProperty("--sobe",(16-23*s(.04,.18)+7*s(.89,.97)).toFixed(2)+"%");G.forEach((g,i)=>{g.classList.toggle("on",a==i+1);a==i+1?g.setAttribute("aria-current","true"):g.removeAttribute("aria-current")})}
function mede(){const d=Math.min(devicePixelRatio||1,emPe.matches?2:1.5);const a=Q[0].e.querySelector("p"),b=a.offsetTop+a.offsetHeight;cena.style.setProperty("--corte",b+"px");tela.width=cena.clientWidth*d;tela.height=cena.clientHeight*d;topoP=palco.offsetTop;curso=Math.max(1,palco.offsetHeight-innerHeight);carrega();pinta(true)}
const le=()=>Math.min(1,Math.max(0,(scrollY-topoP)/curso));
function quadro(t){const dt=Math.min(64,Math.max(0,t-ult));ult=t;p=le();p1+=(p-p1)*(1-Math.exp(-dt/110));if(Math.abs(p-p1)<.0004)p1=p;pinta();estado();rod=p1!=p?requestAnimationFrame(quadro):0}
const acorda=()=>{if(!rod){ult=performance.now();rod=requestAnimationFrame(quadro)}};
function vai(y){cancelAnimationFrame(viagem);const a=scrollY,ms=Math.min(2600,700+Math.abs(y-a)/innerHeight*420),i=performance.now();const f=t=>{const u=Math.min(1,Math.max(0,(t-i)/ms)),e=u<.5?4*u**3:1-(2-2*u)**3/2;scrollTo({top:a+(y-a)*e,behavior:"instant"});if(u<1)viagem=requestAnimationFrame(f)};viagem=requestAnimationFrame(f)}
["wheel","touchstart","keydown"].forEach(e=>addEventListener(e,()=>cancelAnimationFrame(viagem),{passive:true}));
G.forEach((g,i)=>g.onclick=e=>{if(!R.classList.contains("vivo"))return;e.preventDefault();vai(topoP+curso*Q[i+1].p)});
/* celular em pé: página corrida, sem cena presa; cada frente leva a sua foto junto do texto */
const F=[24,43,63,82];
function corrida(){if(!$(".fl"))Q.slice(1).forEach((q,i)=>{const d=document.createElement("div"),m=new Image(660,1188);d.className="fl";m.alt="";m.loading="lazy";m.decoding="async";m.src=url(F[i],"m");d.append(m);q.e.prepend(d)});corta()}
function corta(){const a=Q[0].e.querySelector("p");cena.style.setProperty("--corte",a.offsetTop+a.offsetHeight+"px")}
function liga(){const l=emPe.matches&&!baixa.matches,v=!calmo.matches&&!baixa.matches&&!l;R.classList.toggle("vivo",v);R.classList.toggle("leve",l);if(l){cena.style.removeProperty("--sobe");corrida()}if(v){mede();p1=p=le();estado();pinta(true);acorda()}else{tela.width=0}fundo()}
addEventListener("scroll",()=>R.classList.contains("vivo")&&acorda(),{passive:true});
let larg=innerWidth;addEventListener("resize",()=>{if(R.classList.contains("leve"))corta();if(R.classList.contains("vivo")&&(innerWidth!=larg||innerWidth>1000)){larg=innerWidth;mede();acorda()}});
[calmo,baixa,emPe].forEach(m=>m.addEventListener("change",liga));liga();addEventListener("load",()=>R.classList.contains("leve")?corta():R.classList.contains("vivo")&&mede());
/* hora de Cuiabá nos ponteiros da borda */
const fmt=new Intl.DateTimeFormat("pt-BR",{timeZone:"America/Cuiaba",hour:"2-digit",minute:"2-digit",hour12:false}),ag=$("#agora");let gm=null,gh=null;
const bate=()=>{const s=fmt.format(new Date),[h,m]=s.split(":").map(Number);ag.textContent=s;ag.dateTime=s;let a=m*6,b=(h%12)*30+m*.5;if(gm!=null){while(a<gm)a+=360;while(b<gh-1)b+=360}gm=a;gh=b;$("#pm").style.transform=`rotate(${a}deg)`;$("#ph").style.transform=`rotate(${b}deg)`};bate();setInterval(bate,5000);
/* pedido */
const msg=$("#msg"),pre=$("#previa"),cx_=$$("#pedido input[type=checkbox]"),junta=L=>L.length<2?L.join(""):L.slice(0,-1).join(", ")+" e "+L.at(-1);
const escreve=()=>{const L=cx_.filter(c=>c.checked).map(c=>c.value);msg.value=L.length?`Olá! Preciso de ajuda para ${junta(L.map(x=>x.startsWith("um ")?"ter "+x:x))}.`:"Olá! Quero falar com a Cerrado.";pre.textContent=L.length?"“"+msg.value+"”":"Marque uma ou mais. A mensagem vai pronta."};cx_.forEach(c=>c.onchange=escreve);escreve();
$("#pedido").onsubmit=e=>{e.preventDefault();open("https://api.whatsapp.com/send?phone=5567993515206&text="+encodeURIComponent(msg.value),"_blank","noopener")};
})();
