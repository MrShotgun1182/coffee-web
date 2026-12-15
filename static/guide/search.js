(() => {
  const search = document.querySelector('.guide [role="search"]');
  const input = search.querySelector('input');
  const temperature = search.querySelector('[name="temperature"]');
  const milk = search.querySelector('[name="milk"]');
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
      card.hidden = !terms.some(term => term.includes(query))
        || (temperature.value !== '' && temperature.value !== card.dataset.temperature)
        || (milk.value !== '' && milk.value !== card.dataset.milk);
      if (!card.hidden) count++;
    }
    reset.hidden = !(query || temperature.value || milk.value);
    status.textContent = reset.hidden ? '' : count
      ? count.toLocaleString('fa-IR') + ' قهوه پیدا شد'
      : 'قهوه‌ای پیدا نشد';
  }

  search.addEventListener('change', filter);
  input.addEventListener('input', filter);
  reset.addEventListener('click', () => {
    input.value = temperature.value = milk.value = '';
    filter();
    input.focus();
  });
  search.hidden = false;
  filter();
})();
document.getElementById('quiz-link').hidden = false;
