/* conversa no WhatsApp e imagens que só entram com a página pronta */
(()=>{
const f=document.querySelector(".env form");
if(f)f.onsubmit=e=>{e.preventDefault();const t=f.querySelector("textarea");open(f.action+"?phone=5567993515206&text="+encodeURIComponent((t.dataset.ini+t.value.trim()).trim()),"_blank","noopener")};
const L=()=>document.querySelectorAll("img[data-src]").forEach(i=>{i.src=i.dataset.src;i.removeAttribute("data-src")});
document.readyState=="complete"?L():addEventListener("load",L);
})();
