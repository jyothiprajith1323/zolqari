import { test } from 'node:test';
import assert from 'node:assert/strict';
import { simulate } from '../src/lib/simulate.mjs';
import expectations from '../src/data/generated/expectations.json' with { type: 'json' };

test(`browser simulation matches ${expectations.length} canonical Python decisions`, () => {
  for (const { input, expected } of expectations) {
    const { rationale, ...result } = simulate(input);
    assert.deepEqual(result, expected, JSON.stringify(input));
    assert.ok(rationale);
  }
});

test('explicit sensitivity preserves high risk, and the third failed check exhausts the ceiling', () => {
  const result = simulate({ objective: 'Rename the variable', mode: 'balanced', remaining: -1, failures: 3,
    resources: 'free', models: 1, complexity: 'trivial', sensitive: true });
  assert.equal(result.risk, 'high');
  assert.equal(result.action, 'stop');
  assert.equal(result.model, 'current');
});
