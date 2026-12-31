'use strict';

(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) root.ApprovedSourceRetrieval = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  const REQUIRED_CHECKS = Object.freeze([
    'reference_checked', 'edition_checked', 'source_text_checked',
    'license_checked', 'attribution_checked'
  ]);
  const RECORD_TYPES = new Set([
    'approved_public_domain_source_memory',
    'approved_runtime_source_memory'
  ]);
  const LICENSE_LABELS = new Set([
    'public domain', 'public-domain', 'public_domain',
    'cc-by', 'cc-by-sa'
  ]);

  function normalizeReference(value) {
    if (typeof value !== 'string') return '';
    return value.normalize('NFC').replace(/\s+/g, ' ').trim().toLocaleLowerCase();
  }

  function deepFreeze(value) {
    if (!value || typeof value !== 'object' || Object.isFrozen(value)) return value;
    Object.freeze(value);
    for (const key of Object.keys(value)) deepFreeze(value[key]);
    return value;
  }

  async function sha256(value, cryptoProvider) {
    if (!cryptoProvider || !cryptoProvider.subtle || typeof cryptoProvider.subtle.digest !== 'function') {
      throw new Error('webcrypto_sha256_unavailable');
    }
    const digest = await cryptoProvider.subtle.digest('SHA-256', new TextEncoder().encode(value));
    return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
  }

  function recordProblems(record) {
    const problems = [];
    if (!record || typeof record !== 'object') return ['record_not_object'];
    if (!RECORD_TYPES.has(record.record_type)) problems.push('wrong_record_type');
    if (record.usage_scope !== 'read_only_exact_source_retrieval') problems.push('wrong_usage_scope');
    if (!LICENSE_LABELS.has(String(record.license || '').trim().toLocaleLowerCase())) problems.push('unsupported_license');
    if (record.record_type === 'approved_runtime_source_memory') {
      if (!record.runtime_retrieval_approved_by || !record.runtime_retrieval_approved_at ||
          !record.runtime_retrieval_approval_evidence) problems.push('runtime_approval_evidence_missing');
    }
    // Holdout/evaluation isolation is mandatory for every memory record type,
    // not only runtime records. Do not allow public-domain labels to bypass it.
    if (record.private_blind_holdout_eligible !== false || record.blind_evaluation_allowed !== false) {
      problems.push('evaluation_scope_not_locked');
    }
    if (record.runtime_retrieval_allowed !== true) problems.push('retrieval_not_allowed');
    if (record.sft_eligible !== false || record.lora_eligible !== false) problems.push('training_flag_not_locked');
    if (record.model_rewrite_approved !== false || record.model_weights_update_allowed !== false) {
      problems.push('model_change_flag_not_locked');
    }
    if (record.approval_scope !== 'exact_source_preservation_only') problems.push('wrong_approval_scope');
    if (!record.source_id || !record.approval_id || !record.reference || !record.version_title) problems.push('missing_identity_metadata');
    if (!record.source_url || !record.attribution_url) problems.push('missing_provenance_url');
    if (typeof record.source_text !== 'string' || !record.source_text) problems.push('missing_source_text');
    if (!/^[a-f0-9]{64}$/.test(String(record.source_text_sha256 || ''))) problems.push('invalid_sha256');
    if (!record.source_checks || REQUIRED_CHECKS.some(name => record.source_checks[name] !== true)) {
      problems.push('source_checks_incomplete');
    }
    if (!Array.isArray(record.reference_aliases) ||
        record.reference_aliases.some(alias => typeof alias !== 'string' || !alias.trim())) {
      problems.push('reference_aliases_invalid');
    }
    return problems;
  }

  async function createRetriever(records, cryptoProvider) {
    if (!Array.isArray(records)) throw new TypeError('approved_source_records_must_be_an_array');
    const byReference = new Map();
    const byId = new Map();
    const ambiguous = new Set();
    const accepted = [];
    const rejected = [];
    const sourceIdCounts = new Map();
    const approvalIdCounts = new Map();
    for (const candidate of records) {
      if (!candidate || typeof candidate !== 'object') continue;
      for (const [field, counts] of [
        ['source_id', sourceIdCounts],
        ['approval_id', approvalIdCounts]
      ]) {
        const identity = String(candidate[field] || '').trim();
        if (identity) counts.set(identity, (counts.get(identity) || 0) + 1);
      }
    }

    for (const candidate of records) {
      const identityProblems = [];
      if (candidate && typeof candidate === 'object') {
        const sourceId = String(candidate.source_id || '').trim();
        const approvalId = String(candidate.approval_id || '').trim();
        if (sourceId && sourceIdCounts.get(sourceId) > 1) identityProblems.push('duplicate_source_id');
        if (approvalId && approvalIdCounts.get(approvalId) > 1) identityProblems.push('duplicate_approval_id');
      }
      const problems = recordProblems(candidate).concat(identityProblems);
      if (problems.length) {
        rejected.push({ source_id: candidate && candidate.source_id || null, reasons: problems });
        continue;
      }
      const digest = await sha256(candidate.source_text, cryptoProvider);
      if (digest !== candidate.source_text_sha256) {
        rejected.push({ source_id: candidate.source_id, reasons: ['source_sha256_mismatch'] });
        continue;
      }

      const verified = deepFreeze(Object.assign({}, candidate));
      accepted.push(verified);
      byId.set(verified.source_id, verified);
      const keys = [verified.reference].concat(verified.reference_aliases).map(normalizeReference);
      for (const key of new Set(keys.filter(Boolean))) {
        if (ambiguous.has(key)) continue;
        if (byReference.has(key)) {
          byReference.delete(key);
          ambiguous.add(key);
        } else {
          byReference.set(key, verified);
        }
      }
    }

    const summary = deepFreeze({
      verifiedRecordCount: accepted.length,
      uniqueReferenceCount: byReference.size,
      ambiguousReferenceCount: ambiguous.size,
      rejectedRecordCount: rejected.length,
      trainingAuthorizedCount: 0,
      modelWeightsChanged: false
    });
    return Object.freeze({
      summary: () => summary,
      lookup: query => {
        const key = normalizeReference(query);
        if (!key) return { found: false, reason: 'empty_reference' };
        if (ambiguous.has(key)) return { found: false, reason: 'reference_ambiguous' };
        const record = byReference.get(key);
        return record ? { found: true, record } : { found: false, reason: 'exact_reference_not_found' };
      },
      lookupBySourceId: sourceId => {
        const record = byId.get(String(sourceId || ''));
        return record ? { found: true, record } : { found: false, reason: 'source_id_not_found' };
      },
      listReferences: () => Object.freeze(accepted.map(record => Object.freeze({
        reference: record.reference,
        displayReference: record.reference_aliases[0] || record.reference,
        versionTitle: record.version_title,
        license: record.license
      })))
    });
  }

  function mountPanel(options) {
    const opts = options || {};
    const doc = opts.document;
    const container = opts.container;
    const retriever = opts.retriever;
    const win = opts.window || {};
    if (!doc || typeof doc.createElement !== 'function' || !container || typeof container.appendChild !== 'function') {
      return { mounted: false, reason: 'document_and_container_required' };
    }
    if (!retriever || typeof retriever.lookup !== 'function') {
      return { mounted: false, reason: 'verified_retriever_required' };
    }
    if (doc.getElementById && doc.getElementById('approved-source-retrieval-panel')) {
      return { mounted: true, existing: true, element: doc.getElementById('approved-source-retrieval-panel') };
    }

    const panel = doc.createElement('section');
    panel.id = 'approved-source-retrieval-panel';
    panel.dir = 'rtl';
    panel.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:7px 10px;border:1px solid var(--line);border-radius:6px;max-width:100%';
    const heading = doc.createElement('strong');
    heading.textContent = 'שליפת מקור מאושר · קריאה בלבד';
    const input = doc.createElement('input');
    input.type = 'text';
    input.setAttribute('aria-label', 'מראה מקום מדויק');
    input.placeholder = 'מראה מקום מדויק, למשל אורח חיים קי״ז:ד׳';
    input.style.cssText = 'min-width:230px;max-width:100%;padding:6px;border:1px solid var(--line);border-radius:4px';
    const search = doc.createElement('button');
    search.type = 'button';
    search.textContent = 'אתר מקור';
    const copy = doc.createElement('button');
    copy.type = 'button';
    copy.textContent = 'העתק נוסח מדויק';
    copy.disabled = true;
    const status = doc.createElement('span');
    status.setAttribute('role', 'status');
    const output = doc.createElement('pre');
    output.style.cssText = 'display:none;white-space:pre-wrap;max-height:170px;overflow:auto;max-width:100%;padding:8px;border:1px solid var(--line);border-radius:4px';
    const metadata = doc.createElement('span');
    metadata.style.cssText = 'display:none;max-width:100%;font-size:12px';
    const attribution = doc.createElement('a');
    attribution.textContent = 'פרטי מקור וייחוס';
    attribution.target = '_blank';
    attribution.rel = 'noopener noreferrer';
    attribution.style.display = 'none';
    let currentText = '';

    const searchSource = () => {
      const result = retriever.lookup(input.value);
      currentText = '';
      copy.disabled = true;
      if (!result.found) {
        output.style.display = 'none';
        metadata.style.display = 'none';
        attribution.style.display = 'none';
        if (result.reason === 'reference_ambiguous') {
          status.textContent = 'נמצאו מראי מקום כפולים; השליפה נחסמה.';
        } else {
          const available = typeof retriever.listReferences === 'function'
            ? retriever.listReferences().map(item => item.displayReference || item.reference).filter(Boolean)
            : [];
          status.textContent = available.length
            ? 'לא נמצא מקור מאושר למראה המקום שהוזן. המקורות הזמינים כרגע: ' + available.join(' · ') + '.'
            : 'לא נמצא מקור מאושר למראה המקום שהוזן.';
        }
        return result;
      }
      currentText = result.record.source_text;
      output.textContent = currentText;
      output.style.display = 'block';
      metadata.textContent = result.record.reference + ' · ' + result.record.version_title + ' · ' + result.record.license;
      metadata.style.display = 'block';
      attribution.href = result.record.attribution_url;
      attribution.style.display = 'inline';
      copy.disabled = false;
      status.textContent = 'נמצא מקור מאומת. הנוסח מוצג ללא שינוי.';
      return result;
    };
    const onEnter = event => { if (event && event.key === 'Enter') searchSource(); };
    const onCopy = async () => {
      try {
        if (typeof opts.copyText === 'function') await opts.copyText(currentText);
        else if (win.navigator && win.navigator.clipboard && typeof win.navigator.clipboard.writeText === 'function') {
          await win.navigator.clipboard.writeText(currentText);
        } else {
          throw new Error('clipboard_unavailable');
        }
        status.textContent = 'הנוסח המדויק הועתק.';
      } catch (error) {
        status.textContent = 'ההעתקה אינה זמינה בדפדפן זה.';
      }
    };
    search.addEventListener('click', searchSource);
    input.addEventListener('keydown', onEnter);
    copy.addEventListener('click', onCopy);
    panel.appendChild(heading);
    panel.appendChild(input);
    panel.appendChild(search);
    panel.appendChild(copy);
    panel.appendChild(status);
    panel.appendChild(output);
    panel.appendChild(metadata);
    panel.appendChild(attribution);
    container.appendChild(panel);
    return {
      mounted: true,
      element: panel,
      search: searchSource,
      destroy() {
        search.removeEventListener('click', searchSource);
        input.removeEventListener('keydown', onEnter);
        copy.removeEventListener('click', onCopy);
        if (panel.parentNode) panel.parentNode.removeChild(panel);
      }
    };
  }

  return Object.freeze({ normalizeReference, createRetriever, mountPanel });
});
