---
name: motion-library
description: Library of pre-built, tested motion effects to drop into the dashboard instead of writing them from scratch. Word-by-word scroll reveals, parallax layers, mouse-follow 3D tilt, a three.js 3D hero object, an FPS guard and reduced-motion handling. Use when adding or changing animation on any page.
---

# Motion library

Copy these recipes into `scripts/theme/dashboard.js` / `dashboard.css` and adapt them; don't reinvent them.
Every recipe obeys the same three safety rules:

1. **Reduced motion wins.** If `matchMedia('(prefers-reduced-motion: reduce)').matches`, skip the effect and show the final state.
2. **Lite mode.** If `<html>` has class `lite` (set by the FPS guard below), skip continuous or heavy effects (parallax, 3D, orbs).
3. **Only `transform` and `opacity`** are animated, and loops pause when off-screen (IntersectionObserver) or when the tab is hidden.

---

## 0. FPS guard (install first)
Keeps everything ≥ 24 FPS: measures the first ~60 frames and drops to lite mode on slow devices.
```js
function fpsGuard(){
  let n=0,t0=performance.now();
  function tick(t){ if(++n<60) return requestAnimationFrame(tick);
    const fps=60000/(t-t0); if(fps<24) document.documentElement.classList.add('lite'); }
  requestAnimationFrame(tick);
}
```
```css
.lite .orb,.lite [data-parallax],.lite .hero3d canvas{animation:none!important;transform:none!important}
.lite .glass{backdrop-filter:none;-webkit-backdrop-filter:none;background:var(--glass-solid)}
```

## 1. Words appear on scroll
Split a heading into words; each fades and rises in with a 40ms stagger when it enters view. The real text stays in the DOM, so screen readers and copy-paste still work.
```js
function wordReveal(sel){
  document.querySelectorAll(sel).forEach(el=>{
    if(el.dataset.split) return; el.dataset.split=1; el.setAttribute('aria-label',el.textContent);
    // split text nodes only, so <mark>/<strong> children survive
    const walk=n=>{[...n.childNodes].forEach(c=>{ if(c.nodeType===3){ const f=document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(w=>{ if(!w.trim()){f.append(w);return}
          const s=document.createElement('span'); s.className='w'; s.setAttribute('aria-hidden','true'); s.textContent=w; f.append(s);});
        c.replaceWith(f);} else if(c.nodeType===1) walk(c); });};
    walk(el);
    el.querySelectorAll('.w').forEach((w,i)=>w.style.transitionDelay=(i*40)+'ms');
  });
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.3});
  document.querySelectorAll(sel).forEach(el=>io.observe(el));
}
```
```css
.w{display:inline-block;opacity:0;transform:translateY(.4em);transition:opacity .6s cubic-bezier(.2,.7,.2,1),transform .6s cubic-bezier(.2,.7,.2,1)}
.in .w{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.w{opacity:1;transform:none;transition:none}}
```

## 2. Parallax layers (pictures move at different speeds)
Give any decorative layer `data-parallax="0.12"` (fraction of scroll; negative moves the opposite way). Use it on background orbs, the hero illustration and the map's decorative grid, **never on text or data**.
```js
function parallax(){
  const els=[...document.querySelectorAll('[data-parallax]')]; if(!els.length) return;
  let ticking=false;
  function update(){ const y=scrollY; els.forEach(el=>{ el.style.transform=`translate3d(0,${(y*parseFloat(el.dataset.parallax)).toFixed(1)}px,0)`;}); ticking=false; }
  addEventListener('scroll',()=>{ if(!ticking && !document.documentElement.classList.contains('lite')){ticking=true;requestAnimationFrame(update);} },{passive:true});
}
```

## 3. Mouse-follow 3D tilt (cards and hero art)
Elements with `data-tilt` rotate up to 6° toward the pointer, with a soft moving glare. Only on precise pointers (`(pointer:fine)`), not touch.
```js
function tilt(){
  if(!matchMedia('(pointer:fine)').matches) return;
  document.querySelectorAll('[data-tilt]').forEach(el=>{
    const max=parseFloat(el.dataset.tilt)||6;
    el.addEventListener('pointermove',e=>{ if(document.documentElement.classList.contains('lite')) return;
      const r=el.getBoundingClientRect(), x=(e.clientX-r.left)/r.width-.5, y=(e.clientY-r.top)/r.height-.5;
      el.style.transform=`perspective(900px) rotateX(${(-y*max).toFixed(2)}deg) rotateY(${(x*max).toFixed(2)}deg)`;
      el.style.setProperty('--gx',(x+.5)*100+'%'); el.style.setProperty('--gy',(y+.5)*100+'%'); });
    el.addEventListener('pointerleave',()=>{ el.style.transform=''; });
  });
}
```
```css
[data-tilt]{transition:transform .25s cubic-bezier(.2,.7,.2,1);transform-style:preserve-3d;will-change:transform}
[data-tilt]::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;
  background:radial-gradient(400px circle at var(--gx,50%) var(--gy,50%),rgba(255,255,255,.10),transparent 60%);opacity:0;transition:opacity .3s}
[data-tilt]:hover::after{opacity:1}
```

