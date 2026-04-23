// ── QUIZMASTER PRO — MAIN JS ──

// ── SIDEBAR TOGGLE (MOBILE) ──
const sidebar = document.getElementById('sidebar');
const menuBtn = document.getElementById('menuBtn');
if (menuBtn && sidebar) {
  menuBtn.addEventListener('click', () => sidebar.classList.toggle('open'));
  document.addEventListener('click', e => {
    if (!sidebar.contains(e.target) && !menuBtn.contains(e.target))
      sidebar.classList.remove('open');
  });
}

// ── AUTO-DISMISS ALERTS ──
document.querySelectorAll('.alert[data-auto-dismiss]').forEach(alert => {
  setTimeout(() => {
    alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    alert.style.opacity = '0';
    alert.style.transform = 'translateY(-8px)';
    setTimeout(() => alert.remove(), 400);
  }, 4000);
});

// ── QUIZ TIMER ──
function initTimer(seconds) {
  const display = document.getElementById('timerDisplay');
  const progressBar = document.getElementById('timerProgress');
  const form = document.getElementById('quizForm');
  if (!display) return;

  const total = seconds;
  let remaining = seconds;

  const startTime = Math.floor(Date.now() / 1000);
  document.getElementById('startTimeInput').value = startTime;

  function tick() {
    const m = Math.floor(remaining / 60).toString().padStart(2, '0');
    const s = (remaining % 60).toString().padStart(2, '0');
    display.textContent = `${m}:${s}`;

    const pct = (remaining / total) * 100;
    if (progressBar) progressBar.style.width = pct + '%';

    display.classList.remove('warning', 'danger');
    if (remaining <= 60) display.classList.add('danger');
    else if (remaining <= total * 0.25) display.classList.add('warning');

    if (remaining <= 0) {
      display.textContent = '00:00';
      showAutoSubmitNotice();
      if (form) form.submit();
      return;
    }
    remaining--;
    setTimeout(tick, 1000);
  }
  tick();
}

function showAutoSubmitNotice() {
  const notice = document.createElement('div');
  notice.className = 'alert alert-warning';
  notice.innerHTML = '⏱ Time\'s up! Auto-submitting your quiz...';
  notice.style.cssText = 'position:fixed;top:20px;left:50%;transform:translateX(-50%);z-index:9999;min-width:320px;text-align:center;';
  document.body.appendChild(notice);
}

// ── OPTION SELECTION ──
document.querySelectorAll('.option-label').forEach(label => {
  label.addEventListener('click', () => {
    const name = label.querySelector('input[type=radio]')?.name;
    if (!name) return;
    document.querySelectorAll(`input[name="${name}"]`).forEach(r => {
      r.closest('.option-label')?.classList.remove('selected');
    });
    label.classList.add('selected');
    label.querySelector('input[type=radio]').checked = true;
    // Update progress
    updateQuizProgress();
  });
});

function updateQuizProgress() {
  const totalQ = document.querySelectorAll('.question-card').length;
  const answered = new Set();
  document.querySelectorAll('input[type="radio"]:checked').forEach(r => answered.add(r.name));
  const count = answered.size;
  const fill = document.getElementById('progressFill');
  const label = document.getElementById('progressLabel');
  if (fill) fill.style.width = ((count / totalQ) * 100) + '%';
  if (label) label.textContent = `${count} / ${totalQ} answered`;
}

// ── SCORE RING ANIMATION ──
function animateScoreRing(percentage) {
  const circle = document.getElementById('scoreCircle');
  if (!circle) return;
  const r = circle.r.baseVal.value;
  const circumference = 2 * Math.PI * r;
  circle.style.strokeDasharray = circumference;
  circle.style.strokeDashoffset = circumference;

  // Color based on percentage
  if (percentage >= 70) circle.style.stroke = '#34d399';
  else if (percentage >= 40) circle.style.stroke = '#f5c842';
  else circle.style.stroke = '#f87171';

  setTimeout(() => {
    const offset = circumference - (percentage / 100) * circumference;
    circle.style.strokeDashoffset = offset;
  }, 300);
}

// ── CONFIRM DELETE ──
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', e => {
    if (!confirm(el.dataset.confirm || 'Are you sure?')) e.preventDefault();
  });
});

// ── SEARCH FILTER ──
const searchInput = document.getElementById('quizSearch');
if (searchInput) {
  searchInput.addEventListener('input', () => {
    const q = searchInput.value.toLowerCase();
    document.querySelectorAll('.quiz-card').forEach(card => {
      const text = card.textContent.toLowerCase();
      card.closest('[data-searchable]').style.display = text.includes(q) ? '' : 'none';
    });
  });
}

// ── INIT ──
document.addEventListener('DOMContentLoaded', () => {
  // Mark active nav
  const path = window.location.pathname;
  document.querySelectorAll('.nav-item').forEach(item => {
    if (item.getAttribute('href') === path) item.classList.add('active');
  });
});
