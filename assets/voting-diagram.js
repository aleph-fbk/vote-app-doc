// Selecting a phase or an actor of the voting diagram highlights its messages in
// the drawing and lists them below it. Selecting it again, or Esc, shows all.
// A link can select too: #voting-4 is phase 4, #voting-er the Electoral Roll.
// The messages and the actors are read from the drawing, voting-diagram.svg.
document.addEventListener('DOMContentLoaded', () => {
  const card = document.getElementById('voting-diagram');
  const drawing = card.querySelector('.vote-drawing');
  const about = card.querySelector('.vote-about');
  const hint = about.textContent;
  const table = card.querySelector('.vote-messages');
  const actors = [...card.querySelectorAll('.actor')];
  const buttons = [...card.querySelectorAll('[data-select]'), ...actors];
  const keyOf = button => button.dataset.select ?? button.id.replace('voting-', '');
  const nameOf = actor => card.querySelector(`#voting-${actor} text`).textContent;
  let selected = '';

  // each message with the phase and the actors it belongs to, and its row in the list
  const messages = [...card.querySelectorAll('.message')].map(el => {
    const { from, to, both } = el.dataset;
    const step = el.querySelector('text').textContent;
    const row = table.tBodies[0].insertRow();
    row.className = `phase-${step[0]}`;
    const tag = document.createElement('span');
    tag.className = 'vote-tag';
    tag.textContent = step;
    row.insertCell().append(tag);
    row.insertCell().textContent = from === to ? nameOf(from) : `${nameOf(from)} ${both === undefined ? '→' : '↔'} ${nameOf(to)}`;
    row.insertCell().textContent = el.querySelector('title').textContent;
    return { el, row, keys: ['', step[0], from, to] };
  });

  function select(key) {
    selected = key;
    const involved = new Set();
    messages.forEach(({ el, row, keys }) => {
      const included = keys.includes(key);
      el.classList.toggle('faded', !included);
      row.hidden = !included;
      if (included) keys.forEach(k => involved.add(k));
    });
    actors.forEach(actor => actor.classList.toggle('faded', !involved.has(keyOf(actor))));
    buttons.forEach(button => button.setAttribute('aria-pressed', keyOf(button) === key));

    const actor = actors.find(a => keyOf(a) === key);
    table.hidden = key === '';
    about.hidden = key !== '' && !actor;
    about.textContent = actor ? `${nameOf(key)}. ${actor.querySelector('desc').textContent}` : hint;
  }

  // on a phone the drawing scrolls sideways: bring the highlighted messages into view
  function centre() {
    const boxes = messages.filter(m => m.keys.includes(selected)).map(m => m.el.getBoundingClientRect());
    const middle = (Math.min(...boxes.map(b => b.left)) + Math.max(...boxes.map(b => b.right))) / 2;
    const view = drawing.getBoundingClientRect();
    drawing.scrollLeft += middle - (view.left + view.right) / 2;
  }

  buttons.forEach(button => button.addEventListener('click', () => {
    select(keyOf(button) === selected ? '' : keyOf(button));
    if (!actors.includes(button)) centre();
  }));
  // the actors are drawn, not real buttons, so the keyboard needs help
  actors.forEach(actor => {
    actor.setAttribute('role', 'button');
    actor.setAttribute('tabindex', '0');
    actor.setAttribute('aria-label', `${nameOf(keyOf(actor))}: show its messages`);
    actor.addEventListener('keydown', event => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      actor.dispatchEvent(new MouseEvent('click'));
    });
  });
  card.addEventListener('keydown', event => { if (event.key === 'Escape') select(''); });

  const full = card.querySelector('.vote-full');
  full.hidden = !document.fullscreenEnabled;
  full.addEventListener('click', () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else card.requestFullscreen();
  });

  function followLink() {
    const key = location.hash.replace('#voting-', '');
    if (!buttons.some(button => key && keyOf(button) === key)) return;
    select(key);
    centre();
    card.scrollIntoView();
  }
  window.addEventListener('hashchange', followLink);
  // the same link again does not change the address, so listen for the click too
  document.querySelectorAll('a[href^="#voting-"]').forEach(a => a.addEventListener('click', () => setTimeout(followLink)));
  select('');
  centre();
  followLink();
});
