
// ── DOM ────────────────────────────────────────────────────
const passwordInput  = document.getElementById('passwordInput');
const toggleBtn      = document.getElementById('toggleBtn');
const eyeIcon        = document.getElementById('eyeIcon');

const meterBlock     = document.getElementById('meterBlock');
const meterFill      = document.getElementById('meterFill');
const strengthBadge  = document.getElementById('strengthBadge');
const crackBadge     = document.getElementById('crackBadge');

const requirements   = document.getElementById('requirements');
const commonWarn     = document.getElementById('commonWarn');
const reuseWarn      = document.getElementById('reuseWarn');
const hashBlock      = document.getElementById('hashBlock');
const hashDisplay    = document.getElementById('hashDisplay');

const tabCard        = document.getElementById('tabCard');
const suggestionsGrid = document.getElementById('suggestionsGrid');
const panelSuggest   = document.getElementById('panelSuggest');
const panelRandom    = document.getElementById('panelRandom');

const generateBtn    = document.getElementById('generateBtn');
const pwLengthInput  = document.getElementById('pwLength');
const lengthVal      = document.getElementById('lengthVal');
const generatedBox   = document.getElementById('generatedBox');
const generatedPw    = document.getElementById('generatedPw');

const REQ_KEYS = ['length','uppercase','lowercase','digit','special'];

// ── Toggle show/hide ───────────────────────────────────────
toggleBtn.addEventListener('click', () => {
  const hide = passwordInput.type === 'password';
  passwordInput.type = hide ? 'text' : 'password';
  eyeIcon.textContent = hide ? '🙈' : '👁️';
});

// ── Debounce ───────────────────────────────────────────────
let timer;
passwordInput.addEventListener('input', () => {
  clearTimeout(timer);
  const pw = passwordInput.value;
  if (!pw) { resetUI(); return; }
  timer = setTimeout(() => analyze(pw), 320);
});

// ── Analyze ────────────────────────────────────────────────
async function analyze(pw) {
  try {
    const res  = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: pw })
    });
    const data = await res.json();
    render(data);
  } catch (e) { console.error(e); }
}

function render(d) {
  // Meter
  meterBlock.style.display = 'block';
  meterFill.style.width      = d.percent + '%';
  const colors = { Weak: '#f87171', Medium: '#fbbf24', Strong: '#00ff88' };
  meterFill.style.background = colors[d.strength] || '#00ff88';
  strengthBadge.textContent  = d.strength;
  strengthBadge.className    = 'strength-badge ' + d.strength.toLowerCase();

  // Crack time
  crackBadge.textContent  = d.crack.label;
  crackBadge.className    = 'crack-badge crack-' + d.crack.level;

  // Requirements
  requirements.style.display = 'block';
  REQ_KEYS.forEach(k => {
    const item = document.getElementById('req-' + k);
    const st   = document.getElementById('st-'  + k);
    if (d.checks[k]) {
      item.classList.add('pass');
      st.textContent = '✓';
    } else {
      item.classList.remove('pass');
      st.textContent = '✗';
    }
  });

  // Alerts
  commonWarn.style.display = d.is_common ? 'block' : 'none';
  reuseWarn.style.display  = d.reused    ? 'block' : 'none';

  // Hash
  hashBlock.style.display  = 'block';
  hashDisplay.textContent  = d.hash;

  // Tab card + suggestions
  tabCard.style.display = 'block';
  if (d.suggestions && d.suggestions.length > 0) {
    suggestionsGrid.innerHTML = d.suggestions.map((s, i) => `
      <div class="suggestion-item" style="animation-delay:${i * 60}ms">
        <span class="suggestion-pw">${escHtml(s)}</span>
        <button class="copy-pill" onclick="copyText('${escAttr(s)}')">📋 Copy</button>
      </div>
    `).join('');
    document.getElementById('tabSuggest').style.display = '';
  } else {
    suggestionsGrid.innerHTML = '<p style="color:var(--green);font-size:14px;text-align:center;padding:16px 0">✅ Your password is already strong!</p>';
  }
}

function resetUI() {
  meterBlock.style.display   = 'none';
  requirements.style.display = 'none';
  hashBlock.style.display    = 'none';
  tabCard.style.display      = 'none';
  commonWarn.style.display   = 'none';
  reuseWarn.style.display    = 'none';
}

// ── Tabs ───────────────────────────────────────────────────
function switchTab(tab) {
  document.getElementById('tabSuggest').classList.toggle('active', tab === 'suggest');
  document.getElementById('tabRandom').classList.toggle('active',  tab === 'random');
  panelSuggest.style.display = tab === 'suggest' ? 'block' : 'none';
  panelRandom.style.display  = tab === 'random'  ? 'block' : 'none';
}

// ── Generator ──────────────────────────────────────────────
pwLengthInput.addEventListener('input', () => {
  lengthVal.textContent = pwLengthInput.value;
});

generateBtn.addEventListener('click', async () => {
  const len = pwLengthInput.value;
  try {
    const res  = await fetch(`/generate?length=${len}`);
    const data = await res.json();
    generatedPw.textContent    = data.password;
    generatedBox.style.display = 'flex';
  } catch (e) { console.error(e); }
});

// ── Copy + Toast ───────────────────────────────────────────
function copyText(text) {
  navigator.clipboard.writeText(text).catch(() => {
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  });
  showToast();
}

function showToast() {
  const t = document.getElementById('toast');
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2200);
}

// ── Helpers ────────────────────────────────────────────────
function escHtml(s) {
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
function escAttr(s) {
  return s.replace(/'/g,"\\'");
}