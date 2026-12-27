'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const bootstrap = require('./editor_runtime_integration_bootstrap.js');

class Target {
  constructor() { this.listeners = new Map(); }
  addEventListener(name, fn) {
    const list = this.listeners.get(name) || [];
    list.push(fn);
    this.listeners.set(name, list);
  }
  removeEventListener(name, fn) {
    this.listeners.set(name, (this.listeners.get(name) || []).filter(x => x !== fn));
  }
}

function makeHost() {
  const document = new Target();
  const editor = {};
  const toolbar = {};
  let panel = null;
  document.readyState = 'complete';
  document.getElementById = id => id === 'editor' ? editor : id === 'toolbar' ? toolbar :
    id === 'editor-integration-panel' ? panel : null;
  const adapter = {
    inspect() { return { compatible: true, features: { editor: true } }; },
    mountPanel() { panel = { id: 'editor-integration-panel' }; return panel; },
    destroy() { this.destroyed = true; },
    getState() { return { sourceMode: 'editable', integrityBroken: false }; }
  };
  const host = {
    document,
    crypto: {},
    EditorFeatureIntegration: { verifyMixedMutation() {} },
    EditorRuntimeIntegration: { createEditorAdapter() { return adapter; } }
  };
  return { host, adapter, document, panel: () => panel };
}

test('bootstrap installs after editor scripts and mounts one integrated panel', () => {
  const env = makeHost();
  const result = bootstrap.install(env.host);
  assert.equal(result.installed, true);
  assert.equal(result.existing, false);
  assert.equal(result.adapter, env.adapter);
  assert.equal(env.host.__editorRuntimeAdapter, env.adapter);
  assert.equal(env.host.EditorIntegrationStatus.installed, true);
  assert.equal(env.host.EditorIntegrationStatus.panelMounted, true);
  assert.equal(result.panel, env.panel());
});

test('bootstrap is idempotent and does not create duplicate adapters', () => {
  const env = makeHost();
  const first = bootstrap.install(env.host);
  const second = bootstrap.install(env.host);
  assert.equal(first.installed, true);
  assert.equal(second.installed, true);
  assert.equal(second.existing, true);
  assert.equal(second.adapter, env.adapter);
});

test('bootstrap fails closed when its runtime module is not loaded', () => {
  const env = makeHost();
  delete env.host.EditorRuntimeIntegration;
  const result = bootstrap.install(env.host);
  assert.deepEqual(result, { installed: false, reason: 'runtime_module_not_loaded' });
  assert.equal(env.host.__editorRuntimeAdapter, undefined);
});

test('bootstrap waits for DOM readiness instead of attaching to a partial page', () => {
  const env = makeHost();
  env.document.readyState = 'loading';
  const result = bootstrap.install(env.host);
  assert.equal(result.scheduled, true);
  assert.equal(result.reason, 'waiting_for_dom_content_loaded');
  assert.equal(env.host.__editorRuntimeAdapter, undefined);
});

test('bootstrap uninstall removes adapter and its owned panel', () => {
  const env = makeHost();
  bootstrap.install(env.host);
  const result = bootstrap.uninstall(env.host);
  assert.deepEqual(result, { removed: true });
  assert.equal(env.adapter.destroyed, true);
  assert.equal(env.host.__editorRuntimeAdapter, undefined);
  assert.equal(env.host.EditorIntegrationStatus, undefined);
});


test('approved Public Domain source memory can attach after the runtime panel is mounted', async () => {
  const env = makeHost();
  bootstrap.install(env.host);
  const attached = [];
  env.adapter.mountApprovedSourcePanel = (module, retriever) => {
    attached.push({ module, retriever });
    return { mounted: true };
  };
  env.host.ApprovedSourceRetrieval = {
    async createRetriever(records) {
      assert.equal(records.length, 1);
      return {
        summary() {
          return { verifiedRecordCount: 1, uniqueReferenceCount: 3, rejectedRecordCount: 0 };
        }
      };
    }
  };
  const result = await bootstrap.attachApprovedSourceMemory(env.host, [{ source_id: 'approved-only' }]);
  assert.equal(result.attached, true);
  assert.equal(result.summary.verifiedRecordCount, 1);
  assert.equal(attached.length, 1);
  assert.equal(env.host.EditorIntegrationStatus.approvedSourceRetrieval.trainingAuthorized, 0);
});
