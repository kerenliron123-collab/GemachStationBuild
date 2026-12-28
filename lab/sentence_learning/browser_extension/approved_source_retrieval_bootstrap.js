'use strict';

/*
 * Minimal read-only bootstrap.
 * It reads only the toolbar as an insertion anchor and never reads or changes
 * the editor's text, settings, selection, listeners, or save state.
 */
(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) {
    root.ApprovedSourceRetrievalBootstrap = api;
    if (root.document) root.ApprovedSourceRetrievalReady = api.install(root);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  const HOST_ID = 'approved-source-retrieval-host';
  const PANEL_ID = 'approved-source-retrieval-panel';
  let active = null;
  let pending = null;

  function publish(host, value) {
    if (host) {
      host.ApprovedSourceRetrievalStatus = Object.freeze(Object.assign({
        trainingAuthorized: 0,
        modelWeightsChanged: false,
        readOnly: true
      }, value));
    }
    return value;
  }

  function fail(host, reason) {
    publish(host, { ready: false, reason });
    return { attached: false, reason };
  }

  async function attach(host, options) {
    const doc = host && host.document;
    if (!doc) return fail(host, 'browser_document_required');

    const retrieval = host.ApprovedSourceRetrieval;
    if (!retrieval || typeof retrieval.createRetriever !== 'function' ||
        typeof retrieval.mountPanel !== 'function') {
      return fail(host, 'approved_source_retrieval_module_missing');
    }

    const opts = options || {};
    const records = Array.isArray(opts.records) ? opts.records : host.ApprovedPdSourceMemory;
    if (!Array.isArray(records)) return fail(host, 'approved_source_memory_data_missing');

    if (doc.getElementById(PANEL_ID)) return fail(host, 'existing_panel_not_owned_by_addon');

    const toolbar = doc.getElementById('toolbar');
    if (!toolbar || !toolbar.parentNode) return fail(host, 'editor_toolbar_anchor_missing');

    const retriever = await retrieval.createRetriever(records, host.crypto);
    const summary = retriever.summary();
    if (!summary.verifiedRecordCount) return fail(host, 'no_verified_public_domain_sources');

    const container = doc.createElement('section');
    container.id = HOST_ID;
    container.dir = 'rtl';
    container.setAttribute('aria-label', 'שליפת מקורות מאושרים');
    container.style.cssText = 'margin:8px 0;max-width:100%';
    toolbar.parentNode.insertBefore(container, toolbar.nextSibling);

    const panel = retrieval.mountPanel({
      document: doc,
      container,
      retriever,
      window: host
    });
    if (!panel || !panel.mounted) {
      if (container.parentNode) container.parentNode.removeChild(container);
      return fail(host, panel && panel.reason || 'approved_source_panel_mount_failed');
    }

    active = { host, container, panel };
    const status = publish(host, {
      ready: true,
      verifiedSources: summary.verifiedRecordCount,
      exactReferences: summary.uniqueReferenceCount,
      ambiguousReferences: summary.ambiguousReferenceCount,
      rejectedRecords: summary.rejectedRecordCount
    });
    return { attached: true, summary, status };
  }

  function install(host, options) {
    const target = host || (typeof window !== 'undefined' ? window : null);
    if (!target || !target.document) return Promise.resolve(fail(target, 'browser_window_required'));
    if (active && active.host === target) return Promise.resolve({ attached: true, existing: true });
    if (pending) return pending;

    const run = () => attach(target, options).catch(error =>
      fail(target, String(error && error.message || error || 'approved_source_attach_failed'))
    );
    if (target.document.readyState === 'loading') {
      pending = new Promise(resolve => {
        target.document.addEventListener('DOMContentLoaded', () => resolve(run()), { once: true });
      }).finally(() => { pending = null; });
    } else {
      pending = run().finally(() => { pending = null; });
    }
    return pending;
  }

  function uninstall(host) {
    const target = host || (typeof window !== 'undefined' ? window : null);
    if (!active || active.host !== target) return { removed: false };
    try { active.panel.destroy(); } catch (e) { /* optional cleanup */ }
    if (active.container.parentNode) active.container.parentNode.removeChild(active.container);
    active = null;
    try { delete target.ApprovedSourceRetrievalStatus; } catch (e) {
      target.ApprovedSourceRetrievalStatus = null;
    }
    return { removed: true };
  }

  return Object.freeze({ install, uninstall });
});
