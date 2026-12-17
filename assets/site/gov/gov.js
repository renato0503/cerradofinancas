/* trilha: atalho para cada prédio do voo */
(()=>{
const P=document.querySelector(".palco"),T=[...document.querySelectorAll(".trilha a")];
P.addEventListener("passo",e=>{const i=Math.min(8,Math.floor(e.detail*9));T.forEach(a=>{const v=+a.dataset.i==i;a.classList.toggle("on",v);v?a.setAttribute("aria-current","step"):a.removeAttribute("aria-current")})});
T.forEach(a=>a.onclick=e=>{if(!document.documentElement.classList.contains("vivo"))return;e.preventDefault();const c=document.querySelector(".cena");scrollTo({top:P.offsetTop-parseFloat(getComputedStyle(c).top)+(P.offsetHeight-c.offsetHeight)*(+a.dataset.i+.55)/9,behavior:"smooth"})});
})();
