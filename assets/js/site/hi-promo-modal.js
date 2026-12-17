(function(){'use strict';var modal=document.getElementById('hiBookingModal');if(!modal||!modal.hasAttribute('data-hi-promo-title')||!window.HIBooking){return}
var title=modal.querySelector('.modal__title');var scroll=modal.querySelector('[data-booking-body]');var original={title:title?title.innerHTML:'',intro:null,};var introEl=modal.querySelector('.modal__intro');function setMode(mode){var promo='promo'===mode;if(promo){modal.setAttribute('data-hi-mode','promo')}else{modal.removeAttribute('data-hi-mode')}
if(title){if(promo){title.textContent=modal.getAttribute('data-hi-promo-title')}else{title.innerHTML=original.title}}
var intro=modal.getAttribute('data-hi-promo-intro');if(promo&&intro){if(!introEl){introEl=document.createElement('p');introEl.className='modal__intro';if(scroll){scroll.insertBefore(introEl,scroll.firstChild)}}
if(null===original.intro){original.intro=introEl.innerHTML}
introEl.innerHTML=intro}else if(introEl&&null!==original.intro){introEl.innerHTML=original.intro}}
var OPENER='[data-open-promo],#off20Btn,a[href="#promo"]';document.addEventListener('click',function(e){var t=e.target&&e.target.closest?e.target:null;if(!t){return}
var promo=t.closest(OPENER);if(promo){e.preventDefault();setMode('promo');window.HIBooking.open();return}
if(t.closest('[data-open-booking]')){setMode('booking')}},!0)}())
;