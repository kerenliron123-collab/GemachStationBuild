'use strict';

(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) {
    root.ApprovedTanachUxLCBootstrap = api;
    if (root.document) root.ApprovedTanachUxLCReady = api.install(root);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  const HOST_ID = 'approved-tanach-uxlc-retrieval-host';
  const PANEL_ID = 'approved-tanach-uxlc-retrieval-panel';
  let active = null;
  let pending = null;

  function publish(host, value) {
    const status = Object.freeze(Object.assign({
      readOnly: true,
      publisherTrainingPermission: true,
      publisherCommercialUsePermission: true,
      projectTrainingRunAuthorized: false,
      trainingDatasetCreated: false,
      trainingStarted: false,
      modelWeightsChanged: false
    }, value));
    if (host) host.ApprovedTanachUxLCStatus = status;
    return status;
  }

  function fail(host, reason) {
    publish(host, { ready: false, reason });
    return { attached: false, reason };
  }

  async function attach(host) {
    const doc = host && host.document;
    if (!doc) return fail(host, 'browser_document_required');
    if (doc.getElementById(PANEL_ID)) return fail(host, 'existing_tanach_panel_not_owned_by_addon');
    const retrieval = host.ApprovedTanachUxLCVerseRetrieval;
    const data = host.ApprovedTanachUxLCVerseData;
    const authorization = host.ApprovedTanachUxLCAuthorization;
    if (!retrieval || typeof retrieval.createRetriever !== 'function') return fail(host, 'tanach_retrieval_module_missing');
    if (!data || !Array.isArray(data.records)) return fail(host, 'tanach_verse_data_missing');
    if (!authorization) return fail(host, 'tanach_authorization_metadata_missing');
    const toolbar = doc.getElementById('toolbar');
    if (!toolbar || !toolbar.parentNode) return fail(host, 'editor_toolbar_anchor_missing');

    let retriever;
    try { retriever = retrieval.createRetriever(data, authorization, host.crypto); }
    catch (error) { return fail(host, String(error && error.message || error || 'tanach_retriever_rejected_data')); }
    const summary = retriever.summary();
    if (summary.verifiedVerses !== 23213 || summary.verifiedBooks !== 39) return fail(host, 'tanach_retriever_count_mismatch');

    const container = doc.createElement('section');
    container.id = HOST_ID;
    container.dir = 'rtl';
    container.style.cssText = 'margin:8px 0;max-width:100%';
    container.setAttribute('aria-label', 'שליפת פסוקי תנ״ך מאושרים');
    toolbar.parentNode.insertBefore(container, toolbar.nextSibling);
    const panel = retrieval.mountPanel({ document: doc, container, retriever, window: host });
    if (!panel || !panel.mounted) {
      if (container.parentNode) container.parentNode.removeChild(container);
      return fail(host, panel && panel.reason || 'tanach_panel_mount_failed');
    }

    active = { host, container, panel };
    const status = publish(host, {
      ready: true,
      verifiedBooks: summary.verifiedBooks,
      verifiedVerses: summary.verifiedVerses,
      ketivQereVerses: summary.ketivQereVerses,
      archiveSha256: authorization.archiveSha256,
      indexSha256: authorization.indexSha256
    });
    return { attached: true, summary, status };
  }

  function install(host) {
    const target = host || (typeof window !== 'undefined' ? window : null);
    if (!target || !target.document) return Promise.resolve(fail(target, 'browser_window_required'));
    if (active && active.host === target) return Promise.resolve({ attached: true, existing: true });
    if (pending) return pending;
    const run = () => attach(target).catch(error => fail(target, String(error && error.message || error)));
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
    try { delete target.ApprovedTanachUxLCStatus; } catch (e) { target.ApprovedTanachUxLCStatus = null; }
    return { removed: true };
  }

  return Object.freeze({ install, uninstall });
});
