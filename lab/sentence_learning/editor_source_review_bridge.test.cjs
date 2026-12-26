'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { webcrypto } = require('node:crypto');
const bridge = require('./editor_source_review_bridge.js');

const sourceText = 'בְּרֵאשִׁית בָּרָא אֱלֹהִים אֵת הַשָּׁמַיִם וְאֵת הָאָרֶץ׃';
async function hash(text) {
  const bytes = new TextEncoder().encode(text);
  const digest = await webcrypto.subtle.digest('SHA-256', bytes);
  return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
}
async function validRecord() {
  const digest = await hash(sourceText);
  const checks = Object.fromEntries(bridge.REQUIRED_CHECKS.map(key => [key, true]));
  const evidence = Object.fromEntries(bridge.REQUIRED_CHECKS.map(key => [key, ['https://example.org/evidence/' + key]]));
  return {
    approval_id: 'test-genesis-1-1',
    status: 'approved',
    approval_type: 'exact_source_preservation',
    approval_scope: 'exact_source_preservation_only',
    model_rewrite_approval: false,
    reference: 'בראשית א:א',
    work: 'בראשית',
    source_text: sourceText,
    approved_text: sourceText,
    source_text_sha256: digest,
    source_checks: checks,
    user_consent: {
      received: true,
      scope: 'exact_source_preservation_only',
      source_text_sha256: digest,
      evidence: 'Explicit exact-copy consent for test fixture.'
    },
    approved_by: 'user_explicit_chat_approval',
    version_title: 'Test edition',
    license: 'CC-BY-SA',
    attribution_url: 'https://example.org/source',
    source_url: 'https://example.org/text',
    source_verification_provenance: {
      reviewer_type: 'assistant_independent_source_audit',
      source_text_sha256: digest,
      canonical_attribution_url: 'https://example.org/source',
      evidence_by_check: evidence
    }
  };
}

test('fully audited exact-copy source is eligible for read-only review', async () => {
  const result = await bridge.validateSourceRecord(await validRecord(), { subtle: webcrypto.subtle });
  assert.equal(result.eligible, true);
  assert.equal(result.source_text, sourceText);
  assert.equal(result.reason, 'exact_copy_only_read_only_review');
});

test('pending source is blocked', async () => {
  const record = await validRecord(); record.status = 'pending';
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'source_not_approved');
});

test('license conflict is blocked even if all other fields are valid', async () => {
  const record = await validRecord(); record.license_conflict_detected = true;
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'license_conflict_detected');
});

test('source text that differs from approved text is blocked', async () => {
  const record = await validRecord(); record.approved_text += ' ';
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'approved_text_differs_from_source');
});

test('tampered source SHA-256 is blocked', async () => {
  const record = await validRecord(); record.source_text_sha256 = '0'.repeat(64);
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'source_sha256_mismatch');
});

test('a missing one of five source checks is blocked', async () => {
  const record = await validRecord(); record.source_checks.license_checked = false;
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'source_checks_incomplete');
});

test('consent must bind to the exact same source hash', async () => {
  const record = await validRecord(); record.user_consent.source_text_sha256 = 'f'.repeat(64);
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'user_consent_hash_mismatch');
});

test('rewrite permission is explicitly disallowed', async () => {
  const record = await validRecord(); record.model_rewrite_approval = true;
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'model_rewrite_not_explicitly_disallowed');
});

test('missing evidence for any of the five checks is blocked', async () => {
  const record = await validRecord(); record.source_verification_provenance.evidence_by_check.edition_checked = [];
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'source_audit_evidence_incomplete:edition_checked');
});

test('canonical attribution must be HTTPS', async () => {
  const record = await validRecord(); record.attribution_url = 'http://example.org/source';
  assert.equal((await bridge.validateSourceRecord(record, { subtle: webcrypto.subtle })).reason, 'canonical_attribution_missing');
});

test('missing WebCrypto support fails closed', async () => {
  const record = await validRecord();
  assert.equal((await bridge.validateSourceRecord(record, { subtle: null })).reason, 'webcrypto_unavailable');
});

test('JSONL parser reads multiple objects and counts malformed lines', () => {
  const parsed = bridge.parseApprovalJsonl('{"a":1}\n\nnot-json\n{"b":2}\n[]\n');
  assert.equal(parsed.records.length, 2);
  assert.equal(parsed.errors.length, 2);
  assert.equal(parsed.errors[0].reason, 'invalid_json');
  assert.equal(parsed.errors[1].reason, 'record_must_be_object');
});

test('JSONL parser caps record count', () => {
  assert.throws(() => bridge.parseApprovalJsonl('\n'.repeat(1002)), /too_many_jsonl_lines/);
});

