const $ = id => document.getElementById(id);
const methods = {direct:'Direct enumeration',compatible:'Normalized compatible means',conditional:'Local conditional means',mixture:'Conditional mixture · oracle',dependency:'Dependency cache · exact',literal_score:'Literal raw score · secondary'};
const modelNames = {independent:'Independent',common:'Common latent',opposed:'Opposed latent',strong_common:'Strong common'};
let index, current, selected, station=0, origin=0, generation=0, previous, timer, step=0, limit=24, startupTicket=0;
const steps=['Start with all 256 availability states and their known joint probabilities.','Keep the nearby-state condition. Compatible means average over the remaining states.','Condition on the full local state. This retains more information about dependent shocks.','Evaluate the choice after averaging—or mix the complete conditional choices. Nonlinearity makes the distinction matter.'];
const key='station-state-review-v1';
const pct = n => (100*n).toFixed(5)+'%';
const say = message => $('status').textContent=message;
const escape = text => String(text).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function controls(){
 const settings=$('settings');
 const groups=[['Layout','layout',Array.from({length:12},(_,i)=>[i,String(i+1).padStart(2,'0')])],['Availability distribution','model',Object.entries(modelNames)],['Shock amplitude','amplitude',[0,.25,.75,1.5].map(n=>[n,String(n)])],['Distance penalty / km','beta',[[-2,'−2'],[-5,'−5']]]];
 settings.innerHTML=groups.map(([label,field,options])=>`<fieldset><legend>${label}</legend><div ${field==='layout'?'id="layouts"':''}>${options.map(([value,text])=>`<button data-field="${field}" data-value="${value}" aria-pressed="false">${text}</button>`).join('')}</div></fieldset>`).join('');
 settings.addEventListener('click',event=>{const b=event.target.closest('button[data-field]');if(!b||!selected)return;const field=b.dataset.field;const value=field==='model'?b.dataset.value:Number(b.dataset.value);const target=index.cases.find(row=>['layout','model','amplitude','beta'].every(k=>row[k]===(k===field?value:selected[k])));if(target)load(target.id);});
 $('station').innerHTML=Array.from({length:8},(_,i)=>`<option value="${i}">${i+1}</option>`).join('');
 $('origin').innerHTML=Array.from({length:21},(_,i)=>`<option value="${i}">${i+1}</option>`).join('');
}
async function load(id,{remember=true}={}){
 const row=index.cases.find(row=>row.id===id);if(!row)return;
 if(remember&&current)previous={id:current.id,station,origin};
 const request=++generation;stop();current=null;selected=row;$('evidence').hidden=true;$('retry').hidden=true;say('Loading the saved system…');
 document.querySelectorAll('[data-field]').forEach(b=>b.setAttribute('aria-pressed',String(String(row[b.dataset.field])===b.dataset.value)));
 $('case-label').textContent=row.id;
 try{
  const response=await fetch('data/'+row.path,{cache:'no-cache'});if(!response.ok)throw Error('HTTP '+response.status);
  const bytes=await response.arrayBuffer();const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(digest!==row.sha256)throw Error('Evidence checksum mismatch');
  const data=JSON.parse(new TextDecoder().decode(bytes));if(data.id!==row.id)throw Error('Saved case identity mismatch');
  if(request!==generation)return;current=data;$('evidence').hidden=false;render();say('Verified saved system '+row.id+'.');
 }catch(error){if(request!==generation)return;current=null;$('evidence').hidden=true;$('retry').hidden=false;say('This saved system could not be verified. '+error.message+'. Retry to load its evidence.');}
}
function map(){
 const stations=current.stations_m,origins=current.origins_m,all=[...stations,...origins];
 const xs=all.map(p=>p[0]),ys=all.map(p=>p[1]);const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
 const point=p=>[40+520*(p[0]-minX)/(maxX-minX),35+310*(p[1]-minY)/(maxY-minY)];
 const [ox,oy]=point(origins[origin]);
 const routes=current.nearby[origin].map(i=>{const[x,y]=point(stations[i]);return `<path d="M${ox},${oy} L${x},${y}" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5 5"/>`;}).join('');
 $('map').innerHTML=`<svg viewBox="0 0 600 390" role="img" aria-label="Authored network: eight stations, 21 origins. Origin ${origin+1} connects to stations ${current.nearby[origin].map(i=>i+1).join(', ')}. Use the station and origin controls below to inspect."><g opacity=".75">${routes}</g>${origins.map((p,i)=>{const[x,y]=point(p);return `<circle cx="${x}" cy="${y}" r="${i===origin?8:4}" fill="${i===origin?'var(--accent)':'var(--muted)'}"/>`;}).join('')}${stations.map((p,i)=>{const[x,y]=point(p);return `<rect x="${x-10}" y="${y-10}" width="20" height="20" fill="${i===station?'var(--accent)':'var(--ink)'}" stroke="var(--paper)" stroke-width="2"/><text x="${x+16}" y="${y+5}">${i+1}</text>`;}).join('')}<text x="40" y="375">${Math.round(maxX-minX)} m × ${Math.round(maxY-minY)} m extent</text></svg>`;
}
function fitMapText(){
 const svg=$('map')?.querySelector('svg');if(!svg)return;const scale=svg.getBoundingClientRect().width/svg.viewBox.baseVal.width;if(scale>0)svg.querySelectorAll('text').forEach(t=>t.style.fontSize=(16/scale)+'px');
}
function render(){
 if(!current)return;map();fitMapText();$('station').value=station;$('origin').value=origin;$('comparison-title').textContent='Station '+(station+1)+' / mean choice';
 const values=Object.keys(methods).map(m=>current.station_probabilities[m][station]);const max=Math.max(...values,.000001);
 $('bars').innerHTML=Object.entries(methods).map(([m,label],i)=>`<div class="method ${m==='literal_score'?'raw':''}"><div class="method-title"><span>${label}</span><span class="method-value">${m==='literal_score'?(100*values[i]).toFixed(5)+' score × 100':pct(values[i])}</span></div><div class="track" aria-hidden="true"><div class="bar" style="width:${values[i]/max*100}%"></div></div></div>`).join('');
 $('origin-values').innerHTML=`<table><caption>Origin ${origin+1}, station ${station+1}. Raw score is not a probability.</caption><thead><tr><th scope="col">Calculation</th><th scope="col">Value × 100</th></tr></thead><tbody>${Object.entries(methods).map(([m,label])=>`<tr><th scope="row">${label}</th><td>${(100*current.origin_station_probabilities[m][origin][station]).toFixed(6)}</td></tr>`).join('')}</tbody></table>`;
 const audit=current.conditional_audit?.find(a=>a.focal_station===station);
 $('audit-note').textContent=audit?'This case is one of the twelve prospectively selected conditional audits. Showing saved local-state rows for station '+(station+1)+'.':'Detailed conditional rows were saved for twelve hash-selected cases only. This case has the full prediction evidence but no detailed conditional audit.';
 $('audit-data').innerHTML=audit?`<details><summary>${audit.states.length} saved local states · stations ${audit.local_stations.map(i=>i+1).join(', ')}</summary><p class="caption" id="audit-caption">State bits follow the listed local-station order. Weight numerators use the case’s common denominator ${current.availability_weight_denominator}. Choice values are conditional on that state.</p><div class="table-scroll"><table aria-labelledby="audit-caption"><thead><tr><th scope="col">State</th><th scope="col">Weight numerator</th><th scope="col">Direct</th><th scope="col">Compatible</th><th scope="col">Conditional</th><th scope="col">Mixture</th></tr></thead><tbody>${audit.states.map(s=>`<tr><th scope="row">${escape(Array.isArray(s.local_state_bits)?s.local_state_bits.join(''):audit.local_stations.map(j=>(Number(s.local_state_bits)>>j)&1).join(''))}</th><td>${s.weight_numerator}</td>${['direct','compatible','conditional','mixture'].map(m=>`<td>${pct(s.station_choice_conditional_on_local_state[m])}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`:'';
 renderStep();
}
function workspace(name){if(name==='census'&&!index)return;stop();document.querySelectorAll('.workspace').forEach(s=>s.hidden=s.id!==name);document.querySelectorAll('[data-workspace]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.workspace===name)));if(name==='census')renderCensus();if(name==='desk')fitMapText();}
function renderCensus(){const query=$('search').value.toLowerCase().trim();const rows=index.cases.filter(r=>(r.id+' '+modelNames[r.model]).toLowerCase().includes(query));$('search-count').textContent=rows.length?`${rows.length} ${rows.length===1?'system matches':'systems match'}. Showing ${Math.min(limit,rows.length)}.`:'No systems match. Clear filters to return to the full census.';$('case-list').innerHTML=rows.slice(0,limit).map(r=>`<button data-case="${r.id}">${r.id}<small>Compatible error ${(100*r.mean_absolute_error.compatible).toFixed(5)} pp${r.audit?' · conditional audit':''}</small></button>`).join('');$('more').hidden=limit>=rows.length;}
function renderStep(){$('step-picture').textContent=['256','Nᵢ','L𝒇','Σ'][step];$('step-copy').textContent=steps[step];}
function stop(){clearInterval(timer);timer=null;document.querySelector('.sequence').classList.remove('running');$('play').textContent='Play explanation';}
function advance(){step=(step+1)%steps.length;renderStep();}
$('station').addEventListener('change',()=>{previous={id:current.id,station,origin};station=Number($('station').value);render();});
$('origin').addEventListener('change',()=>{previous={id:current.id,station,origin};origin=Number($('origin').value);render();});
$('retry').onclick=()=>load(selected.id,{remember:false});
$('open-audit').onclick=()=>load(index.audit_selection[0]);
$('next').onclick=()=>{stop();advance();};$('stop').onclick=stop;
$('play').onclick=()=>{if(timer){stop();return;}if(document.body.classList.contains('motion-off')||matchMedia('(prefers-reduced-motion: reduce)').matches){advance();return;}step=0;renderStep();document.querySelector('.sequence').classList.add('running');$('play').textContent='Pause explanation';timer=setInterval(()=>{if(step===steps.length-1){stop();return;}advance();},2200);};
$('motion').onclick=()=>{stop();const off=document.body.classList.toggle('motion-off');$('motion').setAttribute('aria-pressed',String(off));};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe(document.querySelector('.sequence'));
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',stop);
document.querySelectorAll('[data-workspace]').forEach(b=>b.onclick=()=>workspace(b.dataset.workspace));$('source-link').onclick=()=>workspace('proof');document.addEventListener('click',event=>{if(event.target.closest('a.primary[href="#desk"]'))workspace('desk');});document.querySelector('.skip').onclick=()=>workspace('desk');
document.querySelector('.sequence').addEventListener('focusin',stop);
$('edit-btn').addEventListener('click',stop);
addEventListener('resize',fitMapText);
$('theme').onclick=()=>{const dark=document.body.classList.toggle('dark');$('theme').setAttribute('aria-pressed',String(dark));};
$('search').oninput=()=>{limit=24;renderCensus();};$('more').onclick=()=>{limit+=24;renderCensus();};$('case-list').onclick=event=>{const b=event.target.closest('[data-case]');if(b){workspace('desk');load(b.dataset.case);$('desk').focus();}};
$('save').onclick=()=>{if(!current)return;try{localStorage.setItem(key,JSON.stringify({id:current.id,station,origin,note:$('note').value}));say('Review saved on this device.');}catch{say('This browser could not save the review. Export it instead.');}};
$('clear').onclick=()=>{try{localStorage.removeItem(key);$('note').value='';say('Saved review cleared.');}catch{say('The saved review could not be cleared in this browser.');}};
$('undo').onclick=()=>{if(!previous){say('No earlier view to restore.');return;}const view=previous;previous=null;station=view.station;origin=view.origin;load(view.id,{remember:false});};
$('export').onclick=()=>{if(!current)return;const output={kind:'station-state-review',scope:index.scope,source:index.source,source_version:index.source_version,evidence_sha256:selected.sha256,view:{station,origin},review_note:$('note').value,saved_case:current};const url=URL.createObjectURL(new Blob([JSON.stringify(output,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='station-state-'+current.id+'-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);say('Verified case and separate review note exported.');};
async function start(){
 const request=++startupTicket;index=undefined;current=null;$('evidence').hidden=true;$('retry').hidden=true;say('Loading the saved system…');
 document.querySelector('[data-workspace=census]').disabled=true;
 try{
  const response=await fetch('data/index.json');if(!response.ok)throw Error('HTTP '+response.status);const data=await response.json();
  if(!Array.isArray(data.cases)||data.cases.length!==384||new Set(data.cases.map(c=>c?.id)).size!==384||!data.cases.every(c=>typeof c.id==='string'&&typeof c.path==='string'&&/^[0-9a-f]{64}$/.test(c.sha256))||!data.cases.some(c=>c.id===data.default_case)||!Array.isArray(data.audit_selection))throw Error('Incomplete case index');
  if(request!==startupTicket)return;index=data;controls();document.querySelector('[data-workspace=census]').disabled=false;$('retry').onclick=()=>load(selected.id,{remember:false});
  let saved;try{saved=JSON.parse(localStorage.getItem(key));}catch{}
  if(saved&&index.cases.some(r=>r.id===saved.id)){station=Number.isInteger(saved.station)&&saved.station>=0&&saved.station<8?saved.station:0;origin=Number.isInteger(saved.origin)&&saved.origin>=0&&saved.origin<21?saved.origin:0;$('note').value=String(saved.note||'');await load(saved.id,{remember:false});}else await load(index.default_case,{remember:false});
 }catch(error){if(request!==startupTicket)return;say('The evidence index could not be loaded. '+error.message+'. Retry to load the saved systems.');$('retry').hidden=false;$('retry').onclick=start;}
}
start();
