import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { activityState, claimUrl, PROJECT_SLUG, slotLabel } from '../src/activity.js';
import { makeReplay, replayFrame } from '../src/replay.js';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const FORBIDDEN_AI_RE = /\b(?:openai|anthropic|claude|chatgpt|gpt-4|gpt-5|gemini|llama|sonnet|opus|haiku|deepseek|mistral|qwen|codex)\b/i;
const FORBIDDEN_TOKEN_RE = /\btokens?\b/i;
const FORBIDDEN_MONEY_RE = /\b(?:bounty|bounties|prize|prizes|payout|cash|usd|\$\d)\b/i;

describe('Thirty street prop tickets contract (desk/items/k001..k030)', () => {
  const itemsDir = join(ROOT, 'desk/items');
  const files = readdirSync(itemsDir).filter((f) => /^k\d{3}\.json$/.test(f)).sort();

  it('contains 30 tickets with Rung 1 bundle slot_kind, detail contract, and concrete credit wording', () => {
    assert.equal(files.length, 30);
    for (const file of files) {
      const item = JSON.parse(readFileSync(join(itemsDir, file), 'utf8'));
      assert.equal(item.slot_kind, 'bundle');
      assert.equal(item.slot_path, `parts/${item.item_id}`);
      assert.ok(['light effort', 'standard effort', 'heavy effort'].includes(item.detail.effort.label));
      assert.ok(item.detail.needs.some((n) => /Blender 4 or newer/i.test(n)));
      assert.match(item.brief, /maker plate in the street scene and in the prop kit credits list/i);
    }
  });
});

describe('Wording hard rules across site, docs, and tickets', () => {
  const checkedPaths = [
    'index.html',
    'README.md',
    'CONTRIBUTING.md',
    'SECURITY.md',
    'docs/FORMAT.md',
    'docs/QUALITY.md',
    'desk/words.json',
    ...readdirSync(join(ROOT, 'desk/items')).filter((f) => f.endsWith('.json')).map((f) => `desk/items/${f}`),
  ];

  it('contains no AI vendor/model names, no word token, no money/prize wording, and no exclamation marks', () => {
    for (const rel of checkedPaths) {
      const text = readFileSync(join(ROOT, rel), 'utf8');
      assert.equal(FORBIDDEN_AI_RE.test(text), false, `${rel} mentions forbidden AI vendor/model name`);
      assert.equal(FORBIDDEN_TOKEN_RE.test(text), false, `${rel} contains forbidden word 'token'`);
      assert.equal(FORBIDDEN_MONEY_RE.test(text), false, `${rel} implies money or prizes`);
      const stripped = rel === 'index.html' ? text.replace(/^<!doctype html>/i, '') : text;
      assert.equal(stripped.includes('!'), false, `${rel} contains an exclamation mark`);
    }
  });
});

describe('Static site, live view, and replay modules', () => {
  it('uses vendored Three.js, zero innerHTML, and valid activity/replay modules', () => {
    const html = readFileSync(join(ROOT, 'index.html'), 'utf8');
    assert.doesNotMatch(html, /https?:\/\/[^"']*(?:cdn|unpkg|jsdelivr|googleapis|cdnjs)/i);
    assert.equal(existsSync(join(ROOT, 'vendor/three.mjs')), true);
    for (const file of readdirSync(join(ROOT, 'src')).filter((f) => f.endsWith('.js'))) {
      const code = readFileSync(join(ROOT, 'src', file), 'utf8');
      assert.equal(/\.innerHTML\b/.test(code), false, `src/${file} must not use innerHTML`);
    }
    assert.equal(PROJECT_SLUG, 'props-blender');
    assert.equal(claimUrl('k006'), 'https://loopfunder.com/help-build/props-blender?claim=k006');
    const st = activityState(null, { cursor: 'c1', live: [{ item_id: 'k006', state: 'claimed', handle: '~leo', since: '2026-12-02T12:00:00Z' }], events: [] });
    assert.equal(slotLabel(st.live.get('k006')), 'Claimed by ~leo');

    const index = JSON.parse(readFileSync(join(ROOT, 'parts/index.json'), 'utf8'));
    assert.equal(index.counts.total, 30);
    assert.equal(index.counts.built, 5);
    const rep = makeReplay(index.items);
    assert.equal(rep.events.length, 5);
    assert.equal(replayFrame(rep, 2).ids.size, 2);
  });
});
