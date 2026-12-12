/** @param {(url:string,options?:object)=>Promise<object>} request @param {(text:string)=>void} toast @param {()=>object} current */
export function setupArchive(request,toast,current){
  const dialog=document.querySelector('#investigation-dialog'),archive=document.querySelector('#archive-dialog');
  let captured=null;
  const record=()=>{const state=current();captured={...state,target:state.target?{...state.target}:null,snapshot:state.snapshot?{...state.snapshot}:null};openRecord(dialog,captured,toast);};
  document.querySelector('#record').addEventListener('click',record);
  document.querySelector('#archive-nav').addEventListener('click',()=>showArchive(archive,request,toast));
  document.querySelector('#investigation-form').addEventListener('submit',async e=>{
    e.preventDefault();const state=captured;if(!state?.snapshot){toast('Wait for a signal before recording.');return;}
    const button=e.target.querySelector('button[type=submit]');button.disabled=true;
    try{await request('/api/investigations',{method:'POST',body:JSON.stringify({target_id:state.target.id,title:document.querySelector('#investigation-title').value.trim(),notes:document.querySelector('#investigation-notes').value,observed_at:state.elapsed,frequency:state.snapshot.frequency,snr:state.snapshot.snr})});dialog.close();toast('Investigation saved to the station archive.');}
    catch(error){toast(error.message);}finally{button.disabled=false;}
  });
  return {record,archive:()=>showArchive(archive,request,toast)};
}
/** @param {HTMLDialogElement} dialog @param {object} state @param {Function} toast */
function openRecord(dialog,state,toast){
  if(!state.snapshot||!state.target){toast('Wait for a signal before recording.');return;}
  document.querySelector('#investigation-title').value=state.target.name+' · signal observation';
  document.querySelector('#investigation-notes').value='';
  document.querySelector('#capture-meta').textContent=`${state.snapshot.frequency.toFixed(2)} MHz · ${state.snapshot.snr.toFixed(1)} dB SNR · T+${Math.floor(state.elapsed)}s`;
  dialog.showModal();
}
/** @param {HTMLDialogElement} dialog @param {Function} request @param {Function} toast */
async function showArchive(dialog,request,toast){
  const list=document.querySelector('#archive-list');list.textContent='Reading the station archive…';if(!dialog.open)dialog.showModal();
  try{const data=await request('/api/investigations');list.replaceChildren();
    if(!data.investigations.length){const empty=document.createElement('p');empty.className='empty-archive';empty.textContent='No investigations yet. Acquire a source and record your first signal.';list.append(empty);}
    data.investigations.forEach(item=>list.append(archiveItem(item,request,toast,()=>showArchive(dialog,request,toast))));
  }catch(error){list.textContent=error.message;}
}
/** @param {object} item @param {Function} request @param {Function} toast @param {Function} refresh */
function archiveItem(item,request,toast,refresh){
  const row=document.createElement('article');row.className='archive-item';
  const meta=document.createElement('div');meta.className='eyebrow';meta.textContent=`${item.status.toUpperCase()} / ${item.target_id.toUpperCase()} / ${new Date(item.created_at).toLocaleDateString()}`;
  const title=document.createElement('h3');title.textContent=item.title;
  const notes=document.createElement('textarea');notes.rows=3;notes.value=item.notes;notes.maxLength=4000;notes.setAttribute('aria-label','Notes for '+item.title);
  const footer=document.createElement('footer');const info=document.createElement('span');info.textContent=`${Number(item.frequency).toFixed(2)} MHz · ${Number(item.snr).toFixed(1)} dB`;
  const actions=document.createElement('div');
  const save=button('Save notes',async()=>{await request('/api/investigations/'+item.id,{method:'PATCH',body:JSON.stringify({notes:notes.value,status:item.status})});toast('Field notes saved.');},toast);
  const resolve=button(item.status==='resolved'?'Reopen':'Mark resolved',async()=>{await request('/api/investigations/'+item.id,{method:'PATCH',body:JSON.stringify({notes:notes.value,status:item.status==='resolved'?'open':'resolved'})});await refresh();},toast);
  actions.append(save,resolve);footer.append(info,actions);row.append(meta,title,notes,footer);return row;
}
/** @param {string} title @param {Function} action @param {Function} toast */
function button(title,action,toast){const b=document.createElement('button');b.className='small-button';b.textContent=title;b.addEventListener('click',async()=>{b.disabled=true;try{await action();}catch(e){toast(e.message);}finally{b.disabled=false;}});return b;}
