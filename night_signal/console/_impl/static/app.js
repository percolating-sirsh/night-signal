import {createAtlas} from './atlas.js';
import {drawSignals,renderEvents,clock} from './charts.js';
import {setupArchive} from './archive.js';
import {createRequest} from './api.js';
/** @typedef {{id:string,name:string,designation:string,ra:string,dec:string,x:number,y:number,kind:string,distance:string,description:string,frequency:number}} Target */
/** @returns {void} */
async function main(){
  const request=await createRequest();
  const state={targets:[],target:null,snapshot:null,elapsed:0,paused:false,busy:false,last:performance.now(),sequence:0};
  const atlas=createAtlas(document.querySelector('#atlas'),id=>selectTarget(state,id,atlas,request));
  const archive=setupArchive(request,toast,()=>state);
  controls(state,atlas,archive,request);
  const tick=async()=>{const now=performance.now();if(!state.paused)state.elapsed+=(now-state.last)/1000;state.last=now;document.querySelector('#elapsed').textContent=clock(state.elapsed);if(state.target&&!state.paused&&!state.busy)await acquire(state,atlas,request);};
  request('/api/targets').then(data=>{state.targets=data.targets;selectTarget(state,'vela',atlas,request);}).catch(e=>{status(false);toast(e.message);});
  setInterval(tick,1000);window.addEventListener('resize',()=>{if(state.snapshot)drawSignals(state.snapshot);});
}
/** @param {object} state @param {object} atlas @returns {Promise<void>} */
async function acquire(state,atlas,request){
  state.busy=true;const sequence=++state.sequence;
  const query=new URLSearchParams({elapsed:state.elapsed.toFixed(2),target:state.target.id,frequency:document.querySelector('#frequency').value,gain:document.querySelector('#gain').value});
  try{const data=await request('/api/snapshot?'+query);if(sequence!==state.sequence)return;state.snapshot=data;status(true);renderSnapshot(data);atlas.update(state.targets,state.target.id,state.elapsed);}
  catch(error){status(false);document.querySelector('#connection').title=error.message;}
  finally{state.busy=false;}
}
/** @param {object} state @param {string} id @param {object} atlas */
function selectTarget(state,id,atlas,request){
  const target=state.targets.find(t=>t.id===id)||state.targets[0];if(!target)return;
  state.target=target;state.snapshot=null;state.sequence++;
  ['name','kind','designation','description','ra','dec','distance'].forEach(key=>{document.querySelector('#target-'+key).textContent=target[key];});
  document.querySelector('#frequency').value=target.frequency;tuningLabels();renderTargets(state,atlas,request);atlas.update(state.targets,target.id,state.elapsed);acquire(state,atlas,request);
}
/** @param {object} state @param {object} atlas */
function renderTargets(state,atlas,request){
  const list=document.querySelector('#targets'),query=document.querySelector('#target-search').value.toLowerCase();list.replaceChildren();
  state.targets.filter(t=>(t.name+' '+t.kind).toLowerCase().includes(query)).forEach(t=>{const b=document.createElement('button');b.className='target-button'+(t.id===state.target?.id?' selected':'');b.textContent=t.name;b.setAttribute('aria-pressed',String(t.id===state.target?.id));b.addEventListener('click',()=>selectTarget(state,t.id,atlas,request));list.append(b);});
  if(!list.childElementCount){const text=document.createElement('span');text.className='target-button';text.textContent='No sources found';list.append(text);}
}
/** @param {object} data */
function renderSnapshot(data){
  document.querySelector('#snr').textContent=Number(data.snr).toFixed(1)+' dB';
  document.querySelector('#signal-flux').textContent=Number(data.flux).toFixed(2);
  document.querySelector('#signal-confidence').textContent=Math.round(data.confidence)+'%';
  document.querySelector('#event-count').textContent=String(data.events.length).padStart(2,'0')+' EVENTS';drawSignals(data);renderEvents(document.querySelector('#events'),data.events);
}
/** @param {object} state @param {object} atlas @param {object} archive */
function controls(state,atlas,archive,request){
  const pause=()=>{state.paused=!state.paused;document.querySelector('#pause').textContent=state.paused?'▶ Resume session':'Ⅱ Pause session';document.querySelector('#pause').setAttribute('aria-pressed',String(state.paused));document.querySelector('#live-pill').textContent=state.paused?'PAUSED':'LIVE';};
  document.querySelector('#pause').addEventListener('click',pause);
  document.querySelector('#target-search').addEventListener('input',()=>renderTargets(state,atlas,request));
  ['frequency','gain'].forEach(id=>document.querySelector('#'+id).addEventListener('input',()=>{tuningLabels();if(state.target)acquire(state,atlas,request);}));
  document.querySelector('#auto-tune').addEventListener('click',()=>{if(state.target){document.querySelector('#frequency').value=state.target.frequency;tuningLabels();acquire(state,atlas,request);}});
  document.querySelector('#reset-view').addEventListener('click',()=>selectTarget(state,'vela',atlas,request));
  document.querySelector('#sky-nav').addEventListener('click',()=>document.querySelector('.atlas-panel').scrollIntoView({behavior:'smooth'}));
  const help=()=>document.querySelector('#help-dialog').showModal();['help-open','help-nav'].forEach(id=>document.querySelector('#'+id).addEventListener('click',help));
  document.querySelectorAll('.close-dialog').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
  document.querySelectorAll('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();}}));
  window.addEventListener('keydown',e=>{if(/INPUT|TEXTAREA/.test(e.target.tagName)||document.querySelector('dialog[open]'))return;const fn={' ':pause,'a':archive.archive,'r':archive.record,'?':help}[e.key.toLowerCase()];if(fn){e.preventDefault();fn();}});
}
/** @returns {void} */
function tuningLabels(){document.querySelector('#frequency-value').textContent=Number(document.querySelector('#frequency').value).toFixed(2)+' MHz';document.querySelector('#gain-value').textContent=document.querySelector('#gain').value+' %';}
/** @param {boolean} connected */
function status(connected){document.querySelector('#connection').textContent=connected?(document.body.dataset.mode==='demo'?'DEMO / BROWSER':'RECEIVING TRANSMISSION'):'CONNECTION LOST';document.querySelector('.status-dot').style.background=connected?'#849478':'#c45e30';document.querySelector('#station-state').textContent=connected?'ALL SYSTEMS NOMINAL':'RECEIVER OFFLINE';}
/** @param {string} message */
function toast(message){const box=document.querySelector('#toast');box.textContent=message;box.classList.add('visible');setTimeout(()=>box.classList.remove('visible'),4500);}
main().catch(error=>{status(false);toast(error.message);});
