import policy from '../data/generated/policy.json' with { type: 'json' };

/** Curated examples. Deep links may carry only these ids, never user text. */
export const examples = [
  { id: 'typo', label: 'A typo', text: 'Fix a typo in an error message' },
  { id: 'failing-test', label: 'A failing test', text: 'Fix the failing unit test for date parsing' },
  { id: 'concurrency', label: 'A concurrency issue', text: 'Investigate a concurrency bug in the job queue worker' },
];

/** Fixed inputs for the homepage card: no usage figure, the default empty model registry, free slots. */
export const defaults = { mode: 'auto', remaining: -1, resources: 'free', models: 0, complexity: 'auto' };

const categoryLabels = {
  trivial: 'Trivial change', routine: 'Routine change', moderate: 'Moderate change', complex: 'Complex change',
  architecture: 'Architecture', security: 'Security', debugging: 'Debugging', verification: 'Verification',
};
const effortLabels = { none: 'None', minimal: 'Minimal', low: 'Low', medium: 'Medium', high: 'High', xhigh: 'Extra high', max: 'Maximum', ultra: 'Ultra' };
const riskLabels = { low: 'Low', medium: 'Medium', high: 'High' };
const patterns = Object.entries(policy.patterns).map(([kind, pattern]) => ({ kind, rule: new RegExp(pattern, 'i') }));
const components = new RegExp(policy.components, 'gi');
const ambiguous = new RegExp(policy.ambiguous, 'i');

/** @param {{task:string, consequential:boolean, repeated:boolean, mode?:string, remaining?:number}} state */
export function toInput(state) {
  return {
    ...defaults,
    mode: state.mode ?? defaults.mode,
    remaining: state.remaining ?? defaults.remaining,
    objective: state.task,
    failures: state.repeated ? 1 : 0,
    sensitive: state.consequential,
  };
}

/** @param {string} action @param {boolean} unclear */
function nextStep(action, unclear) {
  if (action === 'escalate') return 'Escalate once: run one bounded diagnosis before retrying';
  if (action === 'checkpoint') return 'Checkpoint: record the state and pause nonessential work';
  if (action === 'stop') return unclear ? 'Stop: clarify the requirements before changing code' : 'Stop: the escalation limit is reached';
  return 'Start with the suggested effort';
}

/**
 * Plain-English view of one simulate() result. Every sentence restates a decision the shipped policy made.
 * @param {ReturnType<typeof toInput>} input
 * @param {{category:string, effort:string, action:string, risk:string, verification:string}} route
 */
export function describe(input, route) {
  const text = input.objective;
  const hit = patterns.map(({ kind, rule }) => ({ kind, match: rule.exec(text) })).find(({ match }) => match);
  const unclear = ambiguous.test(text);
  const parts = new Set((text.match(components) ?? []).map((part) => part.toLowerCase()));
  const label = categoryLabels[/** @type {keyof typeof categoryLabels} */ (route.category)] ?? route.category;
  let why;
  if (input.sensitive) why = 'You marked it consequential, so the policy treats it as security work.';
  else if (hit && hit.kind === route.category) why = `“${hit.match?.[0]}” matches the policy’s ${route.category} keywords.`;
  else if (!hit && route.category === 'routine') why = 'No category keywords matched, so the policy treats it as routine work.';
  else why = `The policy classifies this exact sample task as ${route.category}.`;
  if (route.risk === 'high') why += ' Security, debugging, architecture and complex work are high risk.';
  else if (route.risk === 'medium' && unclear) why += ' The wording signals unclear requirements.';
  else if (route.risk === 'medium' && parts.size > 1) why += ` It spans ${parts.size} components (${[...parts].join(', ')}), which raises complexity.`;
  else if (route.risk === 'medium') why += ' Its category makes it moderate complexity, so risk is medium.';
  else why += ' The change is contained, so risk is low.';
  if (route.action === 'escalate') why += ' The same failure survived a correction, so the policy allows one bounded escalation.';
  if (route.action === 'stop' && unclear) why += ' Clarify the requirements before changing code.';
  if (route.action === 'checkpoint') why += ' At this simulated usage level the policy records state and pauses nonessential work.';
  return {
    category: label,
    risk: riskLabels[/** @type {keyof typeof riskLabels} */ (route.risk)] ?? route.risk,
    effort: effortLabels[/** @type {keyof typeof effortLabels} */ (route.effort)] ?? route.effort,
    check: route.verification,
    next: nextStep(route.action, unclear),
    reason: why,
  };
}

export const fieldNames = { category: 'Category', risk: 'Risk', effort: 'Suggested effort', check: 'First check', next: 'Next step' };

/**
 * Explain what a toggle changed.
 * @param {'consequential'|'repeated'} cause
 * @param {boolean} on
 * @param {ReturnType<typeof describe>} before
 * @param {ReturnType<typeof describe>} after
 */
export function explainChange(cause, on, before, after) {
  const changed = /** @type {(keyof typeof fieldNames)[]} */ (Object.keys(fieldNames)).filter((key) => before[key] !== after[key]);
  let because;
  if (cause === 'consequential') {
    because = on
      ? 'Marking the task consequential makes it security work, which the policy rates high risk with a trust-boundary check.'
      : 'Without the consequential mark, the policy classifies the task from its wording again.';
  } else {
    because = on
      ? `The same failure survived a correction, so the policy escalates once for a bounded diagnosis (at most ${policy.maxEscalations} escalations).`
      : 'With no repeated failure, the policy returns to the initial suggestion.';
  }
  const summary = changed.map((key) => ['check', 'next'].includes(key)
    ? fieldNames[key].toLowerCase()
    : `${fieldNames[key].toLowerCase()} ${before[key].toLowerCase()} → ${after[key].toLowerCase()}`);
  return {
    changed,
    text: changed.length ? `${because} Changed: ${summary.join('; ')}.` : `${because} No decision field changed for this task.`,
  };
}

/** @param {string} task @param {ReturnType<typeof describe>} view */
export function planText(task, view) {
  return [
    `Zolqari plan (local simulation of policy v${policy.version}; advisory only, no model was called)`,
    `Task: ${task}`,
    `Category: ${view.category}`,
    `Risk: ${view.risk}`,
    `Suggested effort: ${view.effort}`,
    `First check: ${view.check}`,
    `Next step: ${view.next}`,
    `Why: ${view.reason}`,
  ].join('\n');
}


/** Map an effort label to a 0-4 meter level (decorative; the text label stays the source of truth). */
export function effortLevel(label) {
  const levels = { None: 0, Minimal: 1, Low: 1, Medium: 2, High: 3, 'Extra high': 4, Maximum: 4, Ultra: 4 };
  return levels[label] ?? 0;
}
