// the gear in the top bar of the store and support pages: background on/off, particles on/off, dark or light, manage subscription
{
  const GEAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M19.4 15a1.7 1.7 0 0 0 .34 1.87l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.7 1.7 0 0 0-2.88 1.2V21a2 2 0 1 1-4 0v-.1A1.7 1.7 0 0 0 7.1 19.7l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.7 1.7 0 0 0 3.1 14H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.2-2.9l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.7 1.7 0 0 0 10 3.1V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 2.9 1.2l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.7 1.7 0 0 0 20.9 10H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
  const CARD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/></svg>';
  const root = document.documentElement, save = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const pair = (kind, a, b) => `<div class="set-pair" data-set="${kind}">${[a, b].map(([v, label]) => `<button type="button" data-v="${v}" aria-pressed="false">${label}</button>`).join('')}</div>`;
  const wrap = document.createElement('div');
  wrap.className = 'pick set';
  wrap.innerHTML = `
    <button class="pick-btn" type="button" aria-haspopup="true" aria-expanded="false" aria-label="${t('settings')}" title="${t('settings')}">${GEAR}</button>
    <div class="pick-menu">
      <div class="pick-head">${t('settings')}</div>
      <div class="set-row"><span>${t('setBg')}</span>${pair('bg', ['on', t('setOn')], ['off', t('setOff')])}</div>
      <div class="set-row"><span>${t('setFx')}</span>${pair('fx', ['on', t('setOn')], ['off', t('setOff')])}</div>
      <div class="set-row"><span>${t('setMode')}</span>${pair('theme', ['dark', t('setDark')], ['light', t('setLight')])}</div>
      <a class="set-sub" data-link="cancel" target="_blank" rel="noopener">${CARD}<span>${t('cancelSub')}</span></a>
    </div>`;
  const show = () => {
    wrap.querySelectorAll('.set-pair button').forEach(b => {
      const on = root.dataset[b.parentNode.dataset.set] === b.dataset.v;
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', on);
    });
    document.querySelector('meta[name="theme-color"]').content = root.dataset.theme === 'light' ? '#f6f1ec' : '#141414';
  };
  const btn = wrap.querySelector('.pick-btn');
  btn.addEventListener('click', () => {
    const open = !wrap.classList.contains('open');
    closePickers();
    if (open){ wrap.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); }
  });
  wrap.addEventListener('click', e => {
    const b = e.target.closest('.set-pair button'); if (!b) return;
    if (b.parentNode.dataset.set === 'bg'){ storeLook.background(b.dataset.v === 'on'); save('flame-bg', b.dataset.v); }
    else if (b.parentNode.dataset.set === 'fx'){ storeLook.particles(b.dataset.v === 'on'); save('flame-fx', b.dataset.v); }
    else { storeLook.theme(b.dataset.v); save('flame-theme', b.dataset.v); }
    show();
  });
  show();
  document.querySelector('.topbar-in').append(wrap);
}
