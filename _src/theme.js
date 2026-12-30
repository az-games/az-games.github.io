{
const b = document.body;
document.getElementById('burger').addEventListener('click', () => {
  if (innerWidth <= 860) b.classList.toggle('open'); else b.classList.toggle('mini');
});
const q = document.getElementById('q'), sr = document.getElementById('sr');
const esc = s => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase();
  const hits = v ? AZ.filter(g => g[1].toLowerCase().includes(v)).slice(0, 8) : [];
  sr.innerHTML = hits.map(g => `<a href="/${esc(g[0])}">${esc(g[1])}</a>`).join('');
  sr.style.display = hits.length ? 'block' : 'none';
});
document.getElementById('sf').addEventListener('submit', e => {
  e.preventDefault(); const a = sr.querySelector('a'); if (a) location.href = a.href;
});
document.addEventListener('click', e => { if (!e.target.closest('.search')) sr.style.display = 'none'; });
document.getElementById('rnd').addEventListener('click', e => {
  e.preventDefault(); location.href = '/' + AZ[Math.floor(Math.random() * AZ.length)][0];
});
const fit = () => {
  document.querySelectorAll('[data-rows]').forEach(gr => {
    const items = [...gr.children];
    items.forEach(i => i.style.display = '');
    const cols = getComputedStyle(gr).gridTemplateColumns.split(' ').length;
    const big = gr.classList.contains('hot') ? 3 : 0;
    const cap = cols * Math.max(+gr.dataset.rows, big ? 2 : 1) - big;
    let show = items.length;
    if (show > cap) show = cap;
    else if (!big && show >= cols) show = Math.floor(show / cols) * cols;
    items.forEach((i, n) => { if (n >= show) i.style.display = 'none'; });
  });
};
fit(); addEventListener('resize', fit);
const st = document.getElementById('stage');
if (st) {
  document.getElementById('play').addEventListener('click', () => {
    st.innerHTML = `<iframe src="${st.dataset.src}" allow="autoplay; fullscreen; gamepad" allowfullscreen title="Game"></iframe>`;
  });
  document.getElementById('fs').addEventListener('click', () => {
    (st.requestFullscreen || st.webkitRequestFullscreen || (() => {})).call(st);
  });
}
}

(function(){
  const gr=document.getElementById('gr'), gl=document.querySelector('.gl'), box=document.getElementById('sidefill');
  if(!gr||!gl||!box) return;
  const run=()=>{
    const t=[...box.children]; t.forEach(x=>x.style.display='');
    if(getComputedStyle(document.querySelector('.gp')).gridTemplateColumns.split(' ').length<2){
      const cols=getComputedStyle(box).gridTemplateColumns.split(' ').length;
      t.forEach((x,n)=>{ if(n>=cols*2) x.style.display='none'; }); return;
    }
    let n=t.length;
    while(n>2 && gr.offsetHeight>gl.offsetHeight){ n-=2; t.forEach((x,k)=>{ x.style.display = k<n?'':'none'; }); }
  };
  addEventListener('load',run); addEventListener('resize',run); setTimeout(run,300);
})();
