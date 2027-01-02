/* Newsletter form: posts to /.netlify/functions/newsletter-signup and shows the result in place.
   A successful signup unlocks the starter pack (every skill zip + START-HERE.md), which
   scripts/build-public.py builds as /skills/strbooster-starter-pack.zip. download-nudge.js
   injects a compact form after a download and binds it with window.sbBindSignup. */
(()=>{
 const PACK='/skills/strbooster-starter-pack.zip';
 const track=(n,d={})=>window.strBoosterTrack?.(n,d);
 const params=new URLSearchParams(location.search);
 const remember=()=>{try{localStorage.setItem('sb-signed-up','1');}catch{}};
 const packLink=form=>{
  if(form.querySelector('.sb-pack-link'))return;
  const a=document.createElement('a');
  a.className='bx-btn sb-pack-link';a.href=PACK;a.setAttribute('download','');
  a.innerHTML='Download the starter pack <span aria-hidden="true">↓</span>';
  a.addEventListener('click',()=>track('starter_pack_download',{page:location.pathname}));
  form.querySelector('.sb-signup-status').after(a);
 };
 const bind=form=>{
  if(form.dataset.bound)return;form.dataset.bound='1';
  // HighLevel needs a name to file the contact properly, so every starter pack form asks for one.
  form.querySelector('input[name=first_name]')?.setAttribute('required','');
  const shownAt=Date.now();
  const status=form.querySelector('.sb-signup-status');
  const button=form.querySelector('button[type=submit]');
  const show=(ok,msg)=>{status.textContent=msg;status.dataset.state=ok?'ok':'error';};
  if(params.get('signup')==='ok'&&params.get('form')!=='nudge'&&(!location.hash||location.hash==='#'+form.id)){
   form.classList.add('is-done');show(true,'You’re in. Your starter pack is ready below, and a welcome email is on its way.');packLink(form);remember();
  }
  if(params.get('signup')==='error')show(false,'Something went wrong. Please try again.');
  form.addEventListener('submit',async e=>{
   e.preventDefault();
   if(!form.reportValidity())return;
   const data=Object.fromEntries(new FormData(form));
   data.elapsed_ms=Date.now()-shownAt;
   data.attribution=window.strBoosterAttribution?.()||{};
   button.disabled=true;const label=button.textContent;button.textContent='Sending…';show(true,'');
   try{
    const r=await fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(data)});
    const j=await r.json().catch(()=>({}));
    if(r.ok&&j.ok){
     form.classList.add('is-done');show(true,'You’re in. Your starter pack is ready below, and a welcome email is on its way.');
     packLink(form);remember();
     track('newsletter_signup',{page:data.page,form_id:form.id});
     form.dispatchEvent(new CustomEvent('sb:signed-up',{bubbles:true}));
    }
    else show(false,(j.message||'Something went wrong. Please try again.')+(j.detail?' ('+j.detail+')':''));
   }catch{show(false,'Couldn’t reach the server. Check your connection and try again.');}
   button.disabled=false;button.textContent=label;
  });
 };
 window.sbBindSignup=bind;
 document.querySelectorAll('form.sb-signup').forEach(bind);
})();
