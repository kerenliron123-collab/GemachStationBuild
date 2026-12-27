'use strict';

/*
 * Load this add-on after the existing editor scripts.
 * It does not patch, copy, fetch, or persist the proprietary editor source.
 */
(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) {
    root.EditorRuntimeIntegrationBootstrap = api;
    if (root.document) api.install(root);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  function install(root, options) {
    const host = root || (typeof window !== 'undefined' ? window : null);
    if (!host || !host.document) return { installed: false, reason: 'browser_window_required' };
    if (host.__editorRuntimeAdapter) {
      return {
        installed: true,
        existing: true,
        adapter: host.__editorRuntimeAdapter,
        panel: host.document.getElementById('editor-integration-panel')
      };
    }
    const runtime = host.EditorRuntimeIntegration;
    const policy = host.EditorFeatureIntegration;
    if (!runtime || typeof runtime.createEditorAdapter !== 'function') {
      return { installed: false, reason: 'runtime_module_not_loaded' };
    }
    if (!policy || typeof policy.verifyMixedMutation !== 'function') {
      return { installed: false, reason: 'policy_module_not_loaded' };
    }

    const opts = options || {};
    const doc = host.document;
    let adapter = null;
    const publish = (report, panel) => {
      host.EditorIntegrationStatus = {
        installed: true,
        timestamp: new Date().toISOString(),
        compatibility: report,
        sourceProtectionMode: adapter ? adapter.getState().sourceMode : 'unavailable',
        integrityBroken: adapter ? adapter.getState().integrityBroken : false,
        panelMounted: !!panel
      };
    };
    const boot = () => {
      if (host.__editorRuntimeAdapter) return host.__editorRuntimeAdapter;
      adapter = runtime.createEditorAdapter({
        document: doc,
        window: host,
        crypto: host.crypto,
        onStatus: message => {
          if (typeof opts.onStatus === 'function') {
            try { opts.onStatus(message); } catch (e) { /* diagnostics must not break editor */ }
          }
          host.EditorIntegrationLastStatus = message;
          const statusNode = doc.getElementById('editor-integration-status');
          if (statusNode && message && message.message) statusNode.textContent = message.message;
        }
      });
      const report = adapter.inspect();
      if (!report.compatible) {
        host.EditorIntegrationStatus = { installed: false, reason: 'editor_not_compatible', compatibility: report };
        adapter.destroy();
        adapter = null;
        return null;
      }
      const panel = adapter.mountPanel();
      if (!panel) {
        host.EditorIntegrationStatus = { installed: false, reason: 'integration_panel_mount_failed', compatibility: report };
        adapter.destroy();
        adapter = null;
        return null;
      }
      host.__editorRuntimeAdapter = adapter;
      publish(report, panel);
      return adapter;
    };

    if (doc.readyState === 'loading') {
      const onReady = () => {
        doc.removeEventListener('DOMContentLoaded', onReady, false);
        boot();
      };
      doc.addEventListener('DOMContentLoaded', onReady, false);
      return { installed: false, scheduled: true, reason: 'waiting_for_dom_content_loaded' };
    }
    const result = boot();
    return result
      ? { installed: true, existing: false, adapter: result, panel: doc.getElementById('editor-integration-panel') }
      : { installed: false, reason: (host.EditorIntegrationStatus || {}).reason || 'integration_boot_failed' };
  }

  function uninstall(root) {
    const host = root || (typeof window !== 'undefined' ? window : null);
    if (!host) return { removed: false, reason: 'browser_window_required' };
    const adapter = host.__editorRuntimeAdapter;
    if (adapter && typeof adapter.destroy === 'function') adapter.destroy();
    try { delete host.__editorRuntimeAdapter; } catch (e) { host.__editorRuntimeAdapter = null; }
    try { delete host.EditorIntegrationStatus; } catch (e) { host.EditorIntegrationStatus = null; }
    return { removed: !!adapter };
  }

  return Object.freeze({ install, uninstall });
});
