const socket = io();

function riskBadge(risk){
  const map = {high:'badge-risk-high', medium:'badge-risk-medium', low:'badge-risk-low'};
  return `<span class="badge ${map[risk]||'bg-secondary'}">${risk}</span>`;
}

socket.on('status', msg => console.log('Status:', msg));

socket.on('inference', msg => {
  // generic inference event from app.py (objects)
});

socket.on('detection', payload => {
  addLiveAlert(payload);
  playAlertSound();
});

function addLiveAlert(p){
  const container = document.getElementById('live-alerts');
  if(!container) return;
  const div = document.createElement('div');
  div.className = 'col-md-3';
  div.innerHTML = `<div class="card alert-popup border-${p.risk==='high'?'danger':(p.risk==='medium'?'warning':'success')}">
    <div class="card-body p-2">
      <h6 class="card-title mb-1">${p.event} ${riskBadge(p.risk)}</h6>
      <small class="text-muted">Score: ${p.score.toFixed(2)}</small>
    </div>
  </div>`;
  container.prepend(div);
  setTimeout(()=> div.remove(), 15000);
}

function playAlertSound(){
  const audio = new Audio('/static/assets/alert_sound.mp3');
  audio.play().catch(()=>{});
}

// Camera grid demo placeholder (since cameras stored server-side in memory)
window.addEventListener('DOMContentLoaded', () => {
  const grid = document.getElementById('camera-grid');
  if(grid){
    // Could fetch camera list via API; placeholder creates example boxes
  }
});
