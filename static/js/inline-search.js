document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('site-inline-search-input');
  if (!input || !window.hextraSearch) return;
  const root = input.closest('.site-inline-search');
  const panel = root.querySelector('.site-inline-search-panel');
  const results = root.querySelector('[role="listbox"]');
  const status = root.querySelector('[role="status"]');
  let request = 0;
  let active = -1;

  function setActive(index) {
    const options = [...results.querySelectorAll('[role="option"]')];
    active = index !== null && options.length ? (index + options.length) % options.length : -1;
    options.forEach((option, i) => option.setAttribute('aria-selected', String(i === active)));
    if (active < 0) input.removeAttribute('aria-activedescendant');
    else {
      input.setAttribute('aria-activedescendant', options[active].id);
      options[active].scrollIntoView({ block: 'nearest' });
    }
  }

  function closeResults() {
    ++request; // An in-flight search must not reopen a dismissed panel.
    panel.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    setActive(null);
  }

  function showMessage(message, hasResults = false) {
    panel.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    status.textContent = message;
    status.classList.toggle('site-sr', hasResults);
  }

  async function search() {
    const query = input.value.trim();
    if (!query) {
      results.replaceChildren();
      closeResults();
      return;
    }
    const current = ++request;
    results.replaceChildren();
    setActive(null);
    showMessage('Searching…');
    try {
      const items = (await window.hextraSearch.search(query)).slice(0, 8);
      if (current !== request) return;
      items.forEach((item, index) => {
        const li = document.createElement('li');
        li.setAttribute('role', 'presentation');
        const link = document.createElement('a');
        link.href = item.route;
        link.id = `site-search-result-${index}`;
        link.setAttribute('role', 'option');
        link.setAttribute('aria-selected', 'false');
        link.tabIndex = -1;
        link.textContent = item.title;
        li.append(link);
        results.append(li);
      });
      showMessage(items.length ? `${items.length} results` : 'No documentation found.', items.length > 0);
    } catch (error) {
      console.warn('[inline-search]', error);
      if (current === request) showMessage('Search unavailable. Please try again.');
    }
  }

  input.addEventListener('input', search);
  input.addEventListener('focus', () => { if (input.value.trim()) search(); });
  input.addEventListener('keydown', async event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeResults();
    } else if (event.key === 'Tab') {
      closeResults();
    } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      if (panel.hidden) await search();
      if (!panel.hidden) setActive(active < 0 ? (event.key === 'ArrowDown' ? 0 : -1) : active + (event.key === 'ArrowDown' ? 1 : -1));
    } else if (!panel.hidden && (event.key === 'Home' || event.key === 'End') && active >= 0) {
      event.preventDefault();
      setActive(event.key === 'Home' ? 0 : -1);
    } else if (!panel.hidden && event.key === 'Enter') {
      const option = results.querySelector('[aria-selected="true"]') || results.querySelector('a');
      if (option) { event.preventDefault(); option.click(); }
    }
  });
  document.addEventListener('click', event => {
    if (!root.contains(event.target)) closeResults();
  });
  root.addEventListener('focusout', event => {
    if (!root.contains(event.relatedTarget)) closeResults();
  });
});
