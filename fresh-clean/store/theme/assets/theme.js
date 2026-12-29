(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=(window.Shopify&&Shopify.routes&&Shopify.routes.root)||'/';
// Menú del móvil
const mb=$('[data-menu]'),nav=$('#menu');if(mb){const set=o=>{nav.classList.toggle('on',o);mb.setAttribute('aria-expanded',o)};mb.onclick=()=>set(!nav.classList.contains('on'));nav.addEventListener('click',e=>e.target.closest('a')&&set(false));addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('on')){set(false);mb.focus()}})}
// Carrito
const drawer=()=>$('[data-drawer]');const open=()=>{const d=drawer();if(d&&!d.open)d.showModal()};
const swap=html=>{const n=new DOMParser().parseFromString(html,'text/html').querySelector('[data-drawer]');if(!n)return;const d=drawer();d.innerHTML=n.innerHTML;const c=$('[data-count-source]',d);if(c)$$('[data-cart-count]').forEach(x=>x.textContent=c.textContent)};
const post=async(url,body)=>{const r=await fetch(root+url,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({...body,sections:'cart-drawer',sections_url:location.pathname})});const j=await r.json();if(!r.ok)throw new Error(j.description||j.message||'');return j};
const change=async(line,quantity)=>{const d=drawer();try{const j=await post('cart/change.js',{line,quantity});swap(j.sections['cart-drawer']);if($('[data-cart-page]'))location.reload()}catch(e){const x=$('[data-cart-error]',d);if(x)x.hidden=false}};
document.addEventListener('click',e=>{const t=e.target;
 if(t.closest('[data-cart-open]')&&!$('[data-cart-page]')){e.preventDefault();open()}
 if(t.closest('[data-close]')||t===drawer())drawer().close();
 const st=t.closest('[data-step]');if(st){const i=$('input',st.closest('[data-qty]'));i.value=Math.max(+i.min||0,(+i.value||0)+ +st.dataset.step);i.dispatchEvent(new Event('change',{bubbles:true}))}
 const rm=t.closest('[data-remove]');if(rm){e.preventDefault();change(+rm.closest('[data-line]').dataset.line,0)}});
document.addEventListener('change',e=>{if(e.target.matches('[data-line-input]'))change(+e.target.closest('[data-line]').dataset.line,Math.max(0,+e.target.value||0))});
// Producto
$$('[data-product]').forEach(p=>{const vs=JSON.parse($('[data-variants]',p).textContent),f=$('form[data-buy]',p)||$('form',p),btn=$('[data-add]',p),err=$('[data-error]',p),gal=$('[data-gallery]',p);if(!f)return;const add=btn.textContent;let on=true;
 const upd=()=>{const o=$$('fieldset',f).map(x=>($('input:checked',x)||{}).value);const v=vs.find(v=>v.o.every((x,i)=>x===o[i]))||(o.length?null:vs[0]);on=!!(v&&v.a);btn.disabled=!on;btn.textContent=!v?'No disponible':v.a?add:'Agotado';if(!v)return;$('[name=id]',f).value=v.id;const pr=$('[data-price]',p);$('.strong',pr).textContent=v.p;let s=$('s',pr);if(v.c){if(!s){s=document.createElement('s');$('.strong',pr).after(' ',s)}s.textContent=v.c}else if(s)s.remove();$('[data-stick-price]',p).textContent=v.p;const u=new URL(location);u.searchParams.set('variant',v.id);history.replaceState({},'',u);
  if(v.m){const m=$(`[data-media="${v.m}"]`,p);if(m){if(innerWidth>860)gal.prepend(m);gal.scrollTo({left:m.offsetLeft-gal.offsetLeft})}}};
 $$('fieldset input',f).forEach(i=>i.addEventListener('change',upd));
 f.addEventListener('submit',async e=>{e.preventDefault();if(!on)return;err.hidden=true;btn.disabled=true;btn.textContent='Añadiendo…';try{const j=await post('cart/add.js',{items:[{id:+$('[name=id]',f).value,quantity:+$('[name=quantity]',f).value||1}]});swap(j.sections['cart-drawer']);open()}catch(x){err.textContent=x.message||'No se ha podido añadir. Inténtalo otra vez.';err.hidden=false}btn.disabled=false;btn.textContent=add});
 const st=$('[data-stick]',p);$('[data-stick-add]',p).onclick=()=>f.requestSubmit(btn);const vis=()=>{st.hidden=btn.getBoundingClientRect().bottom>0};addEventListener('scroll',vis,{passive:true});vis();
 const dots=$('[data-thumbs]',p),figs=$$('figure',gal);if(figs.length>1){figs.forEach((g,i)=>{const b=document.createElement('button');b.type='button';b.setAttribute('aria-label','Ver imagen '+(i+1));b.onclick=()=>gal.scrollTo({left:gal.clientWidth*i,behavior:'smooth'});dots.append(b)});const m=()=>$$('button',dots).forEach((b,i)=>b.setAttribute('aria-current',i===Math.round(gal.scrollLeft/gal.clientWidth)));gal.addEventListener('scroll',m,{passive:true});m()}});
// Usos
$$('[data-swap]').forEach(s=>{const t=$$('[role=tab]',s),p=$$('[role=tabpanel]',s);const go=(i,f)=>{t.forEach((b,k)=>{b.setAttribute('aria-selected',k===i);b.tabIndex=k===i?0:-1;p[k].toggleAttribute('data-off',k!==i)});if(f)t[i].focus()};t.forEach((b,i)=>{b.onclick=()=>go(i);b.onkeydown=e=>{const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];if(d){e.preventDefault();go((i+d+t.length)%t.length,true)}}})});
// Pasos
$$('[data-acc]').forEach(a=>$$('button',a).forEach(b=>b.onclick=()=>$$('.acc__p',a).forEach(p=>{const on=p.contains(b);p.toggleAttribute('data-on',on);$('button',p).setAttribute('aria-expanded',on)})));
// Entradas
if('IntersectionObserver'in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');io.unobserve(e.target)}}),{rootMargin:'0px 0px -6% 0px'});$$('main .sec, main .close__in').forEach(s=>{$$('h2,.lead,.uses__tabs,.uses__stage,.acc,.cmp__c,.det__pic,.det__list>div,.prom__g>div,.faq__l details,.btn,.close img',s).forEach((e,i)=>{if(e.closest('.uses__panel,.acc__b')||e.parentElement.closest('[data-in]'))return;e.dataset.in='';e.style.setProperty('--i',i%5);io.observe(e)})})}
})();
