import {questions, rank} from './match.js';

const drinks = JSON.parse(document.getElementById('quiz-drinks').textContent);
const number = n => n.toLocaleString('fa-IR');

function questionnaire(form) {
  const answers = Array(questions.length).fill(null);
  let index = 0;
  const previous = form.querySelector('#previous');
  const message = form.querySelector('[role=alert]');
  const options = form.querySelector('#options');
  const legend = form.querySelector('legend');
  const progress = form.querySelector('progress');
  progress.max = questions.length;

  function show(focus = true) {
    const [title, choices, , hint] = questions[index];
    form.querySelector('#counter').textContent = 'سؤال ' + number(index + 1) + ' از ' + number(questions.length);
    progress.value = index + 1;
    legend.textContent = title;
    form.querySelector('#hint').textContent = hint || '';
    message.textContent = '';
    previous.disabled = !index;
    form.querySelector('[type=submit]').textContent = index === questions.length - 1
      ? 'دیدن پیشنهاد من' : 'سؤال بعدی';
    options.replaceChildren();
    [...choices, 'فرقی نداره'].forEach((text, position) => {
      const code = (position + 1) % (choices.length + 1);
      const label = document.createElement('label');
      const radio = document.createElement('input');
      radio.type = 'radio';
      radio.name = 'choice';
      radio.checked = answers[index] === code;
      radio.addEventListener('change', () => {
        answers[index] = code;
        message.textContent = '';
      });
      label.append(radio, text);
      options.append(label);
    });
    if (focus) legend.focus();
  }

  previous.onclick = () => { index--; show(); };
  form.querySelector('#restart').onclick = () => {
    answers.fill(null);
    index = 0;
    show();
  };
  form.onsubmit = event => {
    event.preventDefault();
    if (answers[index] === null) {
      message.textContent = 'یک گزینه یا «فرقی نداره» رو انتخاب کن.';
      options.querySelector('input').focus();
    } else if (index < questions.length - 1) {
      index++;
      show();
    } else {
      const [winner] = rank(drinks, answers);
      if (!winner) {
        message.textContent = 'حداقل یک سلیقه رو مشخص کن یا به راهنمای قهوه‌ها برگرد.';
        return;
      }
      location.assign(winner.drink.url + '#taste=' + answers.join(''));
    }
  };
  show(false);
  form.hidden = false;
  document.getElementById("quiz-loading").hidden = true;
}

function comparison(drink, next) {
  const differences = [];
  if (next.cold !== drink.cold) differences.push(next.cold ? 'سرد' : 'گرم');
  if (next.milk !== drink.milk) differences.push(next.milk ? 'با شیر' : 'بدون شیر');
  else if (next.milkLevel !== drink.milkLevel) {
    differences.push(next.milkLevel < drink.milkLevel ? 'شیر کمتر' : 'شیر بیشتر');
  }
  if (next.slug === 'cappuccino' && drink.slug === 'flat-white') differences.push('کف بیشتر');
  const descriptions = [
    ['شیرینی کمتر', 'شیرین‌تر'], ['تلخی کمتر', 'تلخ‌تر'],
    ['بافت سبک‌تر', 'بافت غلیظ‌تر'], ['طعم ملایم‌تر', 'طعم قوی‌تر'],
  ];
  for (const i of [3, 0, 1, 2]) {
    const delta = next.ratings[i] - drink.ratings[i];
    if (delta) differences.push(descriptions[i][Number(delta > 0)]);
  }
  return differences.slice(0, 2).join('، ') || next.caption;
}

function result(panel) {
  if (!location.hash.startsWith('#taste=')) return;
  const codes = location.hash.slice(7);
  history.replaceState(null, '', location.pathname + location.search);
  if (!/^[0-3]{8}$/.test(codes)) return;
  const answers = Array.from(codes, Number);
  const [winner, ...others] = rank(drinks, answers);
  if (!winner || winner.drink.slug !== panel.dataset.slug) return;

  const {drink, fit} = winner;
  const facts = [
    drink.cold ? 'نوشیدنی خنک' : 'نوشیدنی گرم', drink.milk ? 'قهوه با شیر' : 'قهوه بدون شیر',
    ['شیرینی کم', 'شیرینی متعادل', 'طعم شیرین'][answers[2] - 1],
    ['تلخی کم', 'تلخی متعادل', 'تلخی زیاد'][answers[3] - 1],
    ['بافت سبک', 'بافت متعادل', 'بافت غلیظ'][answers[4] - 1],
    ['طعم ملایم قهوه', 'طعم متعادل قهوه', 'طعم پررنگ قهوه'][answers[5] - 1],
    {chocolate: 'طعم شکلات', caramel: 'عطر کارامل', plain: 'قهوه بدون شکلات و کارامل'}[drink.flavor],
    answers[7] === 1 ? 'کافئین کمتر' : 'کافئین بیشتر',
  ];
  const close = [6, 5, 1, 0, 2, 3, 4, 7].filter(i => fit[i] >= 8);
  const reason = panel.querySelector('.reason');
  if (close.includes(5) && close.includes(1) && drink.milk && answers[5] === 3) {
    reason.textContent = 'طعم قهوه رو پررنگ دوست داری و شیر هم می‌پسندی.';
  } else if (close.length) {
    const preferred = close.filter(i => i !== 6 || drink.flavor !== 'plain');
    reason.textContent = (preferred.length ? preferred : close).slice(0, 2)
      .map(i => facts[i]).join(' و ') + ' رو دوست داری.';
  }
  const different = [];
  if (answers[0] && !fit[0]) different.push(drink.cold ? 'سرده' : 'گرمه');
  if (answers[1] && !fit[1]) different.push(drink.milk ? 'شیر داره' : 'بدون شیره');
  if (answers[7] && !fit[7]) different.push('کافئینش با ترجیحت فرق داره');
  if (different.length) {
    const note = panel.querySelector('.difference');
    note.textContent = 'فقط در نظر داشته باش که این نوشیدنی ' + different.join(' و ') + '.';
    note.hidden = false;
  }

  const article = panel.closest('article');
  const options = article.querySelector('.result-options');
  const captions = new Set();
  for (const {drink: next} of others.slice(0, 2)) {
    const card = options.querySelector('template').content.cloneNode(true);
    card.querySelector('a').href = next.url;
    card.querySelector('img').src = next.photo;
    card.querySelector('b').textContent = next.name;
    const comparisonText = comparison(drink, next);
    const caption = captions.has(comparisonText) ? next.caption : comparisonText;
    captions.add(caption);
    card.querySelector('small').textContent = caption;
    options.querySelector('.alternatives').append(card);
  }
  article.querySelector('.intro').hidden = true;
  article.querySelector('.result-label').hidden = false;
  options.after(article.querySelector('.profile-taste'));
  article.classList.add('matched');
  document.querySelector('.regular-related').hidden = true;
  options.hidden = panel.hidden = false;
}

const form = document.querySelector('.quiz form');
if (form) questionnaire(form);
else result(document.querySelector('.quiz-result'));
