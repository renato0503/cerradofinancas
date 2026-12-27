/* menu e cena presa à rolagem, usados por Tech, Contabilidade e Crédito */
(()=>{
const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)],R=document.documentElement;R.classList.add("js");
const calmo=matchMedia("(prefers-reduced-motion:reduce)"),emPe=matchMedia("(max-aspect-ratio:1/1)"),baixa=matchMedia("(max-height:540px)");
const hb=$(".hb"),menu=$("#menu"),abre=v=>{menu.classList.toggle("on",v);hb.setAttribute("aria-expanded",v)};
hb.onclick=()=>abre(!menu.classList.contains("on"));menu.onclick=e=>e.target.closest("a")&&abre(false);addEventListener("keydown",e=>{if(e.key=="Escape"&&menu.classList.contains("on")){abre(false);hb.focus()}});
const foto=$(".foto[data-seq]");if(!foto)return;
const palco=$(".palco"),N=+foto.dataset.n,tela=$("canvas",foto),cx=tela.getContext("2d"),Q=$$(".q").map(e=>({e,de:+e.dataset.de,ate:+e.dataset.ate})),px=(foto.dataset.foco||".5 .5").split(" ").map(Number);
let Im=null,atual=null,p=0,p1=0,topoP=0,curso=1,rod=0,ult=0;
/* só o esqueleto da sequência carrega antes do primeiro gesto */
const gesto=new Promise(r=>{if(scrollY>10)r();["scroll","pointerdown","wheel","touchstart","keydown"].forEach(e=>addEventListener(e,r,{once:true,passive:true}))});
/* celular em pé, páginas com data-leve="quadro:início ...": poucas fotos paradas no lugar da sequência */
const LV=(foto.dataset.leve||"").split(" ").filter(Boolean).map(x=>x.split(":").map(Number)),leves=[$("img",foto)],eLeve=()=>R.classList.contains("leve");let vez=-1,pronto=false;
function busca(i){if(i<1||i>=LV.length||leves[i])return;const m=leves[i]=new Image;m.alt="";m.className="lv";m.decoding="async";m.onload=()=>{tela.before(m);m.offsetWidth;mostra()};m.onerror=()=>{leves[i]=null};m.src=foto.dataset.seq.replace(/\/$/,"-m/")+String(LV[i][0]).padStart(3,"0")+".webp"}
function mostra(){let i=vez;while(i>0&&!leves[i]?.isConnected)i--;leves.forEach((m,k)=>k&&m?.classList.toggle("on",k==i))}
function leve(){const i=Math.max(0,LV.filter(x=>p1>=x[1]).length-1);if(i!=vez){vez=i;busca(i);mostra()}if(pronto)busca(i+1)}
gesto.then(()=>{pronto=true;eLeve()&&leve()});
function carrega(){if(Im)return;Im=[];const poupa=navigator.connection?.saveData,passos=poupa?[12,4]:[12,6,3,1],base=Math.ceil(N/12),ordem=passos.flatMap(s=>Array.from({length:Math.ceil(N/s)},(_,k)=>k*s)).filter((k,i,v)=>v.indexOf(k)==i);let i=0;
  const prox=async()=>{while(i<ordem.length){if(i>=base){await gesto;if(i>=ordem.length)return}const k=ordem[i++],m=new Image;m.src=foto.dataset.seq+String(k).padStart(3,"0")+".webp";try{await m.decode();Im[k]=m;pinta()}catch{}}};for(let k=0;k<6;k++)prox()}
function pinta(forca){if(!Im||!tela.width)return;const k=Math.round(p1*(N-1));let m=Im[k];for(let d=1;d<N&&!m;d++)m=Im[k-d]||Im[k+d];if(!m||(m===atual&&!forca))return;atual=m;const w=tela.width,h=tela.height,e=Math.max(w/m.width,h/m.height);cx.drawImage(m,(w-m.width*e)*px[0],(h-m.height*e)*px[1],m.width*e,m.height*e)}
function estado(){Q.forEach(q=>{q.e.classList.toggle("on",p1>=q.de&&p1<q.ate);q.e.classList.toggle("foi",p1>=q.ate)});palco.dispatchEvent(new CustomEvent("passo",{detail:p1}))}
function mede(){if(eLeve()){tela.width=0;alto();return}const d=Math.min(devicePixelRatio||1,emPe.matches?2:1.5);tela.width=foto.clientWidth*d;tela.height=foto.clientHeight*d;alto();carrega();pinta(true)}
function alto(){topoP=palco.offsetTop-parseFloat(getComputedStyle($(".cena")).top||0);curso=Math.max(1,palco.offsetHeight-$(".cena").offsetHeight)}
const le=()=>Math.min(1,Math.max(0,(scrollY-topoP)/curso));
function quadro(t){if(eLeve()){rod=0;p1=p=le();leve();estado();return}const dt=Math.min(64,Math.max(0,t-ult));ult=t;p=le();p1+=(p-p1)*(1-Math.exp(-dt/110));if(Math.abs(p-p1)<.0004)p1=p;pinta();estado();rod=p1!=p?requestAnimationFrame(quadro):0}
const acorda=()=>{if(!rod&&R.classList.contains("vivo")){ult=performance.now();rod=requestAnimationFrame(quadro)}};
function liga(){const v=!calmo.matches&&!baixa.matches;R.classList.toggle("vivo",v);R.classList.toggle("leve",v&&emPe.matches&&LV.length>0);if(v){mede();p1=p=le();estado();pinta(true);acorda()}else tela.width=0}
addEventListener("scroll",acorda,{passive:true});let larg=innerWidth;addEventListener("resize",()=>{if(R.classList.contains("vivo")&&(innerWidth!=larg||innerWidth>1000)){larg=innerWidth;mede();acorda()}});
[calmo,baixa,...(LV.length?[emPe]:[])].forEach(m=>m.addEventListener("change",liga));liga();addEventListener("load",()=>R.classList.contains("vivo")&&mede());
})();
