import test from 'node:test';
import assert from 'node:assert/strict';
import {rank} from '../../static/guide/match.mjs';

const black = {milk: false, flavor: 'plain', ratings: [1, 5, 2, 6], caffeine: [100, 160]};
const mocha = {milk: true, flavor: 'chocolate', ratings: [8, 3, 6, 4], caffeine: [60, 100]};
const drinks = [
  {...black, cold: true, slug: 'iced-americano'},
  {...black, cold: true, slug: 'cold-brew', ratings: [2, 4, 4, 6]},
  {...mocha, cold: false, slug: 'mocha'},
  {...mocha, cold: true, slug: 'iced-mocha'},
  {...mocha, cold: true, flavor: 'caramel', slug: 'iced-caramel'},
];
const top = (answers, records = drinks) =>
  rank(records, answers).slice(0, 3).map(entry => entry.drink.slug);

test('ties break by slug independently of input order', () => {
  const answers = [2, 2, 0, 0, 0, 0, 0, 0];
  const result = top(answers);
  assert.deepEqual(result.slice(0, 2), ['cold-brew', 'iced-americano']);
  assert.deepEqual(result, top(answers, [...drinks].reverse()));
  assert.equal(new Set(result).size, 3);
});

test('rejects incomplete, invalid or entirely neutral choices', () => {
  for (const answers of [[], [1], Array(8).fill(0), Array(8).fill(3), Array(8).fill(1.5)]) {
    assert.deepEqual(top(answers), []);
  }
});

test('temperature, sweetness, milk and flavor control the match', () => {
  assert.equal(top([1, 1, 3, 1, 2, 2, 1, 1])[0], 'mocha');
  assert.equal(top([2, 1, 3, 1, 2, 2, 1, 1])[0], 'iced-mocha');
  assert.equal(top([2, 1, 3, 1, 2, 2, 2, 1])[0], 'iced-caramel');
  assert.equal(top([2, 2, 1, 2, 1, 2, 3, 2])[0], 'iced-americano');
});

test('ten-point partial matches and neutral answers', () => {
  const [entry] = rank([drinks[0]], [0, 0, 1, 0, 0, 0, 0, 0]);
  assert.equal(entry.score, 18);
  assert.equal(entry.fit[2], 9);
});
