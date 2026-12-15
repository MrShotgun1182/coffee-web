import {questions, rank} from './match.mjs';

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
  form.hidden = false;
  show(false);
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
    drink.cold ? 'سرد' : 'گرم', drink.milk ? 'با شیر' : 'بدون شیر',
    ...['شیرینی', 'تلخی', 'غلظت', 'شدت قهوه'].map((label, i) =>
      label + ' ' + number(drink.ratings[i]) + ' از ۱۰'),
    {chocolate: 'طعم شکلات', caramel: 'طعم کارامل', plain: 'بدون شکلات و کارامل'}[drink.flavor],
    'کافئین تقریبی ' + drink.caffeine.map(number).join(' تا ') + ' میلی‌گرم',
  ];
  const close = facts.filter((_, i) => answers[i] && fit[i] >= 8);
  const different = facts.filter((_, i) => answers[i] && fit[i] < 8);
  panel.querySelector('.reason').textContent = close.length
    ? 'این ویژگی‌ها به سلیقه‌ات نزدیکن — ' + close.join('، ') : 'این نزدیک‌ترین انتخاب بین نوشیدنی‌های راهنماست.';
  if (different.length) {
    const note = panel.querySelector('.difference');
    note.textContent = 'این موارد با انتخابت تفاوت دارن — ' + different.join('، ');
    note.hidden = false;
  }
  for (const {drink: next} of others.slice(0, 2)) {
    const link = document.createElement('a');
    link.href = next.url;
    link.textContent = next.name;
    panel.querySelector('.alternatives').append(link);
  }
  panel.hidden = false;
}

const form = document.querySelector('.quiz form');
if (form) questionnaire(form);
else result(document.querySelector('.quiz-result'));
