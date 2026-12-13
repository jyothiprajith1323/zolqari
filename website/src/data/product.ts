import metadata from '../../../marketplace/metadata.json';
import policy from './generated/policy.json';

export const product = {
  ...metadata,
  repository: `https://github.com/${metadata.repositoryOwner}/${metadata.repositorySlug}`,
};
export const sourceVersion = policy.version;
export const releaseUrl = `${product.repository}/releases/tag/v${product.publishedRelease}`;

export const install = [
  { title: 'Get the reviewed release', type: 'Shell', command: `git clone --branch v${product.publishedRelease} ${product.repository}.git\ncd ${product.repositorySlug}` },
  { title: 'Install the standalone skill', type: 'Shell', command: 'bash scripts/install.sh --global --skill-only' },
  { title: 'Open a fresh Codex session', type: 'Native Codex command', command: 'codex' },
  { title: 'Select the advisor skill', type: 'Codex skill invocation', command: '$advisor plan Rename a variable and verify the affected test' },
  { title: 'Check the local setup', type: 'Standalone terminal command', command: './bin/codex-advisor doctor' },
  { title: 'Remove the managed installation', type: 'Shell', command: 'bash scripts/uninstall.sh --global' },
];

export const architecture = [
  { title: 'User task', detail: 'Start with a short objective and any relevant observed failure, usage or resource evidence.' },
  { title: 'Classification', detail: 'The planner detects category signals and applies complexity and risk floors. Explicit category evidence can override a keyword match.' },
  { title: 'Routing policy', detail: 'The selected operating mode, confirmed model capabilities and remaining escalation slots shape the recommendation.' },
  { title: 'Specialist selection', detail: 'A matching role can qualify only with observed capacity and an authorized native handoff. A local recommendation works without agents.' },
  { title: 'Execution', detail: 'The parent session owns implementation. This browser simulation and the terminal planner emit a recommendation with zero model execution.' },
  { title: 'Verification', detail: 'Start with the smallest deciding check. Keep required integration, security and correctness checks for the affected behavior.' },
  { title: 'Completion or escalation', detail: 'Record passing evidence. After one correction, a matching repeated failure can qualify for bounded read-only diagnosis.' },
];

export const modes = [
  { name: 'Balanced', note: 'Normal engineering policy with risk-based verification.' },
  { name: 'Economy', note: 'Use focused checks. A native consultation can qualify after an evidenced high-risk escalation.' },
  { name: 'Quality', note: 'Review the deciding risk and cover a distinct failure mode for medium- and high-risk work.' },
  { name: 'Conservation', note: 'Focus on essential work, preserve required verification and keep execution local.' },
];

export const features = [
  ['route', 'Capability-aware routing', 'Match effort, tools and declared context against a user-confirmed model registry.', 'Released'],
  ['nodes', 'Specialist handoffs', 'Gate optional native read-only consultation on authorization, role availability and observed capacity.', 'Source preview'],
  ['limit', 'Bounded escalation', 'After an evidenced correction, use the same check and cause to decide whether to escalate.', 'Released'],
  ['slots', 'Resource policies', 'Coordinate specialist and build slots. Defaults allow one of each and two escalation transitions.', 'Source preview'],
  ['guide', 'Persistent advisory', 'Opt in to a managed instruction block at the project or user level.', 'Released'],
  ['tools', 'Configuration and doctor', 'Validate TOML and inspect managed installation, resource availability and MCP declarations.', 'Source preview'],
  ['safe', 'Managed installation', 'Verify ownership and preserve unrelated files and preferences during installation and removal.', 'Released'],
  ['usage', 'Usage-aware operation', 'Use an explicitly supplied remaining percentage for recommendations and checkpointing.', 'Source preview'],
];

export const compatibility = [
  ['Codex CLI 0.177.4', 'Supported', 'Minimum tested baseline. The planner probes CLI support.'],
  ['Linux x86_64 and WSL2', 'Supported', 'Portable Python/Bash tooling. The live integration evidence in this checkout is from WSL.'],
  ['macOS', 'Platform-dependent', 'Installer and offline test matrix target macOS. This audit did not run live native integration there.'],
  ['Standalone skill and companion', 'Supported', 'Use the skill picker or the standalone Bash/Python planner.'],
  ['Native plugin and specialist roles', 'Experimental', 'Available from the source preview. Native roles and permissions vary by session.'],
  ['Agensi delivery', 'Untested on platform', 'A standalone ZIP is prepared for platform testing. Local package checks pass.'],
  ['Shared server operation', 'Unsupported', 'Advisor has no server, scheduler or account-wide coordination service.'],
];

export const faq = [
  ['Does it require additional API credits?', 'The offline planner and browser preview make no model calls. Work in your Codex session, including native specialist turns, uses the limits of that session or provider.'],
  ['Does it automatically switch models?', 'The planner recommends a model and effort. You apply parent-session changes through Codex. Native handoffs require an available role and explicit authorization.'],
  ['Does it work with ChatGPT subscriptions?', 'The helper works with an existing compatible Codex CLI setup and adds no separate API key requirement. Access and limits depend on your Codex account.'],
  ['Can I use it without specialist agents?', 'Yes. The advisor can classify, recommend an effort, and plan verification entirely in advisory mode.'],
  ['Does it collect telemetry?', 'Advisor sends no product telemetry. The playground keeps entered text in the page and uses no API. Native Codex and marketplace services have their own privacy policies.'],
  ['Can I uninstall it safely?', 'The installer verifies ownership and removes the managed bundle and exact instruction block. It preserves surrounding instructions, preferences and backups.'],
  ['Does it work through a skill marketplace?', 'A standalone Agensi-format skill ZIP is available for testing. It provides guidance and can run a contained Python planner where the host permits it. The full installer and native plugin are separate.'],
  ['What happens when usage limits are reached?', 'A provider quota stop blocks escalation. In the source preview, a supplied figure below 15% recommends checkpointing and pausing nonessential work.'],
];
