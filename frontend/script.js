const tasksLocal = [];

function el(id){return document.getElementById(id)}

el('task-form').addEventListener('submit', e =>{
  e.preventDefault();
  const t = {
    id: Date.now()%100000,
    title: el('title').value,
    due_date: el('due_date').value || null,
    estimated_hours: el('estimated_hours').value ? parseFloat(el('estimated_hours').value) : null,
    importance: el('importance').value ? parseInt(el('importance').value) : null,
    dependencies: el('dependencies').value ? el('dependencies').value.split(',').map(x=>parseInt(x.trim())).filter(Boolean):[]
  };
  tasksLocal.push(t);
  el('task-form').reset();
  renderLocalTasks();
});

function renderLocalTasks(){
  const r = el('results');
  r.innerHTML = '<h4>Pending input tasks</h4>' + tasksLocal.map(t=>`<div class="task small">ID: ${t.id} — ${t.title} — Due: ${t.due_date||'—'}</div>`).join('');
}

el('analyze').addEventListener('click', async ()=>{
  const jsonText = el('json-input').value.trim();
  let payloadTasks = tasksLocal.slice();
  if(jsonText){
    try{payloadTasks = payloadTasks.concat(JSON.parse(jsonText));}
    catch(e){alert('Invalid JSON');return}
  }
  if(payloadTasks.length===0){alert('Add tasks or paste JSON');return}
  const strategy = el('strategy').value;
  try{
    const resp = await fetch('/api/tasks/analyze/',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({tasks: payloadTasks, strategy})
    });
    if(!resp.ok){const d=await resp.json(); alert('Error: '+(d.error || JSON.stringify(d)));return}
    const data = await resp.json();
    showResults(data.tasks);
  }catch(err){alert('Network error - make sure backend is running at same origin');}
});

function showResults(list){
  const r = el('results');
  r.innerHTML = list.map(t=>{
    const level = t.score>0.65 ? 'high' : (t.score>0.4? 'medium': 'low');
    return `<div class="task ${level}">
      <strong>${t.title}</strong> <span class="small">(Score: ${t.score})</span>
      <div class="small">${t.explanation}</div>
      <div class="small">Details: due:${t.raw.get('due_date')||t.raw.get('due')||'—'} | est:${t.raw.get('estimated_hours')||'—'} | importance:${t.raw.get('importance')||5}</div>
    </div>`
  }).join('');
}
