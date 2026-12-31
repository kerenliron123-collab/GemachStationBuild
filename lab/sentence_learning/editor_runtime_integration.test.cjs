'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { webcrypto } = require('node:crypto');
const runtime = require('./editor_runtime_integration.js');

class FakeClassList {
  constructor(initial) { this.values = new Set(initial || []); }
  add(value) { this.values.add(value); }
  remove(value) { this.values.delete(value); }
  contains(value) { return this.values.has(value); }
}

class FakeElement {
  constructor(id, classes) {
    this.id = id || '';
    this.classes = new Set(classes || []);
    this.classList = new FakeClassList(classes || []);
    this.listeners = new Map();
    this.children = [];
    this.parentNode = null;
    this.contentEditable = 'true';
    this.isContentEditable = true;
    this.disabled = false;
    this.hidden = false;
    this.checked = false;
    this.clicked = 0;
    this.textContent = '';
    this.innerText = '';
    this.attributes = {};
    this.style = {};
    this.value = '';
  }
  addEventListener(name, fn, capture) {
    const list = this.listeners.get(name) || [];
    list.push({ fn, capture: !!capture });
    this.listeners.set(name, list);
  }
  removeEventListener(name, fn) {
    this.listeners.set(name, (this.listeners.get(name) || []).filter(x => x.fn !== fn));
  }
  dispatch(name, event) {
    const e = Object.assign({
      type: name, target: this, defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopImmediatePropagation() { this.stopped = true; },
      stopPropagation() { this.stopped = true; }
    }, event || {});
    for (const item of this.listeners.get(name) || []) {
      item.fn(e);
      if (e.stopped) break;
    }
    return e;
  }
  click() { this.clicked++; return this.dispatch('click'); }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attributes, name) ? this.attributes[name] : null; }
  contains(child) { return child === this || this.children.includes(child); }
  appendChild(child) { this.children.push(child); child.parentNode = this; return child; }
  insertBefore(child, before) {
    const i = this.children.indexOf(before);
    if (i < 0) this.children.push(child); else this.children.splice(i, 0, child);
    child.parentNode = this;
    return child;
  }
  removeChild(child) { this.children = this.children.filter(x => x !== child); child.parentNode = null; }
  closest(selector) {
    const parts = selector.split(',').map(x => x.trim());
    for (const part of parts) {
      if (part.startsWith('#') && this.id === part.slice(1)) return this;
      if (part.startsWith('.') && this.classes.has(part.slice(1))) return this;
      if (part === '.ai-unit .ai-run' && this.classes.has('ai-run')) return this;
      if (part === '#proof-review-panel .proof-rv-accept' && this.classes.has('proof-rv-accept')) return this;
      if (part === '#proof-review-panel .proof-rv-all' && this.classes.has('proof-rv-all')) return this;
      if (part === '.spell-menu .spell-sugg' && this.classes.has('spell-sugg')) return this;
    }
    return null;
  }
}

class FakeDocument {
  constructor() {
    this.elements = new Map();
    this.listeners = new Map();
    this.body = new FakeElement('body');
  }
  add(id, classes) { const el = new FakeElement(id, classes); this.elements.set(id, el); return el; }
  getElementById(id) { return this.elements.get(id) || null; }
  addEventListener(name, fn, capture) {
    const list = this.listeners.get(name) || [];
    list.push({ fn, capture: !!capture });
    this.listeners.set(name, list);
  }
  removeEventListener(name, fn) {
    this.listeners.set(name, (this.listeners.get(name) || []).filter(x => x.fn !== fn));
  }
  dispatch(name, target, event) {
    const e = Object.assign({
      type: name, target, defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopImmediatePropagation() { this.stopped = true; },
      stopPropagation() { this.stopped = true; }
    }, event || {});
    for (const item of this.listeners.get(name) || []) {
      item.fn(e);
      if (e.stopped) break;
    }
    return e;
  }
}

