/* ScholarPhase additional language selector — safe interface-language preview.
   Does not claim to translate scholarship descriptions or replace Django gettext. */
(() => {
 'use strict';
 const LANGS = [
  ['en','English'],['bn','বাংলা'],['ar','العربية'],['fr','Français'],['de','Deutsch'],
  ['es','Español'],['it','Italiano'],['pt','Português'],['nl','Nederlands'],['tr','Türkçe'],
  ['ru','Русский'],['zh-hans','简体中文'],['ja','日本語'],['ko','한국어'],['hi','हिन्दी'],
  ['ur','اردو'],['th','ไทย'],['vi','Tiếng Việt'],['id','Bahasa Indonesia'],['ms','Bahasa Melayu'],
  ['sv','Svenska'],['da','Dansk'],['no','Norsk'],['fi','Suomi'],['pl','Polski'],
  ['hu','Magyar'],['cs','Čeština'],['el','Ελληνικά'],['ro','Română'],['uk','Українська'],
  ['he','עברית'],['fa','فارسی'],['sk','Slovenčina'],['sw','Kiswahili'],['et','Eesti']
 ];
 /* Globe/header microcopy translations. Data records are never machine-translated. */
 const TXT = {
  en:['A world of possibilities','Drag the globe to explore destinations.','Find the opportunity. Build your next chapter.','Pause','Resume','Reset','Axis tilt','Mouse / touch drag to rotate · Scroll or +/- to zoom · Arrow keys to turn'],
  bn:['সম্ভাবনার এক নতুন বিশ্ব','দেশগুলো ঘুরে দেখতে গ্লোবটি টেনে ঘোরাও।','সুযোগ খুঁজে নাও। গড়ে তোলো তোমার নতুন অধ্যায়।','থামাও','চালাও','রিসেট','অক্ষের হেলন','মাউস বা স্পর্শে ঘোরাও · স্ক্রলে জুম করো · কিবোর্ডে দিক পাল্টাও'],
  ar:['عالم من الفرص','اسحب الكرة الأرضية لاستكشاف الوجهات.','اكتشف الفرصة. وابدأ فصلك القادم.','إيقاف','متابعة','إعادة ضبط','ميل المحور'],
  fr:['Un monde de possibilités','Faites tourner le globe pour explorer les destinations.','Trouvez votre opportunité. Écrivez votre prochain chapitre.','Pause','Reprendre','Réinitialiser','Inclinaison'],
  de:['Eine Welt voller Möglichkeiten','Drehe den Globus, um Reiseziele zu entdecken.','Finde deine Chance. Gestalte dein nächstes Kapitel.','Pause','Fortsetzen','Zurücksetzen','Achsenneigung'],
  es:['Un mundo de posibilidades','Gira el globo para explorar destinos.','Encuentra la oportunidad. Construye tu próximo capítulo.','Pausar','Reanudar','Restablecer','Inclinación'],
  it:['Un mondo di possibilità','Ruota il globo per esplorare le destinazioni.','Trova la tua opportunità. Costruisci il prossimo capitolo.','Pausa','Riprendi','Ripristina','Inclinazione'],
  pt:['Um mundo de possibilidades','Gire o globo para explorar destinos.','Encontre a oportunidade. Construa o seu próximo capítulo.','Pausar','Retomar','Repor','Inclinação'],
  nl:['Een wereld vol mogelijkheden','Draai de wereldbol om bestemmingen te ontdekken.','Vind je kans. Bouw aan je volgende hoofdstuk.','Pauze','Hervatten','Herstellen','Ashelling'],
  tr:['Fırsatlarla dolu bir dünya','Ülkeleri keşfetmek için küreyi döndürün.','Fırsatı keşfet. Yeni bölümünü oluştur.','Duraklat','Devam et','Sıfırla','Eksen eğimi'],
  ru:['Мир возможностей','Поворачивайте глобус, чтобы исследовать страны.','Найдите возможность. Начните новую главу.','Пауза','Продолжить','Сбросить','Наклон оси'],
  'zh-hans':['充满机遇的世界','拖动地球探索各个国家。','发现机遇，开启人生新篇章。','暂停','继续','重置','地轴倾角'],
  ja:['可能性に満ちた世界','地球儀をドラッグして国々を探そう。','チャンスを見つけて、次の章を始めよう。','一時停止','再開','リセット','地軸の傾き'],
  ko:['가능성의 세계','지구본을 드래그하여 국가를 탐색하세요.','기회를 찾고 새로운 장을 시작하세요.','일시정지','재개','초기화','축 기울기'],
  hi:['संभावनाओं की दुनिया','देश देखने के लिए ग्लोब घुमाएँ।','अवसर खोजें। अपना अगला अध्याय बनाएँ।','रोकें','चलाएँ','रीसेट','अक्ष झुकाव'],
  ur:['امکانات کی دنیا','ممالک دیکھنے کے لیے گلوب گھمائیں۔','موقع تلاش کریں۔ اپنا اگلا باب شروع کریں۔','روکیں','چلائیں','ری سیٹ','محور کا جھکاؤ'],
  th:['โลกแห่งโอกาส','ลากลูกโลกเพื่อสำรวจประเทศต่าง ๆ','ค้นหาโอกาส เริ่มบทใหม่ของคุณ','หยุด','เล่นต่อ','รีเซ็ต','มุมเอียงแกน'],
  vi:['Thế giới của những cơ hội','Kéo quả địa cầu để khám phá các quốc gia.','Tìm kiếm cơ hội. Viết tiếp chương mới của bạn.','Tạm dừng','Tiếp tục','Đặt lại','Độ nghiêng trục'],
  id:['Dunia penuh peluang','Putar globe untuk menjelajahi berbagai negara.','Temukan peluang. Bangun babak berikutnya.','Jeda','Lanjut','Atur ulang','Kemiringan sumbu'],
  ms:['Dunia penuh peluang','Putar glob untuk meneroka negara.','Cari peluang. Bina bab seterusnya.','Jeda','Sambung','Tetap semula','Kecondongan paksi'],
  sv:['En värld av möjligheter','Vrid jordgloben för att utforska länder.','Hitta din möjlighet. Skapa ditt nästa kapitel.','Pausa','Fortsätt','Återställ','Axellutning'],
  da:['En verden af muligheder','Drej globussen for at udforske lande.','Find din mulighed. Skab dit næste kapitel.','Pause','Fortsæt','Nulstil','Aksehældning'],
  no:['En verden av muligheter','Drei globusen for å utforske land.','Finn muligheten. Bygg ditt neste kapittel.','Pause','Fortsett','Tilbakestill','Aksehelning'],
  fi:['Mahdollisuuksien maailma','Pyöritä maapalloa tutkiaksesi maita.','Löydä mahdollisuutesi. Aloita uusi luku.','Tauko','Jatka','Palauta','Akselin kallistus'],
  pl:['Świat możliwości','Obróć globus, aby odkrywać kraje.','Znajdź swoją szansę. Rozpocznij nowy rozdział.','Pauza','Wznów','Resetuj','Nachylenie osi'],
  hu:['A lehetőségek világa','Forgasd el a földgömböt az országok felfedezéséhez.','Találd meg a lehetőséget. Kezdj új fejezetet.','Szünet','Folytatás','Visszaállítás','Tengelydőlés'],
  cs:['Svět možností','Otáčejte glóbusem a objevujte země.','Najděte příležitost. Začněte novou kapitolu.','Pauza','Pokračovat','Obnovit','Sklon osy'],
  el:['Ένας κόσμος δυνατοτήτων','Περιστρέψτε την υδρόγειο για να εξερευνήσετε χώρες.','Βρείτε την ευκαιρία. Γράψτε το επόμενο κεφάλαιό σας.','Παύση','Συνέχεια','Επαναφορά','Κλίση άξονα'],
  ro:['O lume de posibilități','Rotește globul pentru a explora țări.','Găsește oportunitatea. Începe următorul capitol.','Pauză','Continuă','Resetează','Înclinarea axei'],
  uk:['Світ можливостей','Обертайте глобус, щоб досліджувати країни.','Знайдіть можливість. Почніть новий розділ.','Пауза','Продовжити','Скинути','Нахил осі'],
  he:['עולם של אפשרויות','סובבו את הגלובוס כדי לגלות יעדים.','מצאו הזדמנות. התחילו פרק חדש.','השהה','המשך','איפוס','נטיית הציר'],
  fa:['دنیایی از فرصت‌ها','برای کاوش کشورها کره زمین را بچرخانید.','فرصت را پیدا کنید. فصل بعدی را بسازید.','توقف','ادامه','بازنشانی','شیب محور'],
  sk:['Svet možností','Otáčajte glóbusom a objavujte krajiny.','Nájdite príležitosť. Začnite novú kapitolu.','Pozastaviť','Pokračovať','Resetovať','Sklon osi'],
  sw:['Ulimwengu wa fursa','Zungusha dunia ili kugundua nchi mbalimbali.','Pata fursa. Anza sura yako inayofuata.','Sitisha','Endelea','Weka upya','Mwinamo wa mhimili'],
  et:['Võimaluste maailm','Pööra maakera, et avastada riike.','Leia oma võimalus. Alusta järgmist peatükki.','Paus','Jätka','Lähtesta','Telje kalle']
 };
 const KEYS=['title','hint','hero','pause','play','reset','tilt','tip'];
 const dict=Object.fromEntries(Object.entries(TXT).map(([k,v])=>[k,Object.fromEntries(KEYS.map((key,i)=>[key,v[i]||TXT.en[i]]))]));
 window.ScholarPhaseGlobeTranslations=dict;
 function stored(){try{return localStorage.getItem('scholarphase_ui_language')||'en'}catch{return'en'}}
 function store(code){try{localStorage.setItem('scholarphase_ui_language',code)}catch{}}
 function switchLanguage(code){
  if(!dict[code])return;
  window.ScholarPhaseUIlang=code;store(code);
  document.querySelectorAll('[data-sp-trans]').forEach(el=>{
   const key=el.dataset.spTrans;if(key==='pause'&&el.id==='sp-globe-play'&&el.getAttribute('aria-pressed')==='false')el.textContent=dict[code].play;
   else el.textContent=dict[code][key]||dict.en[key]||'';
  });
  const hero=document.querySelector('.sp-hero-copy');
  if(hero){
   const heading=hero.querySelector('[data-sp-original-hero-html]')||Array.from(hero.querySelectorAll('h1,h2,h3')).find(h=>/find\s+(the\s+)?opportunit/i.test(h.textContent));
   if(heading){if(!heading.dataset.spOriginalHeroHtml)heading.dataset.spOriginalHeroHtml=heading.innerHTML;
    if(code==='en')heading.innerHTML=heading.dataset.spOriginalHeroHtml;
    else heading.textContent=dict[code].hero;
   }
  }
  document.querySelectorAll('.sp-language-extra').forEach(b=>b.setAttribute('aria-current',String(b.dataset.code===code)));
  document.querySelectorAll('.sp-language-addon select').forEach(s=>{s.value=code;});
  window.dispatchEvent(new CustomEvent('sp:language-changed',{detail:{code}}));
 }
 function attachLangMenu(){
  const menus=Array.from(document.querySelectorAll('header .dropdown-menu, nav .dropdown-menu, .navbar .dropdown-menu, header [role="menu"]'));
  const dropdown=menus.find(menu=>{
    const text=(menu.textContent||'').toLowerCase();
    const parent=menu.parentElement;
    const trigger=parent?.querySelector('button, a.dropdown-toggle');
    return (/english/.test(text)&&/বাংলা|bangla|bengali/.test(text)) || /language|ভাষা|lang\b/i.test(trigger?.textContent||'');
  });
  if(dropdown){
    dropdown.classList.add('sp-language-extended');
    // Keep the original English/Bangla links and their Django behavior intact.
    dropdown.querySelectorAll('a,button').forEach(link=>{
      const t=(link.textContent||'').trim().toLowerCase();
      if(t==='english'||t==='en')link.addEventListener('click',()=>switchLanguage('en'));
      else if(t==='বাংলা'||t==='bangla'||t==='bengali'||t==='bn')link.addEventListener('click',()=>switchLanguage('bn'));
    });
    const title=document.createElement('li');title.className='sp-language-note';
    title.textContent='Additional languages · UI preview (scholarship descriptions remain in their source language)';
    dropdown.appendChild(title);
    LANGS.filter(([code])=>code!=='en'&&code!=='bn').forEach(([code,name])=>{
      const li=document.createElement('li');const btn=document.createElement('button');btn.type='button';btn.className='dropdown-item sp-language-extra';btn.dataset.code=code;btn.textContent=name;btn.setAttribute('aria-current','false');
      btn.addEventListener('click',()=>switchLanguage(code));li.appendChild(btn);dropdown.appendChild(li);
    });
    return true;
  }
  // Fallback: add an accessible selector without altering existing language controls.
  const host=document.querySelector('header nav .navbar-nav, nav .navbar-nav, header nav, .navbar, header');
  if(!host)return false;
  const holder=document.createElement('div');holder.className='sp-language-addon';
  const label=document.createElement('label');label.htmlFor='sp-ui-locale';label.textContent='Languages';
  const select=document.createElement('select');select.id='sp-ui-locale';select.title='Homepage interface language preview';
  LANGS.forEach(([code,name])=>{const option=document.createElement('option');option.value=code;option.textContent=name;select.appendChild(option)});
  select.addEventListener('change',()=>switchLanguage(select.value));holder.append(label,select);host.appendChild(holder);return true;
 }
 function init(){attachLangMenu();switchLanguage(stored());}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