test('real approval registry has twenty eligible records and one legacy block', async () => {
  const registryPath = path.join(__dirname, 'human_approvals.jsonl');
  if (!fs.existsSync(registryPath)) return; // The full registry is present in the repository CI checkout.
  const parsed = bridge.parseApprovalJsonl(fs.readFileSync(registryPath, 'utf8'));
  assert.equal(parsed.errors.length, 0);
  assert.equal(parsed.records.length, 21);
  const decisions = await Promise.all(
    parsed.records.map(record => bridge.validateSourceRecord(record, { subtle: webcrypto.subtle }))
  );
  const eligible = decisions.filter(item => item.eligible);
  const blocked = decisions.filter(item => !item.eligible);
  assert.equal(eligible.length, 20);
  assert.equal(blocked.length, 1);
  assert.equal(blocked[0].reason, 'approval_scope_missing_or_too_broad');
  assert.ok(decisions.every(item => item.eligible === true || item.eligible === false));
});



class FakeElement {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.attributes = {};
    this.style = {};
    this.listeners = {};
    this.parentNode = null;
    this.textContent = '';
    this.value = '';
    this.hidden = false;
    this.disabled = false;
    this.readOnly = false;
  }
  setAttribute(name, value) {
    this.attributes[name] = String(value);
    if (name === 'value') this.value = String(value);
  }
  appendChild(child) {
    child.parentNode = this;
    this.children.push(child);
    return child;
  }
  removeChild(child) {
    const index = this.children.indexOf(child);
    if (index >= 0) this.children.splice(index, 1);
    child.parentNode = null;
    return child;
  }
  replaceChildren(...children) {
    for (const old of this.children) old.parentNode = null;
    this.children = [];
    children.forEach(child => this.appendChild(child));
  }
  addEventListener(type, callback) {
    this.listeners[type] = callback;
  }
  focus() {}
  select() {}
}
function fakeDocument() {
  const body = new FakeElement('body');
  return {
    body,
    createElement: tag => new FakeElement(tag),
    getElementById: () => null
  };
}

test('mount loads verified records, renders text safely, previews, copies, and disposes', async () => {
  const doc = fakeDocument();
  let copied = null;
  const record = await validRecord();
  record.reference = '<img src=x onerror=alert(1)>';
  record.work = '<b>unsafe label</b>';
  const api = bridge.mount({
    document: doc,
    subtle: webcrypto.subtle,
    clipboard: { writeText: async text => { copied = text; } }
  });
  const host = doc.body.children[0];
  const input = host.children.find(node => node.tagName === 'INPUT');
  const status = host.children.find(node => node.tagName === 'P' && node.textContent.startsWith('בחרי'));
  const select = host.children.find(node => node.tagName === 'SELECT');
  const preview = host.children.find(node => node.tagName === 'TEXTAREA');
  const copy = host.children.find(node => node.tagName === 'BUTTON');
  const link = host.children.find(node => node.tagName === 'A');
  assert.ok(status);
  input.files = [{ size: 1, text: async () => JSON.stringify(record) }];
  await input.listeners.change();
  assert.equal(select.disabled, false);
  assert.equal(select.children.length, 2);
  assert.equal(select.children[1].textContent, record.reference + ' — ' + record.work);
  select.value = '0';
  select.listeners.change();
  assert.equal(preview.readOnly, true);
  assert.equal(preview.value, sourceText);
  assert.equal(copy.disabled, false);
  assert.equal(link.hidden, false);
  assert.equal(link.href, record.attribution_url);
  await copy.listeners.click();
  assert.equal(copied, sourceText);
  assert.equal(status.textContent, 'הנוסח המדויק הועתק ללוח בלבד.');
  api.dispose();
  assert.equal(doc.body.children.length, 0);
});

test('standalone HTML embeds the exact tested bridge and disables network access', () => {
  const bridgePath = path.join(__dirname, 'editor_source_review_bridge.js');
  const pagePath = path.join(__dirname, 'editor_source_review_standalone.html');
  const source = fs.readFileSync(bridgePath, 'utf8').trim();
  const page = fs.readFileSync(pagePath, 'utf8');
  const match = page.match(/<script id="bridge-source">([\s\S]*?)<\/script>/);
  assert.ok(match, 'standalone page must contain the bridge source');
  assert.equal(match[1].trim(), source);
  assert.match(page, /default-src 'none'/);
  assert.match(page, /connect-src 'none'/);
  assert.match(page, /TorahSourceReviewBridge\.mount\(\)/);
});

test('bridge source has no editor insertion, model, network, or persistent-storage calls', () => {
  const source = fs.readFileSync(path.join(__dirname, 'editor_source_review_bridge.js'), 'utf8');
  assert.doesNotMatch(source, /\b(execCommand|insertText|localStorage|sessionStorage|indexedDB|DocStore|scheduleAutosave|applyState|fetch|XMLHttpRequest)\b/);
});