function makeEnv(text) {
  const doc = new FakeDocument();
  const ed = doc.add('editor');
  ed.innerText = text || '';
  ed.textContent = text || '';
  ed.contentEditable = 'true';
  ed.isContentEditable = true;
  const ids = [
    'panel-toggle', 'set-ai', 'tb-offline-settings', 'tr-open-voice', 'dfix-open', 'files-btn', 'print-btn',
    'tb-text-mode', 'chk-run-all', 'chk-spell', 'chk-terms', 'chk-proof',
    'pn-open', 'pn-punct-run', 'chk-punct-run', 'pn-nikud-run',
    'chk-nikud-run', 'pn-run-all', 'tb-mic', 'tb-mic-offline', 'tb-tts',
    'save-btn', 'files-btn', 'export-btn', 'print-btn', 'clear-page-btn',
    'tb-undo', 'tb-redo', 'tb-basefont', 'tb-basesize', 'tb-linespacing',
    'tb-table', 'tb-nikud-pal'
  ];
  for (const id of ids) doc.add(id);
  doc.getElementById('tb-text-mode').textContent = 'תורני';
  doc.getElementById('tb-mic-offline').classList.add('ready');
  let selection = { start: 0, end: 0 };
  const win = {
    crypto: webcrypto,
    extractPlainText() { return ed.innerText; },
    getSelectionOffsets() { return selection; },
    SpeechRecognition: function SpeechRecognition() {},
    speechSynthesis: {},
    PunctAI: { supported: true, async getInfo() { return { selfTest: { ok: true } }; } },
    ProofAI: { supported: true, LEVELS: [{ id: 'fast' }], async getInfo() { return { selfTest: { ok: true } }; } },
    ProofMarks: {},
    NikudAI: { supported: true, async getInfo() { return { selfTest: { ok: true } }; }, vocalizeParagraphs() {} },
    TorahDict: {},
    TorahRules: {},
    setSelection(value) { selection = value; }
  };
  const adapter = runtime.createEditorAdapter({
    document: doc, window: win, crypto: webcrypto,
    onStatus() {}
  });
  return { doc, ed, win, adapter };
}

test('capability inspection detects current editor features and missing requirements', () => {
  const env = makeEnv('טיוטה');
  const report = runtime.inspectEditor({ document: env.doc, window: env.win });
  assert.equal(report.compatible, true);
  assert.equal(report.features.editor, true);
  assert.equal(report.features.spelling, true);
  assert.equal(report.features.torahTerms, true);
  assert.equal(report.features.proofing, true);
  assert.equal(report.features.punctuationAI, true);
  assert.equal(report.features.nikudAI, true);
  assert.equal(report.features.onlineDictation, true);
  assert.equal(report.features.offlineDictation, true);
  assert.equal(report.features.speechOutput, true);
  assert.equal(report.features.wordExport, true);
});

test('capability inspection fails closed when the editor or essential controls are missing', () => {
  const report = runtime.inspectEditor({ document: new FakeDocument(), window: {} });
  assert.equal(report.compatible, false);
  assert.deepEqual(report.missingCritical.sort(), ['editor', 'save', 'spelling'].sort());
});

test('review workflow wires spell, terms and proofreading switches to existing review button', async () => {
  const env = makeEnv('טיוטה');
  const result = await env.adapter.runStep('review', { spelling: true, terms: false, proof: true });
  assert.equal(result.started, true);
  assert.equal(env.doc.getElementById('chk-spell').checked, true);
  assert.equal(env.doc.getElementById('chk-terms').checked, false);
  assert.equal(env.doc.getElementById('chk-proof').checked, true);
  assert.equal(env.doc.getElementById('chk-run-all').clicked, 1);
});

