/** Draw signal plots using values supplied by the observatory. */
export function drawSignals(snapshot){
  plot(document.querySelector('#spectrum'),snapshot.spectrum,'spectrum');
  plot(document.querySelector('#waveform'),snapshot.waveform,'waveform');
}
/** @param {HTMLCanvasElement} canvas @param {number[]} values @param {string} kind */
function plot(canvas,values,kind){
  const r=canvas.getBoundingClientRect(),d=window.devicePixelRatio||1,c=canvas.getContext('2d');
  canvas.width=r.width*d;canvas.height=r.height*d;c.scale(d,d);const w=r.width,h=r.height;
  c.strokeStyle='#94a08b30';c.lineWidth=.5;
  for(let x=0;x<w;x+=w/8){c.beginPath();c.moveTo(x,8);c.lineTo(x,h-5);c.stroke();}
  for(let y=12;y<h;y+=h/4){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();}
  if(!values?.length)return;
  const p=values.map((v,i)=>({x:i*w/(values.length-1),y:h-9-Math.max(0,Math.min(1,v))*(h-20)}));
  c.beginPath();c.moveTo(0,h-8);p.forEach(v=>c.lineTo(v.x,v.y));c.lineTo(w,h-8);c.closePath();
  const fill=c.createLinearGradient(0,0,0,h);fill.addColorStop(0,kind==='spectrum'?'#c4793d55':'#587e7233');fill.addColorStop(1,'#f1efe600');c.fillStyle=fill;c.fill();
  c.beginPath();p.forEach((v,i)=>i?c.lineTo(v.x,v.y):c.moveTo(v.x,v.y));c.strokeStyle=kind==='spectrum'?'#bc6e35':'#57786a';c.lineWidth=1.15;c.stroke();
}
/** @param {HTMLElement} element @param {object[]} events */
export function renderEvents(element,events){
  element.replaceChildren();
  if(!events.length){const p=document.createElement('p');p.className='waiting';p.textContent='Listening. No anomalies in this interval.';element.append(p);return;}
  [...events].sort((a,b)=>Number(b.time)-Number(a.time)).slice(0,8).forEach(e=>{const row=document.createElement('div');row.className='event '+(e.level==='watch'?'alert':e.level==='signal'?'signal':'');
    const time=document.createElement('time');time.textContent=clock(Number(e.time)||0).slice(3);
    const text=document.createElement('p');text.textContent=e.title;const detail=document.createElement('small');detail.textContent=e.detail;text.append(detail);row.append(time,text);element.append(row);});
}
/** @param {number} seconds @returns {string} */
export function clock(seconds){return [Math.floor(seconds/3600),Math.floor(seconds/60)%60,Math.floor(seconds)%60].map(x=>String(x).padStart(2,'0')).join(':');}
