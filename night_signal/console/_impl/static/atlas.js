/** @typedef {{id:string,name:string,x:number,y:number,kind:string}} Target */
/** Create an interactive plotting instrument. @param {HTMLCanvasElement} canvas @param {(id:string)=>void} select */
export function createAtlas(canvas, select) {
  const state = {targets:[], selected:'vela', time:0, width:0, height:0};
  const ctx = canvas.getContext('2d');
  const stars = Array.from({length:430}, (_,i)=>({x:random(i*3),y:random(i*3+1),r:random(i*3+2)}));
  const draw = () => render(ctx, canvas, state, stars);
  new ResizeObserver(draw).observe(canvas);
  canvas.addEventListener('click', e => {
    const box=canvas.getBoundingClientRect(), x=e.clientX-box.left, y=e.clientY-box.top;
    const nearest=state.targets.map(t=>({id:t.id,d:Math.hypot(point(t,state).x-x,point(t,state).y-y)})).sort((a,b)=>a.d-b.d)[0];
    if(nearest&&nearest.d<36) select(nearest.id);
  });
  return {update(targets,selected,time){state.targets=targets;state.selected=selected;state.time=time;draw();}};
}
/** @param {number} n @returns {number} */
function random(n){const v=Math.sin(n*127.1+311.7)*43758.5453;return v-Math.floor(v);}
/** @param {Target} t @param {object} s */
function point(t,s){return {x:s.width*(.14+t.x*.72),y:s.height*(.13+t.y*.74)};}
/** @param {CanvasRenderingContext2D} c @param {HTMLCanvasElement} canvas @param {object} s @param {object[]} stars */
function render(c,canvas,s,stars){
  const box=canvas.getBoundingClientRect(), dpr=window.devicePixelRatio||1;
  s.width=box.width;s.height=box.height;canvas.width=box.width*dpr;canvas.height=box.height*dpr;c.scale(dpr,dpr);
  const w=s.width,h=s.height,cx=w*.51,cy=h*.51,r=Math.min(w*.41,h*.45);
  c.clearRect(0,0,w,h);grid(c,w,h,cx,cy,r);starscape(c,stars,w,h,cx,cy,r);
  const targets=s.targets;
  c.strokeStyle='#70817d66';c.lineWidth=.6;c.beginPath();
  targets.forEach((t,i)=>{const p=point(t,s);if(i===0)c.moveTo(p.x,p.y);else c.lineTo(p.x,p.y);});c.stroke();
  targets.forEach(t=>drawTarget(c,t,point(t,s),t.id===s.selected,w<500));
  c.save();c.translate(cx,cy);c.rotate(-.47);c.strokeStyle='#80938535';c.lineWidth=1;
  c.beginPath();c.ellipse(0,0,r*1.12,r*.44,0,0,Math.PI*2);c.stroke();c.restore();
}
/** @param {CanvasRenderingContext2D} c @param {number} w @param {number} h @param {number} cx @param {number} cy @param {number} r */
function grid(c,w,h,cx,cy,r){
  c.strokeStyle='#8d9b8b22';c.lineWidth=.6;
  for(let x=0;x<w;x+=32){c.beginPath();c.moveTo(x,0);c.lineTo(x,h);c.stroke();}
  for(let y=0;y<h;y+=32){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();}
  for(let i=1;i<=4;i++){c.beginPath();c.arc(cx,cy,r*i/4,0,Math.PI*2);c.strokeStyle=i===4?'#778e7c90':'#81958544';c.stroke();}
  for(let i=0;i<72;i++){const a=i*Math.PI/36,l=i%6===0?9:4;c.beginPath();c.moveTo(cx+Math.cos(a)*(r+4),cy+Math.sin(a)*(r+4));c.lineTo(cx+Math.cos(a)*(r+l+4),cy+Math.sin(a)*(r+l+4));c.stroke();}
  c.setLineDash([3,5]);c.strokeStyle='#79917f70';c.beginPath();c.moveTo(cx-r-18,cy);c.lineTo(cx+r+18,cy);c.moveTo(cx,cy-r-18);c.lineTo(cx,cy+r+18);c.stroke();c.setLineDash([]);
  c.font='7px monospace';c.fillStyle='#8a9a86';c.textAlign='center';['00h','06h','12h','18h'].forEach((v,i)=>{const a=i*Math.PI/2-Math.PI/2;c.fillText(v,cx+Math.cos(a)*(r+21),cy+Math.sin(a)*(r+21)+2);});
}
/** @param {CanvasRenderingContext2D} c @param {object[]} stars @param {number} w @param {number} h @param {number} cx @param {number} cy @param {number} r */
function starscape(c,stars,w,h,cx,cy,r){
  stars.forEach((s,i)=>{const x=s.x*w,y=s.y*h,dist=Math.hypot(x-cx,y-cy);if(dist>r*1.08)return;
    c.fillStyle=dist<r?`rgba(45,68,67,${.18+s.r*.7})`:'#78917c30';c.beginPath();c.arc(x,y,.3+s.r*1.25,0,Math.PI*2);c.fill();
    if(s.r>.95){c.strokeStyle='#516d6770';c.lineWidth=.6;c.beginPath();c.moveTo(x-4,y);c.lineTo(x+4,y);c.moveTo(x,y-4);c.lineTo(x,y+4);c.stroke();}
  });
}
/** @param {CanvasRenderingContext2D} c @param {Target} t @param {{x:number,y:number}} p @param {boolean} active */
function drawTarget(c,t,p,active,compact){
  c.strokeStyle=active?'#be6033':'#607c77';c.fillStyle=active?'#be6033':'#435f5b';c.lineWidth=1;
  if(active){c.fillStyle='#c87e3015';c.beginPath();c.arc(p.x,p.y,31,0,Math.PI*2);c.fill();c.setLineDash([2,4]);c.beginPath();c.arc(p.x,p.y,25,0,Math.PI*2);c.stroke();c.setLineDash([]);
    c.beginPath();c.moveTo(p.x-37,p.y);c.lineTo(p.x-13,p.y);c.moveTo(p.x+13,p.y);c.lineTo(p.x+37,p.y);c.moveTo(p.x,p.y-37);c.lineTo(p.x,p.y-13);c.moveTo(p.x,p.y+13);c.lineTo(p.x,p.y+37);c.stroke();}
  c.fillStyle=active?'#be6033':'#435f5b';c.beginPath();c.arc(p.x,p.y,active?4:2.5,0,Math.PI*2);c.fill();
  c.beginPath();c.arc(p.x,p.y,active?9:6,0,Math.PI*2);c.stroke();if(compact&&!active)return;c.font=(active?'500 ':'')+(compact?'10px monospace':'9px monospace');c.textAlign='left';
  c.fillText(t.name.toUpperCase(),p.x+14,p.y-(active?18:9));
  if(active){c.font=compact?'8px monospace':'8px monospace';c.fillStyle='#9b775a';c.fillText('SOURCE ACQUIRED',p.x+14,p.y-7);}
}