test('review workflow in mixed mode requires an editable selection outside locked source', async () => {
  const env = makeEnv('draft SOURCE tail');
  env.win.setSelection({ start: 6, end: 12 });
  assert.equal((await env.adapter.lockSelection()).allowed, true);
  env.win.setSelection({ start: 0, end: 5 });
  const allowed = await env.adapter.runStep('review', { spelling: true, terms: true, proof: false });
  assert.equal(allowed.started, true);
  env.win.setSelection({ start: 7, end: 9 });
  const blocked = await env.adapter.runStep('review', { spelling: true, terms: true, proof: false });
  assert.equal(blocked.started, false);
  assert.equal(blocked.reason, 'select_an_unprotected_range_first');
});

test('whole-document lock blocks edits and all text-changing toolbar actions but permits read-only speech', async () => {
  const env = makeEnv('source text');
  assert.equal(env.adapter.setSourceMode('locked').allowed, true);
  assert.equal(env.ed.contentEditable, 'false');
  const before = env.ed.dispatch('beforeinput', { target: env.ed, inputType: 'insertText' });
  assert.equal(before.defaultPrevented, true);
  const punct = env.doc.dispatch('click', env.doc.getElementById('pn-punct-run'));
  assert.equal(punct.defaultPrevented, true);
  const speech = await env.adapter.runStep('read-aloud');
  assert.equal(speech.started, true);
  assert.equal(env.doc.getElementById('tb-tts').clicked, 1);
  assert.equal((await env.adapter.runStep('punctuation')).reason, 'verified_source_is_read_only');
});

test('whole-document lock can be explicitly released while integrity remains intact', () => {
  const env = makeEnv('current content');
  env.adapter.setSourceMode('locked');
  const result = env.adapter.setSourceMode('editable');
  assert.equal(result.allowed, true);
  assert.equal(env.ed.contentEditable, 'true');
  assert.equal(env.adapter.getState().sourceMode, 'editable');
});

test('locked document detects unexpected programmatic text changes and stays locked', async () => {
  const env = makeEnv('canonical text');
  env.adapter.setSourceMode('locked');
  env.ed.innerText = 'changed text';
  env.ed.textContent = 'changed text';
  const result = await env.adapter.verifyCurrentDocument();
  assert.equal(result.allowed, false);
  assert.equal(env.adapter.getState().integrityBroken, true);
  assert.equal(env.ed.contentEditable, 'false');
  assert.equal(env.adapter.setSourceMode('editable').reason, 'integrity_restore_required');
});

test('mixed mode locks selected source and permits a disjoint selection for punctuation', async () => {
  const env = makeEnv('draft text SOURCE passage end');
  const sourceStart = env.ed.innerText.indexOf('SOURCE passage');
  env.win.setSelection({ start: sourceStart, end: sourceStart + 14 });
  const lock = await env.adapter.lockSelection();
  assert.equal(lock.allowed, true);
  env.win.setSelection({ start: 0, end: 10 });
  const result = await env.adapter.runStep('punctuation');
  assert.equal(result.started, true);
  assert.equal(env.doc.getElementById('pn-punct-run').clicked, 1);
  env.win.setSelection({ start: sourceStart + 2, end: sourceStart + 6 });
  const blocked = await env.adapter.runStep('punctuation');
  assert.equal(blocked.started, false);
  assert.equal(blocked.reason, 'target_overlaps_protected_source');
});

test('mixed mode blocks manual typing inside protected source but allows edits outside', async () => {
  const env = makeEnv('before SOURCE after');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();
  env.win.setSelection({ start: start + 2, end: start + 2 });
  const blocked = env.ed.dispatch('beforeinput', { target: env.ed, inputType: 'insertText' });
  assert.equal(blocked.defaultPrevented, true);
  env.win.setSelection({ start: 0, end: 2 });
  const allowed = env.ed.dispatch('beforeinput', { target: env.ed, inputType: 'insertText' });
  assert.equal(allowed.defaultPrevented, false);
});

test('mixed mode blocks undo/redo because browser history cannot be scoped to authored text', async () => {
  const env = makeEnv('draft SOURCE end');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();
  env.win.setSelection({ start: 0, end: 3 });
  const click = env.doc.dispatch('click', env.doc.getElementById('tb-undo'));
  assert.equal(click.defaultPrevented, true);
  const shortcut = env.doc.dispatch('keydown', env.ed, { ctrlKey: true, key: 'z' });
  assert.equal(shortcut.defaultPrevented, true);
});

