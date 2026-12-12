/** A real backend adapter, or an explicitly labelled browser-only demonstration. */
export async function createRequest(){
  if(location.hostname.endsWith('github.io')||new URLSearchParams(location.search).has('demo'))return demonstration();
  return serverRequest;
}
/** @param {string} url @param {object} options @returns {Promise<object>} */
async function serverRequest(url,options={}){
  const response=await fetch(url,{...options,headers:{'Content-Type':'application/json',...options.headers}});
  if(!response.ok){let detail='';try{detail=(await response.json()).error||'';}catch{}throw new Error(detail||`Station request failed (${response.status}). Please try again.`);}
  return response.json();
}
/** @returns {Promise<Function>} */
async function demonstration(){
  const response=await fetch('./demo-data.json');if(!response.ok)throw new Error('The demonstration data could not be loaded.');const data=await response.json();
  document.body.dataset.mode='demo';
  document.querySelector('.station small').textContent='LOCAL DEMO / BROWSER STORAGE';
  document.querySelector('.receiver-footnote').textContent='Demo observations stay in this browser only.';
  document.querySelector('.dialog-copy').textContent='Capture a demo observation in this browser’s local storage.';
  return async(url,options={})=>{const parsed=new URL(url,location.origin);
    if(parsed.pathname==='/api/targets')return {targets:data.targets};
    if(parsed.pathname==='/api/snapshot')return synthetic(data,parsed.searchParams);
    if(parsed.pathname.startsWith('/api/investigations'))return records(parsed.pathname,options);
    throw new Error('This operation is unavailable in the browser demo.');};
}
/** @param {object} data @param {URLSearchParams} q @returns {object} */
function synthetic(data,q){
  const elapsed=Number(q.get('elapsed')),frequency=Number(q.get('frequency')),gain=Number(q.get('gain'));
  const target=data.targets.find(t=>t.id===q.get('target'))||data.targets[0];
  const strength=Math.exp(-Math.pow((frequency-target.frequency)/.85,2))*gain/100;
  const pulse=(Math.sin(elapsed*1.1)+1)/2,phase=elapsed*.3;
  const spectrum=Array.from({length:64},(_,i)=>Math.min(.97,.06+Math.abs(Math.sin(i*2.7+phase))*.06+strength*.8*Math.exp(-Math.pow((i-32)/3,2))));
  const waveform=Array.from({length:128},(_,i)=>.5+Math.sin(i*.47+elapsed)*(.08+strength*.32)*(0.5+Math.sin(i*.04)**2*.5));
  return {elapsed,target_id:target.id,frequency,gain,snr:2+strength*23,flux:strength*3.2+pulse*.1,drift:Math.sin(phase)*.02,confidence:Math.min(99,30+strength*65),spectrum,waveform,events:[{id:'demo-source',time:0,level:'info',title:'Browser simulation initialized',detail:'Synthetic telemetry · local-only archive'},{id:'demo-lock',time:Math.floor(elapsed/10)*10,level:strength>.4?'info':'watch',title:strength>.4?'Narrowband signal acquired':'Receiver outside source band',detail:target.name+' / '+frequency.toFixed(2)+' MHz'}]};
}
/** @param {string} path @param {object} options @returns {object} */
function records(path,options){
  let entries;try{entries=JSON.parse(localStorage.getItem('night-signal-investigations')||'[]');}catch{throw new Error('Browser storage is unavailable. Enable local storage to save investigations.');}
  if(!Array.isArray(entries))throw new Error('The local archive is invalid. Export or clear this site’s browser storage before continuing.');
  if(!options.method||options.method==='GET')return {investigations:entries};
  const body=JSON.parse(options.body);let item;
  if(options.method==='POST'){item={...body,id:crypto.randomUUID(),status:'open',created_at:new Date().toISOString()};entries.unshift(item);}
  else{item=entries.find(x=>x.id===path.split('/').pop());if(!item)throw new Error('Investigation not found.');item.notes=body.notes;item.status=body.status;}
  try{localStorage.setItem('night-signal-investigations',JSON.stringify(entries));}catch{throw new Error('Browser storage is full or disabled. The investigation was not saved.');}return item;
}
