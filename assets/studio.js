'use strict';
(()=>{
 const root=document.documentElement, media=matchMedia('(prefers-reduced-motion: reduce)'), btn=document.querySelector('#effects');
 let disabled=media.matches;try{disabled=disabled||localStorage.getItem('portfolio-fx')==='off'}catch{}
 function apply(){root.classList.toggle('fx-off',disabled||media.matches);btn.setAttribute('aria-pressed',String(disabled||media.matches));btn.textContent=(disabled||media.matches)?'FX off':'FX on';btn.dataset.en=btn.textContent;document.dispatchEvent(new Event('portfolio-fx'));}
 btn.addEventListener('click',()=>{disabled=!disabled;try{localStorage.setItem('portfolio-fx',disabled?'off':'on')}catch{}apply()});media.addEventListener('change',apply);apply();
})();