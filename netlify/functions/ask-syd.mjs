// Ask Syd: sends a visitor's question to Claude with the site's text and returns the answer.
// Nothing a visitor types is stored or logged here.
//
// Live site: uses only SYD_ANTHROPIC_KEY (TCG's Claude Console key, set in Netlify, never in code).
// Previews: use that key if present; otherwise Netlify's AI Gateway, which draws on Netlify credits.
import { SYSTEM, PATHS } from '../syd/prompt.mjs';

const MAX_QUESTIONS = 12, MAX_Q = 800, MAX_A = 4000;
const env = (k) => process.env[k];
// TCG's Claude Console workspace (an ID, not a secret). Keys linked to a person or service account must name it.
const WORKSPACE = 'wrkspc_01VR1iJCwC5DByeySqStePU8';
const reply = (status, body) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' },
});

export function account(isProduction) {
  if (env('SYD_ANTHROPIC_KEY')) return { key: env('SYD_ANTHROPIC_KEY').trim(), base: 'https://api.anthropic.com', workspace: env('SYD_WORKSPACE_ID') || WORKSPACE };
  if (!isProduction && env('ANTHROPIC_API_KEY') && env('ANTHROPIC_BASE_URL')) {
    return { key: env('ANTHROPIC_API_KEY'), base: env('ANTHROPIC_BASE_URL').replace(/\/$/, '') };
  }
  return null;
}

// Describes the saved key's shape for setup problems (previews only). Never reveals its characters.
export function keyShape(k) {
  const notes = [];
  if (!k.startsWith('sk-ant-')) notes.push('does not start with sk-ant-');
  if ((k.match(/sk-ant-/g) || []).length > 1) notes.push('contains the key more than once');
  if (/\.\.\.|…|\*|•/.test(k) || k.length < 60) notes.push('is a shortened copy');
  if (/\s/.test(k)) notes.push('has a space or line break inside');
  if (/[^\w\s.…*•-]/.test(k)) notes.push('has unexpected characters');
  return notes.length ? ` (the saved key ${notes.join(' and ')})` : ' (the saved key has the right shape)';
}

export function check(messages) {
  if (!Array.isArray(messages) || !messages.length || messages.length % 2 === 0) return 'bad';
  if (messages.length > MAX_QUESTIONS * 2 - 1) return 'long';
  const ok = messages.every((m, i) => m && m.role === (i % 2 ? 'assistant' : 'user') &&
    typeof m.content === 'string' && m.content.trim() && m.content.length <= (i % 2 ? MAX_A : MAX_Q));
  return ok ? null : 'bad';
}

export function tidy(text) {
  const contact = text.includes('[[CONTACT]]');
  const links = [];
  const clean = text
    // The marker belongs on its own line; if it lands inside a sentence, keep the sentence readable.
    .replace(/^[ \t]*\[\[CONTACT\]\][ \t]*$/gm, '').replace(/([.!?])[ \t]*\[\[CONTACT\]\]/g, '$1').replaceAll('[[CONTACT]]', 'use the details below').replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, label, path) => {
    if (PATHS.has(path) && !links.some((l) => l.path === path)) links.push({ label, path });
    return `\u0001${label}\u0001`;
  });
  // A line that was only a link becomes part of the "Read more" list; an inline link keeps its words.
  const paras = clean.split(/\n+/).filter((l) => !/^\s*[-•]?\s*\u0001[^\u0001]*\u0001\.?\s*$/.test(l))
    .map((l) => l.replace(/\u0001|\*\*/g, '').trim()).filter(Boolean);
  return { paras, links: links.slice(0, 3), contact };
}

export default async (req, context) => {
  if (req.method !== 'POST') return reply(405, { error: 'method' });
  const origin = req.headers.get('origin');
  if (!origin || new URL(req.url).host !== (URL.canParse(origin) && new URL(origin).host)) return reply(403, { error: 'origin' });

  const raw = await req.text();
  if (raw.length > 70000) return reply(413, { error: 'long' });
  let messages;
  try { messages = JSON.parse(raw).messages; } catch { return reply(400, { error: 'bad' }); }
  const problem = check(messages);
  if (problem) return reply(400, { error: problem });

  const isProduction = context?.deploy?.context === 'production';
  const acct = account(isProduction);
  if (!acct) return reply(503, { error: 'off' });

  try {
    const r = await fetch(acct.base + '/v1/messages', {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'x-api-key': acct.key, 'anthropic-version': '2023-06-01',
        ...(acct.workspace && { 'anthropic-workspace-id': acct.workspace }) },
      signal: AbortSignal.timeout(28000),
      body: JSON.stringify({
        model: env('SYD_MODEL') || 'claude-haiku-5-5',
        max_tokens: 2000,
        output_config: { effort: 'low' },
        system: [{ type: 'text', text: SYSTEM, cache_control: { type: 'ephemeral' } }],
        messages: messages.map(({ role, content }) => ({ role, content })),
      }),
    });
    if (r.status === 401 && !isProduction) { // TEMP setup check: does the other way of sending the key work?
      const h = { 'content-type': 'application/json', authorization: 'Bearer ' + acct.key, 'anthropic-version': '2023-06-01', 'anthropic-workspace-id': acct.workspace || '' };
      const r2 = await fetch(acct.base + '/v1/messages', { method: 'POST', headers: h, body: JSON.stringify({ model: 'claude-haiku-5-5', max_tokens: 20, messages: [{ role: 'user', content: 'Hi' }] }) });
      const e2 = await r2.json().catch(() => ({}));
      return reply(502, { error: 'upstream', reason: `x-api-key 401; bearer ${r2.status} ${e2?.error?.message || 'ok'}` + keyShape(acct.key) });
    }
    if (!r.ok) {
      const e = await r.json().catch(() => ({}));
      console.error('ask-syd upstream', r.status, e?.error?.type || '');
      // Previews also say why, to make setup problems quick to find.
      return reply(502, { error: 'upstream', ...(!isProduction && { reason: `${r.status} ${e?.error?.type || ''}: ${e?.error?.message || ''}`.slice(0, 300) + keyShape(acct.key) }) });
    }
    const data = await r.json();
    const u = data.usage || {};
    console.log('ask-syd ok', data.model, 'in', u.input_tokens, 'write', u.cache_creation_input_tokens, 'read', u.cache_read_input_tokens, 'out', u.output_tokens);
    const text = (data.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    const out = tidy(text);
    if (!out.paras.length || data.stop_reason === 'refusal') {
      return reply(200, { paras: ['I can’t help with that one here, but David and Adam would be glad to talk.'], links: [], contact: true });
    }
    return reply(200, out);
  } catch (e) {
    console.error('ask-syd failed', e?.name || 'error');
    return reply(502, { error: 'upstream' });
  }
};

export const config = {
  path: '/api/ask-syd',
  rateLimit: { windowLimit: 10, windowSize: 60, aggregateBy: ['ip', 'domain'] },
};
