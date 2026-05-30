document.addEventListener('DOMContentLoaded', function(){
  function showToast(message, timeout=2500){
    const t = document.getElementById('toast');
    if(!t) return;
    t.textContent = message;
    t.classList.add('visible');
    clearTimeout(t._hide);
    t._hide = setTimeout(()=>{ t.classList.remove('visible'); }, timeout);
  }

  const questId = parseInt((document.querySelector('.chapter-badge')?.textContent.match(/\d+/) || ['0'])[0], 10);

  // map cards are decorative waypoints only; they no longer autofill queries
  document.querySelectorAll('.map-card').forEach(function(step){
    step.addEventListener('click', function(){
      step.classList.add('pulsing');
      setTimeout(()=> step.classList.remove('pulsing'), 600);
    });
    step.addEventListener('keydown', function(e){ if(e.key==='Enter' || e.key===' ') step.click(); });
  });

  // artifact clicks
  document.querySelectorAll('.artifact-card').forEach(function(card){
    card.addEventListener('click', function(){
      const title = card.querySelector('h3')?.textContent || 'Artifact';
      showToast(title + ' — Inspect closer in the Codex.');
    });
  });

  // image error fallback for artifact images
  document.querySelectorAll('img.artifact-icon').forEach(function(img){
    img.addEventListener('error', function(){
      try {
        const name = img.getAttribute('alt') || 'Artifact';
        const placeholder = document.createElement('div');
        placeholder.className = 'artifact-icon placeholder';
        placeholder.textContent = name;
        img.replaceWith(placeholder);
      } catch (e) { /* noop */ }
    });
  });

  // Live query runner (AJAX)
  const runBtn = document.getElementById('run_live');
  const sqlTextarea = document.getElementById('sql_query');
  const submitHidden = document.getElementById('submit_sql_hidden');
  const liveContainer = document.getElementById('live-result-container');

  if(runBtn && sqlTextarea){
    runBtn.addEventListener('click', async function(e){
      e.preventDefault();
      const sql = sqlTextarea.value.trim();
      if(!sql){ showToast('Enter a SQL query first.',1500); return; }
      runBtn.disabled = true;
      runBtn.textContent = 'Running...';
      try{
        const res = await fetch('/api/run', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sql})});
        const data = await res.json();
        liveContainer.innerHTML = '';
        if(!res.ok){
          const err = document.createElement('div'); err.className='flash danger'; err.textContent = data.error || 'Error running query'; liveContainer.appendChild(err);
          showToast('Query error.');
        } else {
          const info = document.createElement('div'); info.className='query-info'; info.textContent = `Rows: ${data.count}`;
          liveContainer.appendChild(info);
          if(data.columns && data.columns.length){
            const table = document.createElement('table'); table.className='result-table';
            const thead = document.createElement('thead'); const tr = document.createElement('tr');
            data.columns.forEach(c=>{ const th=document.createElement('th'); th.textContent=c; tr.appendChild(th); }); thead.appendChild(tr); table.appendChild(thead);
            const tbody = document.createElement('tbody');
            data.rows.forEach(r=>{ const row = document.createElement('tr'); r.forEach(v=>{ const td=document.createElement('td'); td.textContent = v; row.appendChild(td); }); tbody.appendChild(row); });
            table.appendChild(tbody);
            liveContainer.appendChild(table);
          } else {
            const note = document.createElement('div'); note.className='no-result'; note.textContent='Query executed — no columns to display.'; liveContainer.appendChild(note);
          }
          showToast('Query executed.');
        }
      }catch(err){
        liveContainer.innerHTML = '<div class="flash danger">Network error running query.</div>';
        showToast('Network error.');
      }finally{ runBtn.disabled=false; runBtn.textContent='Run Live'; }
    });
  }

  // copy to submit hidden input when submitting form
  const submitForm = document.querySelector('form[action="/submit"]');
  if(submitForm && submitHidden && sqlTextarea){
    submitForm.addEventListener('submit', function(){ submitHidden.value = sqlTextarea.value; });
  }

  const skipForm = document.querySelector('form[action="/skip"]');
  if(skipForm){
    const cost = skipForm.dataset.skipCost || 'the required';
    skipForm.addEventListener('submit', function(e){
      if(!confirm(`Pay ${cost} Valor and skip this quest?`)){
        e.preventDefault();
      }
    });
  }

  // Hint purchase handler
  const hintBtn = document.getElementById('get-hint');
  const hintList = document.getElementById('hint-list');
  if(hintBtn){
    hintBtn.addEventListener('click', async function(e){
      e.preventDefault();
      hintBtn.disabled = true; hintBtn.textContent = 'Buying...';
      try{
        const res = await fetch('/hint', {method:'POST'});
        const data = await res.json();
        if(!res.ok){
          showToast(data.error || 'Cannot buy hint.');
          hintBtn.disabled = false; hintBtn.textContent = `Buy Hint`;
        } else {
          const p = document.createElement('div'); p.className='hint-item'; p.textContent = data.hint; hintList.appendChild(p);
          // update valor display
          const valorSpan = document.querySelector('.status-panel span strong');
          if(valorSpan) valorSpan.textContent = data.points;
          showToast('Hint purchased.');
          hintBtn.disabled = false; hintBtn.textContent = `Buy Hint`;
        }
      }catch(err){
        showToast('Network error buying hint.'); hintBtn.disabled = false; hintBtn.textContent = `Buy Hint`;
      }
    });
  }
});
