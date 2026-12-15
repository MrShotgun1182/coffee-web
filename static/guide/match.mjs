// Zero means no preference. The other codes follow the option order.
const levels = ['کم', 'متوسط', 'زیاد'];
export const questions = [
  ['قهوه‌ات رو گرم دوست داری یا سرد؟', ['گرم', 'سرد'], 4],
  ['قهوه رو با شیر می‌خوری؟', ['با شیر', 'بدون شیر'], 3, 'این انتخاب فقط برای طعمه و تضمینی درباره حساسیت غذایی نیست.'],
  ['چقدر شیرینی دوست داری؟', levels, 2],
  ['تلخی قهوه چقدر باشه؟', levels, 2],
  ['چه غلظتی رو ترجیح می‌دی؟', ['سبک', 'متوسط', 'غلیظ'], 1],
  ['طعم خود قهوه چقدر پررنگ باشه؟', levels, 2],
  ['کدوم طعم رو بیشتر دوست داری؟', ['شکلات', 'کارامل', 'بدون این دو طعم'], 3],
  ['چقدر کافئین ترجیح می‌دی؟', ['کمتر', 'بیشتر'], 1,
    'مبنای مقایسه، میانگین بازه تخمینی هر وعده با مرز ۹۰ میلی‌گرمه. مقدار واقعی می‌تونه متفاوت باشه.'],
];

export function rank(drinks, answers) {
  if (answers.length !== questions.length || !answers.some(Boolean) ||
      !questions.every(([, options], i) => Number.isInteger(answers[i]) &&
        answers[i] >= 0 && answers[i] <= options.length)) return [];

  return drinks.map(drink => {
    const categories = [
      drink.cold ? 2 : 1, drink.milk ? 1 : 2,
      ...drink.ratings,
      {chocolate: 1, caramel: 2, plain: 3}[drink.flavor],
      drink.caffeine[0] + drink.caffeine[1] >= 180 ? 2 : 1,
    ];
    const fit = answers.map((choice, i) => {
      if (!choice) return 0;
      if (i >= 2 && i <= 5) return 10 - Math.abs(categories[i] - [0, 2, 5, 8][choice]);
      return categories[i] === choice ? 10 : 0;
    });
    const score = fit.reduce((sum, n, i) => sum + n * questions[i][2], 0);
    return {drink, score, fit};
  }).sort((a, b) => b.score - a.score || b.fit[0] - a.fit[0] || b.fit[1] - a.fit[1]
    || (a.drink.slug < b.drink.slug ? -1 : a.drink.slug > b.drink.slug ? 1 : 0));
}
