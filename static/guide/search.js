(() => {
  const search = document.querySelector('.guide [role="search"]');
  const input = search.querySelector('input');
  const reset = search.querySelector('button');
  const status = search.querySelector('[role="status"]');
  const normalize = value => value.toLowerCase()
    .replace(/ي/g, 'ی').replace(/ك/g, 'ک').replace(/[\s\u200c]/g, '');

  const drinks = Array.from(document.querySelectorAll('.guide .catalog-card'), card => ({
    card,
    terms: [card.querySelector('h2').textContent, card.querySelector('bdi').textContent,
      card.dataset.aliases].map(normalize),
  }));

  function filter() {
    const query = normalize(input.value);
    let count = 0;
    for (const {card, terms} of drinks) {
      card.hidden = !terms.some(term => term.includes(query));
      if (!card.hidden) count++;
    }
    reset.hidden = count > 0;
    status.textContent = !query ? '' : count
      ? count.toLocaleString('fa-IR') + ' قهوه پیدا شد'
      : 'قهوه‌ای پیدا نشد';
  }

  input.addEventListener('input', filter);
  reset.addEventListener('click', () => {
    input.value = '';
    filter();
    input.focus();
  });
  search.hidden = false;
  filter();
})();