test('mixed mode blocks accepting proof suggestions but allows rejection without changing source', async () => {
  const env = makeEnv('draft SOURCE end');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();
  const accept = new FakeElement('', ['proof-rv-accept']);
  const acceptEvent = env.doc.dispatch('click', accept);
  assert.equal(acceptEvent.defaultPrevented, true);
  const reject = new FakeElement('', ['proof-rv-reject']);
  const rejectEvent = env.doc.dispatch('click', reject);
  assert.equal(rejectEvent.defaultPrevented, false);
  assert.equal(env.ed.innerText, 'draft SOURCE end');
});

test('locked source blocks approval while rejecting a proposal does not mutate text', () => {
  const env = makeEnv('immutable source text');
  env.adapter.setSourceMode('locked');
  const accept = new FakeElement('', ['proof-rv-accept']);
  const acceptEvent = env.doc.dispatch('click', accept);
  assert.equal(acceptEvent.defaultPrevented, true);
  const reject = new FakeElement('', ['proof-rv-reject']);
  const rejectEvent = env.doc.dispatch('click', reject);
  assert.equal(rejectEvent.defaultPrevented, false);
  assert.equal(env.ed.innerText, 'immutable source text');
});

test('editable mode leaves explicit correction approval to the editor review control', () => {
  const env = makeEnv('editable user text');
  const accept = new FakeElement('', ['proof-rv-accept']);
  const event = env.doc.dispatch('click', accept);
  assert.equal(event.defaultPrevented, false);
  assert.equal(env.ed.innerText, 'editable user text');
});

test('mixed source anchors shift after valid edits outside the protected range', async () => {
  const env = makeEnv('head SOURCE passage tail');
  const source = 'SOURCE passage';
  const start = env.ed.innerText.indexOf(source);
  env.win.setSelection({ start, end: start + source.length });
  await env.adapter.lockSelection();
  const after = 'longer authored head SOURCE passage tail';
  env.ed.innerText = after;
  env.ed.textContent = after;
  const result = await env.adapter.verifyCurrentDocument();
  assert.equal(result.allowed, true);
  assert.equal(env.adapter.getState().protectedRanges[0].start, after.indexOf(source));
  assert.equal(env.adapter.getState().integrityBroken, false);
});

test('mixed source corruption freezes the editor and cannot be unlocked silently', async () => {
  const env = makeEnv('head SOURCE tail');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();
  env.ed.innerText = 'head source tail';
  env.ed.textContent = 'head source tail';
  const result = await env.adapter.verifyCurrentDocument();
  assert.equal(result.allowed, false);
  assert.equal(env.adapter.getState().integrityBroken, true);
  assert.equal(env.ed.contentEditable, 'false');
  assert.equal(env.adapter.setSourceMode('editable').reason, 'integrity_restore_required');
});

test('source mode and text mode remain independent', () => {
  const env = makeEnv('draft');
  assert.equal(env.adapter.getState().sourceMode, 'editable');
  const result = env.adapter.setTextMode('regular');
  assert.equal(result.changed, true);
  assert.equal(env.doc.getElementById('tb-text-mode').clicked, 1);
  assert.equal(env.adapter.getState().sourceMode, 'editable');
});

test('unknown workflow steps do not trigger arbitrary page controls', async () => {
  const env = makeEnv('draft');
  const result = await env.adapter.runStep('rewrite-all');
  assert.equal(result.started, false);
  assert.equal(result.reason, 'unknown_workflow_step');
});