## 4. Real-time 3D hero object (three.js)
A slowly rotating, low-poly **stack of shipping boxes** (on brand for inventory) in glassy material that turns toward the
mouse. It's lazy-loaded from cdnjs, **pinned to r128** (the last UMD build; the page's security policy allows cdnjs),
so the page never waits for it. If the load fails, if the device is in lite mode, or if the user prefers reduced motion, the
CSS fallback (a static illustration) stays.
```js
function hero3D(host){
  if(!host || matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('lite')) return;
  const s=document.createElement('script');
  s.src='https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'; s.async=true;
  s.onload=()=>{ try{
    const T=window.THREE, w=host.clientWidth, h=host.clientHeight;
    const r=new T.WebGLRenderer({antialias:true,alpha:true}); r.setPixelRatio(Math.min(devicePixelRatio,2)); r.setSize(w,h);
    const sc=new T.Scene(), cam=new T.PerspectiveCamera(35,w/h,.1,100); cam.position.set(0,1.2,7);
    sc.add(new T.AmbientLight(0xffffff,.55)); const dl=new T.DirectionalLight(0xffffff,.9); dl.position.set(3,5,4); sc.add(dl);
    const g=new T.Group(), css=getComputedStyle(document.documentElement);
    const col=c=>new T.Color(css.getPropertyValue(c).trim()||'#3b82f6');
    [[0,0,0,1.6,'--accent'],[1.25,-.2,.3,1.1,'--teal'],[-.9,1.1,-.2,1.0,'--amber'],[.35,1.35,.4,.8,'--accent']].forEach(([x,y,z,s2,c])=>{
      const m=new T.Mesh(new T.BoxGeometry(s2,s2*.8,s2), new T.MeshStandardMaterial({color:col(c),roughness:.35,metalness:.1,transparent:true,opacity:.92}));
      m.position.set(x,y,z); m.rotation.y=Math.random()*.6; g.add(m);
      const e=new T.LineSegments(new T.EdgesGeometry(m.geometry),new T.LineBasicMaterial({color:0xffffff,transparent:true,opacity:.35})); m.add(e);
    });
    sc.add(g); host.querySelector('.hero3d-fallback')?.remove(); host.appendChild(r.domElement);
    let mx=0,my=0,run=true; addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});
    new IntersectionObserver(([e])=>{run=e.isIntersecting; if(run) loop();}).observe(host);
    document.addEventListener('visibilitychange',()=>{run=!document.hidden; if(run) loop();});
    let raf=0, spin=0, ty=0; function loop(){ cancelAnimationFrame(raf); if(!run) return;
      spin+=.004;                                   // slow idle turn
      ty+=((mx*.8)-ty)*.05;                         // eased turn toward the mouse
      g.rotation.y=spin+ty;
      g.rotation.x+=((my*.35)-g.rotation.x)*.05; g.rotation.z+=((-mx*.15)-g.rotation.z)*.05;
      r.render(sc,cam); raf=requestAnimationFrame(loop); }
    new ResizeObserver(()=>{const W=host.clientWidth,H=host.clientHeight; r.setSize(W,H); cam.aspect=W/H; cam.updateProjectionMatrix();}).observe(host);
    loop();
  }catch(err){ /* keep fallback */ } };
  document.head.appendChild(s);
}
```
Host markup: `<div class="hero3d" aria-hidden="true"><div class="hero3d-fallback"><!-- inline SVG boxes --></div></div>`
with a fixed aspect ratio (e.g. `aspect-ratio: 1/1; max-width: 360px`) so nothing jumps when the canvas mounts.

## 5. Count-up, bar growth, line draw (data motion)
These already exist in the project. Keep them: count-ups end on the exact original string, bars use `scaleX` from 0,
and lines use `stroke-dashoffset`. Data motion runs **once**, on first view.

## Boot order
```js
fpsGuard(); wordReveal('.hero h1, .section-title'); parallax(); tilt(); hero3D(document.querySelector('.hero3d'));
```
