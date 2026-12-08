/* ScholarPhase — progressively enhanced, offline-capable interactive Earth.
   The original Django homepage is preserved; this script only touches the hero on /.
   Map data: Natural Earth public-domain low resolution land boundaries. */
(() => {
  'use strict';
  if (document.documentElement.dataset.spGlobeLoaded === '1') return;
  document.documentElement.dataset.spGlobeLoaded = '1';

  const LANDMARKS = [
    ['England','London · Big Ben',51.5,-0.13,'clock'],
    ['France','Paris · Eiffel Tower',48.86,2.29,'eiffel'],
    ['UAE','Dubai · Burj Khalifa',25.20,55.27,'skyscraper'],
    ['USA','New York · Liberty',40.69,-74.05,'statue'],
    ['Canada','Toronto · CN Tower',43.64,-79.39,'tower'],
    ['Australia','Sydney · Opera House',-33.86,151.21,'opera'],
    ['Japan','Tokyo · Tokyo Tower',35.66,139.75,'tower'],
    ['China','Beijing · Temple of Heaven',39.88,116.41,'pagoda'],
    ['South Korea','Seoul · N Seoul Tower',37.55,126.99,'tower'],
    ['Singapore','Marina Bay Sands',1.28,103.86,'skyscraper'],
    ['Malaysia','Kuala Lumpur · Petronas',3.16,101.71,'skyscraper'],
    ['Thailand','Bangkok · Grand Palace',13.75,100.49,'pagoda'],
    ['Turkey','Istanbul · Hagia Sophia',41.01,28.98,'dome'],
    ['Saudi Arabia','Makkah · Abraj Al Bait',21.42,39.82,'clock'],
    ['Qatar','Doha · Aspire Tower',25.26,51.45,'tower'],
    ['Germany','Berlin · Brandenburg Gate',52.52,13.38,'gate'],
    ['Italy','Rome · Colosseum',41.89,12.49,'colosseum'],
    ['Spain','Barcelona · Sagrada Família',41.40,2.17,'cathedral'],
    ['Netherlands','Kinderdijk · Windmills',51.88,4.64,'windmill'],
    ['Switzerland','Matterhorn · Alps',45.98,7.66,'mountain'],
    ['Sweden','Stockholm · City Hall',59.33,18.06,'tower'],
    ['Denmark','Copenhagen · Little Mermaid',55.69,12.60,'statue'],
    ['Finland','Helsinki · Cathedral',60.17,24.95,'dome'],
    ['Norway','Oslo · Opera House',59.91,10.75,'opera'],
    ['Ireland','Dublin · Spire',53.35,-6.26,'tower'],
    ['Austria','Vienna · Schönbrunn',48.18,16.31,'gate'],
    ['Belgium','Brussels · Atomium',50.89,4.34,'atom'],
    ['India','Agra · Taj Mahal',27.18,78.04,'dome'],
    ['New Zealand','Auckland · Sky Tower',-36.85,174.76,'tower'],
    ['Bangladesh','Savar · National Memorial',23.91,90.26,'spire'],
    ['Poland','Warsaw · Royal Castle',52.25,21.01,'gate'],
    ['Portugal','Lisbon · Belém Tower',38.69,-9.22,'tower'],
    ['Hungary','Budapest · Parliament',47.51,19.05,'cathedral'],
  ];
  // Unicode country flags follow the scholarship destination labels. England uses the UK flag.
  const FLAGS = {
    "England":"🇬🇧",
    "France":"🇫🇷",
    "UAE":"🇦🇪",
    "USA":"🇺🇸",
    "Canada":"🇨🇦",
    "Australia":"🇦🇺",
    "Japan":"🇯🇵",
    "China":"🇨🇳",
    "South Korea":"🇰🇷",
    "Singapore":"🇸🇬",
    "Malaysia":"🇲🇾",
    "Thailand":"🇹🇭",
    "Turkey":"🇹🇷",
    "Saudi Arabia":"🇸🇦",
    "Qatar":"🇶🇦",
    "Germany":"🇩🇪",
    "Italy":"🇮🇹",
    "Spain":"🇪🇸",
    "Netherlands":"🇳🇱",
    "Switzerland":"🇨🇭",
    "Sweden":"🇸🇪",
    "Denmark":"🇩🇰",
    "Finland":"🇫🇮",
    "Norway":"🇳🇴",
    "Ireland":"🇮🇪",
    "Austria":"🇦🇹",
    "Belgium":"🇧🇪",
    "India":"🇮🇳",
    "New Zealand":"🇳🇿",
    "Bangladesh":"🇧🇩",
    "Poland":"🇵🇱",
    "Portugal":"🇵🇹",
    "Hungary":"🇭🇺",
  };
  const ICONS = {
    eiffel:'<path d="M12 2 5 22M12 2l7 20M7 15h10M5 20h14M9 8h6M7 19l-3 3m13-3 3 3"/>',
    skyscraper:'<path d="M11 2v20M8 7h7v15H6v-6h2M10 2h3v5M6 20H3v2h18v-2h-6M15 10h4v10"/>',
    clock:'<path d="M8 22V6h8v16M7 6h10l-2-3H9L7 6ZM9 10h6v6H9zM12 11v3l2 1M5 22h14"/>',
    tower:'<path d="M11 2v20M7 22h10M8 8h8M6 12h12M8 12l-2 10M16 12l2 10M9 8l2-6h2l2 6"/>',
    statue:'<path d="M8 22h9l-1-3H9l-1 3ZM12 8v11M12 7l2-3M14 4l2-2m-4 6-3 4 2 2m3-6 3 5-2 2M11 4l-2-2M15 4l2-2"/>',
    opera:'<path d="M2 20h20M3 18c2-4 2-8 7-13 1 6 0 8-1 13M10 18c3-6 5-8 9-10-1 5-1 7 0 10M3 18h17v3H3z"/>',
    pagoda:'<path d="M12 2v3M5 8h14l-3-4H8L5 8ZM4 15h16l-4-4H8l-4 4ZM7 15v6m10-6v6M5 21h14M9 8v3m6-3v3"/>',
    dome:'<path d="M3 21h18M6 21v-7h12v7M8 14c0-7 8-7 8 0M12 6V3M4 13v-5m16 5V8M10 17h4v4"/>',
    gate:'<path d="M2 21h20M4 10h16l-2-4H6l-2 4ZM6 10v11m4-11v11m4-11v11m4-11v11M3 5h18"/>',
    colosseum:'<path d="M3 20V8c3-4 15-4 18 0v12H3ZM3 12h18M7 12v-4m5 4V7m5 5V8M6 20v-4h3v4m3 0v-4h3v4m2 0v-4h3v4"/>',
    cathedral:'<path d="M4 22V11l4-3 4 3 4-3 4 3v11M8 8V3m8 5V3M7 22v-6h3v6m4 0v-6h3v6M3 22h18"/>',
    windmill:'<path d="M9 22h6l-1-10h-4L9 22ZM12 12V3m0 9 7-7m-7 7 8 6m-8-6-7 7m7-7-8-6M12 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4"/>',
    mountain:'<path d="M2 21 9 8l4 7 3-5 6 11H2ZM7 12l2 2 2-2m3 2 2 2 1-2"/>',
    atom:'<circle cx="12" cy="12" r="2"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
    spire:'<path d="M11 22 12 2l1 20M5 22h14M9 17h6M10 12h4"/>'
  };
  const svgIcon = (kind) => `<svg aria-hidden="true" viewBox="0 0 24 24">${ICONS[kind] || ICONS.tower}</svg>`;

  function findHero() {
    const headings = Array.from(document.querySelectorAll('h1,h2,h3,h4'));
    const heading = headings.find(h => /find\s+(the\s+)?opportunit/i.test(h.textContent.replace(/\s+/g,' ')));
    if (!heading) return null;
    let parent = heading.parentElement, pair = null;
    for (let depth=0; parent && depth<8 && parent.tagName!=='BODY'; depth++,parent=parent.parentElement) {
      const children = Array.from(parent.children);
      const me = children.find(c => c.contains(heading));
      const others = children.filter(c=>c!==me && c.tagName!=='SCRIPT' && !c.hasAttribute('hidden'));
      const colLike = children.some(c=>/\bcol-(lg|md|xl|xxl)-|\bhero-|\bhero_/.test(c.className||''));
      if(me && others.length && (parent.classList.contains('row') || colLike || /hero|grid/i.test(parent.className||''))){pair={row:parent,left:me,right:others[0]};break;}
    }
    if(!pair){
      const section=heading.closest('section')||heading.parentElement.parentElement;
      if(!section)return null;
      const container=section.querySelector(':scope > .container, :scope > .container-fluid')||section;
      const content=Array.from(container.children).find(c=>c.contains(heading))||container;
      pair={row:container,left:content,right:null};
    }
    return {heading,...pair};
  }
  function deleteHeroBrand(left,heading){
    // This includes *image* wordmarks: the old cleaner only checked text.
    // Never touch the navbar, headline, form, or the globe's landmark labels.
    const before = el => Boolean(el.compareDocumentPosition(heading) & Node.DOCUMENT_POSITION_FOLLOWING);
    const brandPattern = /scholar[\s_-]*phase|hero[-_ ]?(?:logo|brand|lockup|wordmark)|scholarphase-logo/i;
    const candidateImages = Array.from(left.querySelectorAll('img,picture'));
    for(const image of candidateImages){
      if(!before(image) || image.contains(heading) || image.closest('header,nav'))continue;
      const attrs = [image.getAttribute('src'),image.getAttribute('alt'), image.getAttribute('class'),image.getAttribute('title'),image.parentElement?.className].join(' ');
      if(!brandPattern.test(attrs))continue;
      let toRemove = image;
      for(let parent=image.parentElement; parent && parent!==left && !parent.contains(heading);parent=parent.parentElement){
        if(parent.querySelector('h1,h2,h3,h4,form,input,button,a[href]'))break;
        const otherText=(parent.textContent||'').replace(/\s+/g,' ').trim();
        const structural=/hero[-_ ]?(?:logo|brand|lockup|wordmark)|big[-_]brand|brand[-_]lockup|wordmark/i.test(parent.className||'');
        if(structural || otherText.length<75){toRemove=parent;}
        // Do not climb beyond the dedicated brand wrapper into the copy column.
        if(structural)break;
      }
      toRemove.remove();
    }
    const all = Array.from(left.querySelectorAll('h1,h2,h3,h4,p,div,span,small,figure'));
    for(const el of all){
      if(el===heading || el.contains(heading) || !before(el))continue;
      if(el.closest('header,nav'))continue;
      const normalized = (el.textContent||'').replace(/\s+/g,' ').trim().toLowerCase();
      const branded = /^(scholar\s*phase|scholarphase|your next chapter[, ]+global[.!]?|scholarphase\s*[·-]?\s*your next chapter[, ]+global[.!]?)$/.test(normalized);
      const named = /hero[-_]brand|hero[-_]tagline|hero[-_]eyebrow|big[-_]brand/i.test(el.className||'');
      if(branded || (named && normalized.length < 100)){
        const wrapper=el.parentElement;
        if(wrapper && wrapper!==left && wrapper.children.length===1 && !wrapper.contains(heading))wrapper.remove();
        else el.remove();
      }
    }
  }

  function createGlobe(){
    const card=document.createElement('section');
    card.className='sp-world-card';
    card.setAttribute('aria-label','Interactive globe showing scholarship destinations');
    card.innerHTML=`
      <div class="sp-world-heading"><div>
        <h2 class="sp-world-title" data-sp-trans="title">A world of possibilities</h2>
        <p class="sp-world-lede" data-sp-trans="hint">Drag the globe to turn it. Explore places where your next chapter can begin.</p>
      </div><span class="sp-orbit-tag">23.5° axial tilt</span></div>
      <div class="sp-globe-viewport" id="sp-globe-stage">
        <canvas class="sp-globe-canvas" id="sp-globe-canvas" tabindex="0" role="img" aria-label="Interactive Earth: drag to rotate, arrow keys to move, plus and minus to zoom"></canvas>
        <div class="sp-landmark-layer" id="sp-landmark-layer"></div>
      </div>
      <div class="sp-world-footer">
        <div class="sp-world-control-group">
          <button type="button" class="sp-world-control" id="sp-globe-play" aria-pressed="true" data-sp-trans="pause">Pause</button>
          <button type="button" class="sp-world-control" id="sp-globe-reset" data-sp-trans="reset">Reset</button>
          <button type="button" class="sp-world-control" id="sp-globe-zoom-in" aria-label="Zoom in">+</button>
          <button type="button" class="sp-world-control" id="sp-globe-zoom-out" aria-label="Zoom out">−</button>
        </div>
        <label class="sp-world-slider"><span data-sp-trans="tilt">Axis tilt</span> <input type="range" id="sp-globe-tilt" min="-65" max="65" step="0.5" value="23.5" aria-label="Set axis tilt in degrees"> <output id="sp-globe-tilt-value">23.5°</output></label>
      </div><p class="sp-world-instructions" data-sp-trans="tip">Mouse / touch drag to rotate · Scroll or +/- to zoom · Arrow keys to turn</p>`;
    return card;
  }
  const DEG=Math.PI/180;
  function startGlobe(card){
    const viewport=card.querySelector('#sp-globe-stage');
    const canvas=card.querySelector('canvas');
    const ctx=canvas.getContext('2d',{alpha:true});
    const markers=card.querySelector('#sp-landmark-layer');
    const tiltInput=card.querySelector('#sp-globe-tilt');
    const tiltValue=card.querySelector('#sp-globe-tilt-value');
    const pauseBtn=card.querySelector('#sp-globe-play');
    const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches||false;
    let lon=-30*DEG,tilt=23.5*DEG,zoom=1,auto=!reduced,drag=false,lastX=0,lastY=0,world=[],width=0,height=0,dpr=1,centerX=0,centerY=0,radius=0,frame=0,lastTime=0,visible=true;
    const markerEls=LANDMARKS.map(([country,site,lat,lng,icon])=>{
      const a=document.createElement('a');a.className='sp-landmark';a.href='/scholarships/?q='+encodeURIComponent(country);
      a.setAttribute('aria-label',country+', '+site+' — search scholarships');a.title='Find scholarships: '+country;
      const text=document.createElement('span');text.className='sp-landmark-text';
      const top=document.createTextNode(country);const small=document.createElement('small');small.textContent=site;
      text.append(top,small);
      a.innerHTML=svgIcon(icon);
      const flag=document.createElement('span');
      flag.className='sp-landmark-flag';
      flag.textContent=FLAGS[country]||'🌐';
      flag.setAttribute('aria-hidden','true');
      a.append(flag,text);
      a.style.display='none';markers.appendChild(a);
      return {lat:lat*DEG,lng:lng*DEG,node:a,country};
    });
    function measure(){
      width=Math.max(viewport.clientWidth,200);height=Math.max(viewport.clientHeight,200);dpr=Math.min(window.devicePixelRatio||1,2);
      canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
      centerX=width/2;centerY=height*.51;radius=Math.min(width*.335,height*.37,185)*zoom;
      draw();
    }
    function coords(lat,lng){
      const a=lng-lon,cl=Math.cos(lat),s=Math.sin(tilt),c=Math.cos(tilt);
      const x=cl*Math.sin(a),y=Math.sin(lat),z=cl*Math.cos(a);
      return {x:x,y:y*c-z*s,z:y*s+z*c};
    }
    function projection(lat,lng){const q=coords(lat,lng);return {x:centerX+radius*q.x,y:centerY-radius*q.y,z:q.z};}
    function drawCurve(arr, close=false, fill=false){
      let started=false,visibleCount=0;
      ctx.beginPath();
      for(let i=0;i<arr.length-(close?0:1);i++){
        const a=arr[i],b=arr[(i+1)%arr.length],pa=coords(a[1]*DEG,a[0]*DEG),pb=coords(b[1]*DEG,b[0]*DEG);
        const frontA=pa.z>=0,frontB=pb.z>=0;
        const point=p=>[centerX+radius*p.x,centerY-radius*p.y];
        if(frontA&&!started){const [x,y]=point(pa);ctx.moveTo(x,y);started=true;visibleCount++;}
        if(frontA&&frontB){const [x,y]=point(pb);ctx.lineTo(x,y);visibleCount++;}
        else if(frontA!==frontB){
          const frac=pa.z/(pa.z-pb.z),mix={x:pa.x+(pb.x-pa.x)*frac,y:pa.y+(pb.y-pa.y)*frac,z:0};
          const norm=Math.hypot(mix.x,mix.y)||1;mix.x/=norm;mix.y/=norm;
          const [x,y]=point(mix);ctx.lineTo(x,y);visibleCount++;
          if(!frontB)started=false;
          if(frontB){const [xx,yy]=point(pb);ctx.moveTo(x,y);ctx.lineTo(xx,yy);started=true;visibleCount++;}
        }
      }
      if(fill&&visibleCount>=3){ctx.closePath();ctx.fill();}
      if(visibleCount>1)ctx.stroke();
    }
    function drawOrbit(){
      ctx.save();ctx.translate(centerX,centerY);ctx.rotate(-tilt*.67);ctx.strokeStyle='rgba(0,161,164,.28)';ctx.lineWidth=1.4;
      ctx.beginPath();ctx.ellipse(0,0,radius*1.28,radius*.37,0,0,Math.PI*2);ctx.stroke();
      ctx.strokeStyle='rgba(8,56,104,.17)';ctx.setLineDash([4,6]);ctx.beginPath();ctx.moveTo(0,-radius*1.22);ctx.lineTo(0,radius*1.22);ctx.stroke();ctx.restore();
    }
    function drawGlobe(){
      ctx.clearRect(0,0,width,height);
      drawOrbit();
      ctx.save();ctx.shadowColor='rgba(7,39,76,.22)';ctx.shadowBlur=27;ctx.shadowOffsetY=17;
      const water=ctx.createRadialGradient(centerX-radius*.38,centerY-radius*.42,10,centerX,centerY,radius*1.1);
      water.addColorStop(0,'#2a91b8');water.addColorStop(.52,'#0e4d8b');water.addColorStop(1,'#06254e');
      ctx.fillStyle=water;ctx.beginPath();ctx.arc(centerX,centerY,radius,0,Math.PI*2);ctx.fill();ctx.restore();
      ctx.save();ctx.beginPath();ctx.arc(centerX,centerY,radius,0,Math.PI*2);ctx.clip();
      ctx.strokeStyle='rgba(174,230,242,.20)';ctx.lineWidth=.8;
      for(let lat=-75;lat<=75;lat+=15){const ring=[];for(let lng=-180;lng<=180;lng+=3)ring.push([lng,lat]);drawCurve(ring);}
      for(let lng=-180;lng<180;lng+=15){const meridian=[];for(let lat=-89;lat<=89;lat+=3)meridian.push([lng,lat]);drawCurve(meridian);}
      ctx.fillStyle='#17aab1';ctx.strokeStyle='rgba(197,251,237,.60)';ctx.lineWidth=.65;
      world.forEach(ring=>drawCurve(ring,true,true));
      const shading=ctx.createLinearGradient(centerX-radius,centerY-radius*.6,centerX+radius,centerY+radius*.8);
      shading.addColorStop(0,'rgba(210,250,250,.18)');shading.addColorStop(.4,'rgba(210,250,250,0)');shading.addColorStop(1,'rgba(0,9,48,.38)');
      ctx.fillStyle=shading;ctx.fillRect(centerX-radius,centerY-radius,2*radius,2*radius);
      ctx.restore();
      ctx.strokeStyle='rgba(255,255,255,.60)';ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(centerX,centerY,radius,0,Math.PI*2);ctx.stroke();
      const shine=ctx.createRadialGradient(centerX-radius*.42,centerY-radius*.48,4,centerX-radius*.35,centerY-radius*.48,radius*.7);
      shine.addColorStop(0,'rgba(248,255,255,.24)');shine.addColorStop(1,'rgba(248,255,255,0)');
      ctx.fillStyle=shine;ctx.beginPath();ctx.arc(centerX,centerY,radius,0,Math.PI*2);ctx.fill();
    }
    function drawMarkers(){
      const choices=markerEls.map(m=>({...m,p:projection(m.lat,m.lng)}))
        .filter(m=>m.p.z>.16).sort((a,b)=>b.p.z-a.p.z);
      const used=[];const max=width<500?5:7;
      choices.forEach(m=>{
        const score=used.some(q=>Math.abs(q.x-m.p.x)<(width<500?73:99) && Math.abs(q.y-m.p.y)<37);
        const allowed=!score && used.length<max && m.p.x>35 && m.p.x<width-35 && m.p.y>47 && m.p.y<height-33;
        if(allowed){used.push(m.p);m.node.style.display='flex';m.node.style.left=m.p.x+'px';m.node.style.top=m.p.y+'px';m.node.style.opacity=String(Math.min(1,.48+m.p.z*.52));m.node.style.zIndex=String(Math.round(30+m.p.z*50));}
        else m.node.style.display='none';
      });
      const shown=new Set(used); if(!shown.size){markerEls.forEach(m=>m.node.style.display='none');}
    }
    function draw(){if(!width)return;drawGlobe();drawMarkers();}
    function setTilt(deg){tilt=Math.max(-65,Math.min(65,deg))*DEG;tiltInput.value=String(Math.round(deg*2)/2);tiltValue.textContent=(Math.round(deg*10)/10)+'°';draw();}
    function setZoom(v){zoom=Math.max(.74,Math.min(1.4,v));measure();}
    function playState(){pauseBtn.setAttribute('aria-pressed',String(auto));const translations=window.ScholarPhaseGlobeTranslations||{};const locale=window.ScholarPhaseUIlang||'en';const val=(translations[locale]||translations.en||{});pauseBtn.textContent=auto?(val.pause||'Pause'):(val.play||'Resume');}
    pauseBtn.addEventListener('click',()=>{auto=!auto;playState();});
    card.querySelector('#sp-globe-reset').addEventListener('click',()=>{lon=-30*DEG;setTilt(23.5);setZoom(1);draw();});
    card.querySelector('#sp-globe-zoom-in').addEventListener('click',()=>setZoom(zoom*1.12));
    card.querySelector('#sp-globe-zoom-out').addEventListener('click',()=>setZoom(zoom/1.12));
    tiltInput.addEventListener('input',()=>setTilt(Number(tiltInput.value)));
    viewport.addEventListener('pointerdown',e=>{
      if(e.target.closest('a'))return;
      drag=true;lastX=e.clientX;lastY=e.clientY;auto=false;playState();viewport.classList.add('is-dragging');
      viewport.setPointerCapture?.(e.pointerId);
    });
    viewport.addEventListener('pointermove',e=>{if(!drag)return;lon-=(e.clientX-lastX)*.006;setTilt(tilt/DEG+(e.clientY-lastY)*.23);lastX=e.clientX;lastY=e.clientY;draw();});
    function stopDrag(){drag=false;viewport.classList.remove('is-dragging');}
    viewport.addEventListener('pointerup',stopDrag);viewport.addEventListener('pointercancel',stopDrag);viewport.addEventListener('lostpointercapture',stopDrag);
    canvas.addEventListener('keydown',e=>{
      const moves={'ArrowLeft':-.14,'ArrowRight':.14,'ArrowUp':-.09,'ArrowDown':.09};
      if(Object.prototype.hasOwnProperty.call(moves,e.key)){e.preventDefault();auto=false;playState();if(e.key==='ArrowLeft'||e.key==='ArrowRight')lon+=moves[e.key];else setTilt(tilt/DEG+moves[e.key]/DEG*.22);draw();}
      if(e.key==='+'||e.key==='='){e.preventDefault();setZoom(zoom*1.1)}
      if(e.key==='-'){e.preventDefault();setZoom(zoom/1.1)}
    });
    viewport.addEventListener('wheel',e=>{if(e.ctrlKey||e.altKey)return;e.preventDefault();setZoom(zoom*(e.deltaY>0?.94:1.06));},{passive:false});
    if('ResizeObserver' in window){new ResizeObserver(measure).observe(viewport);}else window.addEventListener('resize',measure);
    if('IntersectionObserver' in window){new IntersectionObserver(es=>{visible=es[0].isIntersecting;},{threshold:0}).observe(card);}
    document.addEventListener('visibilitychange',()=>{visible=!document.hidden;});
    window.addEventListener('sp:language-changed',()=>{playState();});
    const source=Array.from(document.scripts).find(s=>(s.src||'').includes('scholarphase-globe.js'));
    const jsonUrl=source?.src.replace(/scholarphase-globe\.js(?:\?.*)?$/,'world-land.json')||'/static/js/world-land.json';
    fetch(jsonUrl).then(r=>{if(!r.ok)throw Error('Map asset not found');return r.json();}).then(polys=>{if(Array.isArray(polys))world=polys;draw();}).catch(e=>console.warn('[ScholarPhase] Map outlines unavailable, globe grid remains interactive:',e.message));
    const tick=t=>{if(auto && visible){const delta=Math.min(35,t-(lastTime||t));lon-=delta*.000055;draw();}lastTime=t;frame=requestAnimationFrame(tick);};
    playState();measure();frame=requestAnimationFrame(tick);
  }
  /* Fix v2: target the REAL blue scholarship-roadmap panel, not an arbitrary
     sibling of the hero heading. The original homepage grid remains untouched. */
  function roadmapCard(heroHeading){
    const tags=Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,p,strong,span,div'));
    const title=tags.find(el=>{
      const own=Array.from(el.childNodes).filter(n=>n.nodeType===3).map(n=>n.textContent).join(' ').trim();
      return /go from curious/i.test(own)||/your scholarship roadmap/i.test(own);
    });
    if(!title)return null;
    let best=null;
    for(let node=title;node&&node!==document.body;node=node.parentElement){
      if(node.contains(heroHeading) || ['SECTION','MAIN','BODY','HTML'].includes(node.tagName))break;
      const text=(node.textContent||'').replace(/\s+/g,' ').toLowerCase();
      if(!text.includes('stay ahead') || !text.includes('explore possibilities'))continue;
      const rect=node.getBoundingClientRect();
      if(rect.width<215 || rect.height<185)continue;
      const style=getComputedStyle(node);
      const navy=style.backgroundColor.match(/^rgba?\(([^)]+)\)/);
      let dark=false;
      if(navy){const rgb=navy[1].split(',').map(Number);dark=rgb.length>=3 && (rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722)<100 && rgb[3]!==0;}
      const classed=/roadmap|hero[-_]?card|hero[-_]?panel|hero[-_]?visual|journey[-_]?card/i.test(node.className||'');
      const gradient=style.backgroundImage && style.backgroundImage!=='none';
      if(dark||gradient||classed){best=node;break;}
      if(!best)best=node;
    }
    return best;
  }
  function findCopyScope(heading,card){
    let current=heading.parentElement;
    let best=current;
    for(let i=0;current&&i<8&&current!==document.body;i++,current=current.parentElement){
      if(current.contains(card))break;
      best=current;
      if(current.querySelector('form') && (current.querySelector('p')||current.querySelector('.lead')))break;
    }
    return best;
  }
  function install(){
    if(!(/^\/$|^\/[a-z]{2}(?:-[a-z]+)?\/$/.test(location.pathname)))return;
    const heading=Array.from(document.querySelectorAll('h1,h2,h3,h4')).find(h=>/find\s+(the\s+)?opportunit/i.test((h.textContent||'').replace(/\s+/g,' ')));
    if(!heading){console.info('[ScholarPhase] Homepage headline not found; globe not placed.');return;}
    const target=roadmapCard(heading);
    if(!target){console.warn('[ScholarPhase] Blue roadmap panel not found; hero untouched to avoid destroying content.');return;}
    const copy=findCopyScope(heading,target);
    const card=createGlobe();
    target.replaceWith(card);
    if(copy){deleteHeroBrand(copy,heading);copy.classList.add('sp-hero-copy-fixed');}
    const section=heading.closest('section')||heading.closest('main');
    if(section)section.classList.add('sp-hero-fixed');
    const parent=card.parentElement;
    if(parent)parent.classList.add('sp-globe-right-column');
    startGlobe(card);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install);else install();
})();
