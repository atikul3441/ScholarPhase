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
// Translation is handled exclusively by scholarphase-languages.js.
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
