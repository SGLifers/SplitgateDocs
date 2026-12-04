(() => {
  document.documentElement.classList.add('js');
  const menu = document.querySelector('.nav-toggle');
  menu.addEventListener('click', () => {
    const open = menu.getAttribute('aria-expanded') !== 'true';
    menu.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('nav-open', open);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') menu.click();
  });
  const toc = document.querySelector('#page-toc');
  for (const heading of document.querySelectorAll('.prose h2[id], .prose h3[id]')) {
    const item = document.createElement('li');
    item.className = heading.tagName === 'H3' ? 'toc-child' : '';
    const link = document.createElement('a');
    link.href = '#' + heading.id;
    link.textContent = heading.textContent;
    item.append(link);
    toc.append(item);
  }
  if (!toc.children.length) document.querySelector('.page-toc').hidden = true;
  for (const table of document.querySelectorAll('.prose table')) {
    const wrapper = document.createElement('div');
    wrapper.className = 'table-scroll';
    wrapper.tabIndex = 0;
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-label', 'Reference table; scroll horizontally for additional columns');
    table.before(wrapper);
    wrapper.append(table);
  }
  const statuses = new Set(['implemented', 'raw_only', 'experimental', 'not_implemented', 'blocked',
    'controlled_verification', 'observed_game_value', 'observed_native_value', 'definition_only']);
  for (const cell of document.querySelectorAll('.prose td')) {
    const value = cell.textContent.trim();
    if (statuses.has(value)) {
      cell.classList.add('status-cell');
      const badge = document.createElement('span');
      badge.className = 'status status-' + value;
      badge.textContent = value.replaceAll('_', ' ');
      badge.title = value;
      cell.replaceChildren(badge);
    }
  }
})();
