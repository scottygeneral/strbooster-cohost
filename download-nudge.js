/* After a skill or kit download, offer the email-only starter pack in a small
   panel at the bottom of the screen. It never blocks the download, shows at most
   once per visit, stays away for 14 days after "No thanks", and never shows
   again after a signup. The form inside is bound by signup.js (window.sbBindSignup). */
(()=>{
 const KEY_DISMISS='sb-nudge-dismissed',KEY_SIGNED='sb-signed-up',KEY_SEEN='sb-nudge-seen';
 const DAYS=14*24*60*60*1000;
 const track=(n,d={})=>window.strBoosterTrack?.(n,d);
 const get=(store,k)=>{try{return store.getItem(k);}catch{return null;}};
 const set=(store,k,v)=>{try{store.setItem(k,v);}catch{}};
 const blocked=()=>get(localStorage,KEY_SIGNED)||get(sessionStorage,KEY_SEEN)
  ||Date.now()-Number(get(localStorage,KEY_DISMISS)||0)<DAYS
  ||document.querySelector('form.sb-signup.is-done');
 const page=location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/home';
 const open=kit=>{
  if(blocked())return;
  set(sessionStorage,KEY_SEEN,'1');
  const panel=document.createElement('aside');
  panel.className='sb-nudge';panel.setAttribute('aria-labelledby','sb-nudge-title');
  panel.innerHTML=`<button type="button" class="sb-nudge-close" aria-label="Close">×</button>
<p class="sb-nudge-kicker">Your download has started</p>
<h2 id="sb-nudge-title">Want every skill in one pack?</h2>
<p class="sb-nudge-sub">All the skills in one download, plus a setup checklist so you install them in the right order. Then one email when a new skill drops.</p>
<form class="sb-signup sb-signup-compact" id="nudge-signup-form" action="/.netlify/functions/newsletter-signup" method="post" aria-labelledby="sb-nudge-title" novalidate>
<div class="sb-signup-row">
<label class="sb-field"><span>First name</span><input type="text" name="first_name" autocomplete="given-name" maxlength="80" placeholder="Jamie" required></label>
<label class="sb-field"><span>Email</span><input type="email" name="email" autocomplete="email" maxlength="254" placeholder="you@example.com" required></label>
<label class="sb-field"><span>How many homes do you manage?</span><select name="homes" required><option value="">Choose one</option><option>None yet</option><option>1</option><option>2 to 4</option><option>5 to 9</option><option>10 to 24</option><option>25 or more</option></select></label>
<button type="submit" class="bx-btn sb-signup-btn">Send Me The Pack</button>
</div>
<input type="hidden" name="page" value="${page}/after-download"><input type="hidden" name="anchor" value="nudge-signup-form">
<label class="sb-hp" aria-hidden="true">Leave this empty<input type="text" name="sb_trap" tabindex="-1" autocomplete="new-password" data-lpignore="true" data-1p-ignore></label>
<p class="sb-signup-status" role="status" aria-live="polite"></p>
<p class="pb-consent-note">Unsubscribe any time. <a href="/privacy">Privacy</a>. <button type="button" class="sb-nudge-no">No thanks</button></p>
</form>`;
  document.body.append(panel);
  window.sbBindSignup?.(panel.querySelector('form'));
  requestAnimationFrame(()=>panel.classList.add('is-open'));
  track('download_prompt_shown',{kit,page});
  const close=reason=>{
   panel.classList.remove('is-open');setTimeout(()=>panel.remove(),300);
   if(reason!=='signed_up')set(localStorage,KEY_DISMISS,String(Date.now()));
   track('download_prompt_closed',{kit,page,reason});
  };
  panel.querySelector('.sb-nudge-close').addEventListener('click',()=>close('close'));
  panel.querySelector('.sb-nudge-no').addEventListener('click',()=>close('no_thanks'));
  panel.addEventListener('keydown',e=>{if(e.key==='Escape')close('escape');});
  panel.addEventListener('sb:signed-up',()=>{panel.querySelector('.sb-nudge-no')?.remove();});
 };
 document.addEventListener('click',e=>{
  const link=e.target.closest('a[data-kit]');
  if(link)setTimeout(()=>open(link.dataset.kit),900);
 });
})();
