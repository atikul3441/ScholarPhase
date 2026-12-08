/* Plain JavaScript: no API key, service account, or front-end build step required. */
(() => {
  const calendar=document.getElementById('scholarshipCalendar');
  if(!calendar)return;
  let events=[];
  try {events=JSON.parse(document.getElementById('calendarEvents').textContent);}catch(e){events=[];}
  let view=new Date();view.setDate(1);
  const title=document.getElementById('calendarTitle');
  const week=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  function render(){
    const year=view.getFullYear(),month=view.getMonth();
    title.textContent=view.toLocaleString('en',{month:'long',year:'numeric'});
    calendar.replaceChildren();
    for(const day of week){const el=document.createElement('div');el.className='calendar-weekday';el.textContent=day;calendar.appendChild(el);}
    const offset=new Date(year,month,1).getDay(),days=new Date(year,month+1,0).getDate();
    const count=Math.ceil((offset+days)/7)*7;
    const today=new Date();
    for(let i=0;i<count;i++){
      const date=new Date(year,month,1-offset+i);
      const iso=`${date.getFullYear()}-${String(date.getMonth()+1).padStart(2,'0')}-${String(date.getDate()).padStart(2,'0')}`;
      const cell=document.createElement('div');cell.className='calendar-day'+(date.getMonth()!==month?' is-outside':'')+(date.toDateString()===today.toDateString()?' is-today':'');
      const number=document.createElement('span');number.className='day-number';number.textContent=date.getDate();cell.appendChild(number);
      for(const item of events.filter(e=>e.start===iso).slice(0,3)){
        const link=document.createElement('a');link.className='calendar-event';link.textContent=item.title;link.href=item.url;link.title=item.title;cell.appendChild(link);
      }
      calendar.appendChild(cell);
    }
  }
  document.getElementById('prevMonth').addEventListener('click',()=>{view.setMonth(view.getMonth()-1);render()});
  document.getElementById('nextMonth').addEventListener('click',()=>{view.setMonth(view.getMonth()+1);render()});
  document.getElementById('todayMonth').addEventListener('click',()=>{view=new Date();view.setDate(1);render()});
  render();
})();
// Initial bilingual interface labels. ScholarPhase programme data and provider descriptions
// remain in their source language; expansion requires editorial translations.
(() => {
 const selector=document.getElementById('siteLanguage');if(!selector)return;
 const bn={explore:'স্কলারশিপ খুঁজুন',countries:'দেশসমূহ',deadlines:'সময়সীমা',calendar:'ক্যালেন্ডার',compare:'তুলনা',where:'আপনার পরবর্তী অধ্যায় কোথায় শুরু হবে?',featured:'নতুন সুযোগগুলো দেখুন',smarter:'ভবিষ্যৎ পরিকল্পনার আরও ভালো উপায়।',future:'আপনার ভবিষ্যতের জন্য রয়েছে আরও অনেক পথ।',filter:'স্কলারশিপ ফিল্টার করুন'};
 const nodes=Array.from(document.querySelectorAll('[data-i18n]'));
 for(const n of nodes)n.dataset.english=n.textContent;
 function change(lang){document.documentElement.lang=lang;for(const n of nodes)n.textContent=lang==='bn'?(bn[n.dataset.i18n]||n.dataset.english):n.dataset.english;try{localStorage.setItem('scholarphase-lang',lang)}catch(e){}}
 let stored='en';try{stored=localStorage.getItem('scholarphase-lang')||'en'}catch(e){}
 selector.value=stored==='bn'?'bn':'en';change(selector.value);
 selector.addEventListener('change',()=>change(selector.value));
})();
// Minimal mobile menu if Bootstrap JS is unavailable during an offline demo.
(() => {
 const toggle=document.querySelector('.navbar-toggler'),menu=document.getElementById('navContent');
 if(!toggle||!menu)return;
 toggle.addEventListener('click',()=>{
   if(typeof window.bootstrap!=='undefined')return;
   const expanded=toggle.getAttribute('aria-expanded')==='true';
   toggle.setAttribute('aria-expanded',String(!expanded));
   menu.classList.toggle('show',!expanded);
 });
})();
