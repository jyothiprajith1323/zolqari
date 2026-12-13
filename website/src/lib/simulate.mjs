import policy from '../data/generated/policy.json' with { type: 'json' };

const patterns = Object.entries(policy.patterns).map(([kind, pattern]) => ({ kind, rule: new RegExp(pattern, 'i') }));
const components = new RegExp(policy.components, 'gi');
const ambiguous = new RegExp(policy.ambiguous, 'i');
const high = new Set(['architecture', 'security', 'debugging', 'complex']);
const baseScores = { trivial: 0, routine: 1, moderate: 2, verification: 2 };
const effortRank = (effort) => policy.efforts.indexOf(effort);
const stronger = (first, second) => effortRank(first) >= effortRank(second) ? first : second;

/**
 * Browsable policy simulation. Task evidence and configured model tiers are synthetic.
 * @param {{objective:string, mode:string, remaining:number, failures:number, resources:string,
 *          models:number, complexity:string, sensitive:boolean}} input
 */
export function simulate(input) {
  const { objective, mode, remaining, failures, resources, models, complexity, sensitive } = input;
  const signals = patterns.filter(({ rule }) => rule.test(objective)).map(({ kind }) => kind);
  let category = signals[0] ?? 'routine';
  if (sensitive) category = 'security';
  else if (complexity !== 'auto') category = complexity;
  else if (objective === policy.presets[1]) category = 'trivial';
  else if (objective === policy.presets[4]) category = 'complex';

  const componentCount = new Set((objective.match(components) ?? []).map((part) => part.toLowerCase())).size;
  const score = (baseScores[/** @type {keyof typeof baseScores} */ (category)] ?? 4)
    + Math.max(0, componentCount - 1) + Number(objective.length > 2000);
  const highRisk = [category, ...signals].some((item) => high.has(item));
  const level = highRisk || score >= policy.thresholds.complex ? 'complex'
    : score >= policy.thresholds.moderate ? 'moderate' : 'routine';
  const unclear = ambiguous.test(objective);
  const risk = highRisk ? 'high' : (unclear || level !== 'routine' ? 'medium' : 'low');
  const used = Math.max(0, failures - 1);
  let action = 'start';
  let reason = 'Use the initial route.';
  if (unclear) {
    action = 'stop';
    reason = 'Clarify conflicting or missing requirements before changing code.';
  } else if (failures && used >= policy.maxEscalations) {
    action = 'stop';
    reason = 'The configured escalation limit has been reached.';
  } else if (failures) {
    action = 'escalate';
    reason = 'The same failure survived a correction. Seek one bounded diagnosis.';
  }

  const usage = policy.usage.findLast((band) => remaining >= band.min);
  let effective = mode === 'auto' ? (usage?.suggested_mode ?? 'auto') : mode;
  if (usage?.checkpoint) {
    effective = 'conservation';
    if (action !== 'stop') {
      action = 'checkpoint';
      reason = 'Record the state and pause nonessential work at this simulated usage level.';
    }
  }
  if (effective === 'auto') {
    effective = risk === 'high' || action === 'escalate' ? 'quality' : risk === 'low' ? 'economy' : 'balanced';
  }
  let capability = policy.levels.indexOf(level) + 1;
  let effort = policy.effort[/** @type {keyof typeof policy.effort} */ (category)];
  if (capability > 1) effort = stronger(effort, capability === 3 ? 'high' : 'medium');
  if (action === 'escalate') {
    if (capability === 3 && used) effort = stronger(effort, 'xhigh');
    else {
      capability = Math.min(3, capability + 1);
      effort = stronger(effort, ['low', 'medium', 'high'][capability - 1]);
    }
  }
  const candidate = policy.models.find((item) => item.capability <= models && item.capability >= capability
    && item.efforts.some((supported) => effortRank(supported) >= effortRank(effort)));
  const model = candidate?.name ?? 'current';
  if (candidate) effort = candidate.efforts.find((supported) => effortRank(supported) >= effortRank(effort)) ?? effort;
  const eligible = candidate?.capability === 3 && resources === 'free' && used < policy.maxEscalations
    && effective !== 'conservation' && (effective !== 'economy' || (action === 'escalate' && risk === 'high'))
    && (action === 'escalate' || (action === 'start' && risk === 'high'));
  const agent = eligible ? (category === 'security' ? 'advisor_security' : 'advisor_diagnosis') : null;

  let verification = policy.verify[/** @type {keyof typeof policy.verify} */ (
    risk === 'high' && policy.effort[/** @type {keyof typeof policy.effort} */ (category)] !== 'high' ? 'complex' : category
  )];
  if (['start', 'escalate'].includes(action) && effective === 'quality' && risk !== 'low') {
    verification += ' Review the deciding risk and run a second check that covers a distinct failure mode.';
  }
  const rationale = [
    signals.length ? `Matched ${signals.join(', ')} signals.` : 'No category keywords matched.',
    candidate ? 'Matched a synthetic model tier.' : 'Keep the current model if no eligible tier is available.',
    resources === 'busy' ? 'The coordinated specialist slot is occupied.' : '',
    reason,
  ].filter(Boolean).join(' ');
  return { category, effort, effective, action, risk, model, agent, verification, rationale };
}