test('model readiness distinguishes ready, self-test required, failed and missing states', async () => {
  const readiness = await runtime.inspectModelReadiness({
    window: {
      PunctAI: { supported: true, async getInfo() { return { selfTest: { ok: true } }; } },
      NikudAI: { supported: true, async getInfo() { return { model: 'installed' }; } },
      ProofAI: {
        supported: true,
        LEVELS: [{ id: 'small' }, { id: 'large' }],
        async getInfo(level) {
          return level === 'large' ? { selfTest: { ok: true } } : { selfTest: { ok: false } };
        }
      }
    }
  });
  assert.equal(readiness.models.punctuation.status, 'ready');
  assert.equal(readiness.models.nikud.status, 'self_test_required');
  assert.equal(readiness.models.proofing.status, 'ready');
});

test('model readiness reports a failed self-test and a timed-out health probe', async () => {
  const readiness = await runtime.inspectModelReadiness({
    window: {
      PunctAI: { supported: true, async getInfo() { return { selfTest: { ok: false } }; } },
      NikudAI: { supported: true, getInfo() { return new Promise(() => {}); } },
      ProofAI: { supported: false }
    }
  }, { timeoutMs: 10 });
  assert.equal(readiness.models.punctuation.status, 'self_test_failed');
  assert.equal(readiness.models.nikud.status, 'probe_timeout');
  assert.equal(readiness.models.proofing.status, 'not_supported');
});

test('proofing workflow does not start when the proofreading model has not passed self-test', async () => {
  const env = makeEnv('draft');
  env.win.ProofAI.getInfo = async () => ({ selfTest: { ok: false } });
  const result = await env.adapter.runStep('review', { spelling: false, terms: false, proof: true });
  assert.equal(result.started, false);
  assert.equal(result.reason, 'proof_model_self_test_failed');
  assert.equal(env.doc.getElementById('chk-run-all').clicked, 0);
});

test('general text mode disables Torah terminology inside the combined review', async () => {
  const env = makeEnv('general text');
  env.doc.getElementById('tb-text-mode').textContent = 'רגיל';
  const result = await env.adapter.runStep('review', { spelling: true, terms: true, proof: false });
  assert.equal(result.started, true);
  assert.equal(env.doc.getElementById('chk-terms').checked, false);
});


test('dictation online starts only when the browser speech API exists', async () => {
  const env = makeEnv('draft');
  const result = await env.adapter.runStep('dictation-online');
  assert.equal(result.started, true);
  assert.equal(env.doc.getElementById('tb-mic').clicked, 1);
});

test('offline dictation reports setup instead of pretending the engine is ready', async () => {
  const env = makeEnv('draft');
  env.doc.getElementById('tb-mic-offline').classList.remove('ready');
  const result = await env.adapter.runStep('dictation-offline');
  assert.equal(result.started, false);
  assert.equal(result.reason, 'offline_engine_not_ready_settings_opened');
  assert.equal(env.doc.getElementById('tb-offline-settings').clicked, 1);
  assert.equal(env.doc.getElementById('tb-mic-offline').clicked, 0);
});

test('locked source blocks both online and offline dictation', async () => {
  const env = makeEnv('canonical source');
  env.adapter.setSourceMode('locked');
  assert.equal((await env.adapter.runStep('dictation-online')).reason, 'locked_document_cannot_receive_dictation');
  assert.equal((await env.adapter.runStep('dictation-offline')).reason, 'locked_document_cannot_receive_dictation');
  assert.equal(env.doc.getElementById('tb-mic').clicked, 0);
  assert.equal(env.doc.getElementById('tb-mic-offline').clicked, 0);
});

test('mixed source allows dictation at a collapsed caret outside protected passages only', async () => {
  const env = makeEnv('draft SOURCE tail');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();

  env.win.setSelection({ start: 0, end: 0 });
  const allowed = await env.adapter.runStep('dictation-online');
  assert.equal(allowed.started, true);
  assert.equal(env.doc.getElementById('tb-mic').clicked, 1);

  env.win.setSelection({ start: start + 2, end: start + 2 });
  const blocked = await env.adapter.runStep('dictation-offline');
  assert.equal(blocked.started, false);
  assert.equal(blocked.reason, 'place_caret_in_unprotected_text_first');
  assert.equal(env.doc.getElementById('tb-mic-offline').clicked, 0);
});

test('runtime navigation steps use the existing editor settings, rules, files and print controls', async () => {
  const env = makeEnv('draft');
  const routes = [
    ['open-format', 'panel-toggle'],
    ['open-ai-settings', 'set-ai'],
    ['open-files', 'files-btn'],
    ['open-voice-settings', 'tb-offline-settings'],
    ['open-torah-rules', 'tr-open-voice'],
    ['open-dictation-fixes', 'dfix-open'],
    ['print', 'print-btn']
  ];
  for (const [step, id] of routes) {
    const result = await env.adapter.runStep(step);
    assert.equal(result.started, true, step);
    assert.equal(env.doc.getElementById(id).clicked, 1, id);
  }
});

test('punctuation rules may run without the optional AI punctuation model', async () => {
  const env = makeEnv('draft');
  env.win.PunctAI = { supported: false };
  const result = await env.adapter.runStep('punctuation');
  assert.equal(result.started, true);
  assert.equal(env.doc.getElementById('pn-punct-run').clicked, 1);
});

test('niqqud does not start when its model self-test has failed', async () => {
  const env = makeEnv('draft');
  env.win.NikudAI.getInfo = async () => ({ selfTest: { ok: false } });
  const result = await env.adapter.runStep('nikud');
  assert.equal(result.started, false);
  assert.equal(result.reason, 'nikud_model_self_test_failed');
  assert.equal(env.doc.getElementById('pn-nikud-run').clicked, 0);
});


test('runtime selector contract matches the pinned read-only upstream editor snapshot', () => {
  const manifestPath = path.join(__dirname, 'editor_runtime_compatibility_manifest.json');
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  assert.equal(manifest.upstream.repository, 'netivdosIL/style-editor-models');
  assert.equal(manifest.upstream.commit, '5f6d0b6959994189b6cb6caf827240ccd3f4e120');
  assert.equal(manifest.upstream.file_blob_sha, '4ebe8d793f52c0488b56e22bc1c6f63bf39ff871');
  assert.equal(manifest.upstream.access, 'read_only_push_false');
  assert.equal(manifest.upstream.license, 'proprietary_all_rights_reserved');
  assert.deepEqual(runtime.CONTRACT, manifest.selectors);
});


test('mixed document always blocks the clear-page command, even when selection is safe', async () => {
  const env = makeEnv('draft SOURCE end');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();
  env.win.setSelection({ start: 0, end: 3 });
  const event = env.doc.dispatch('click', env.doc.getElementById('clear-page-btn'));
  assert.equal(event.defaultPrevented, true);
});

test('locked-document export is allowed only while extracted text remains unchanged', async () => {
  const env = makeEnv('exact source');
  env.adapter.setSourceMode('locked');
  const good = await env.adapter.runStep('export-word');
  assert.equal(good.started, true);
  assert.equal(env.doc.getElementById('export-btn').clicked, 1);

  env.ed.innerText = 'tampered source';
  env.ed.textContent = 'tampered source';
  const bad = await env.adapter.runStep('export-word');
  assert.equal(bad.started, false);
  assert.equal(bad.reason, 'source_integrity_locked_document_changed');
  assert.equal(env.adapter.getState().integrityBroken, true);
  assert.equal(env.doc.getElementById('export-btn').clicked, 1);
});

test('mixed-document save checks every protected source before writing', async () => {
  const env = makeEnv('draft SOURCE end');
  const start = env.ed.innerText.indexOf('SOURCE');
  env.win.setSelection({ start, end: start + 6 });
  await env.adapter.lockSelection();

  env.ed.innerText = 'draft source end';
  env.ed.textContent = 'draft source end';
  const saved = await env.adapter.runStep('save');
  assert.equal(saved.started, false);
  assert.equal(saved.reason, 'source_integrity_protected_source_was_modified');
  assert.equal(env.doc.getElementById('save-btn').clicked, 0);
});
