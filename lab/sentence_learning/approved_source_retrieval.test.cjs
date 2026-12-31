'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { webcrypto } = require('node:crypto');
const retrieval = require('./approved_source_retrieval.js');
const bundledMemory = require('./approved_runtime_source_memory_data.js');

async function makeRecord(overrides) {
  const sourceText = 'אם לא שאל מטר בימות  הגשמים מחזירין אותו  אע"פ ששאל  טל אבל אם שאל מטר ולא טל אין מחזירין אותו:';
  const digest = Array.from(new Uint8Array(await webcrypto.subtle.digest(
    'SHA-256', new TextEncoder().encode(sourceText)
  )), b => b.toString(16).padStart(2, '0')).join('');
  const sourceId = (overrides && overrides.source_id) || 'shulchan_aruch-8b59fda9120fb9e9f49d';
  const approvalId = (overrides && overrides.approval_id) || `fixture-approval-${sourceId}`;
  return Object.assign({
    record_type: 'approved_runtime_source_memory',
    usage_scope: 'read_only_exact_source_retrieval',
    source_id: sourceId,
    approval_id: approvalId,
    domain: 'shulchan_aruch',
    work: 'Shulchan Arukh, Orach Chayim',
    reference: 'Shulchan Arukh, Orach Chayim 117:4',
    reference_aliases: ['אורח חיים קי״ז:ד׳', 'שולחן ערוך אורח חיים קי״ז:ד׳'],
    version_title: 'Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893',
    license: 'Public Domain',
    source_url: 'https://example.org/source.json',
    attribution_url: 'https://example.org/catalogue',
    source_text_sha256: digest,
    source_text: sourceText,
    approved_by: 'user_explicit_chat_approval',
    approved_at: '2026-12-24',
    approval_scope: 'exact_source_preservation_only',
    source_checks: {
      reference_checked: true, edition_checked: true, source_text_checked: true,
      license_checked: true, attribution_checked: true
    },
    runtime_retrieval_allowed: true,
    sft_eligible: false,
    lora_eligible: false,
    model_rewrite_approved: false,
    model_weights_update_allowed: false,
    runtime_retrieval_approved_by: 'user_explicit_chat_approval',
    runtime_retrieval_approved_at: '2026-12-29',
    runtime_retrieval_approval_evidence: 'Explicit read-only retrieval approval.',
    sft_training_excluded_by_user: false,
    public_test_overlap: false,
    private_blind_holdout_eligible: false,
    blind_evaluation_allowed: false
  }, overrides || {});
}

test('canonical reference and approved Hebrew aliases retrieve the exact source', async () => {
  const record = await makeRecord();
  const retriever = await retrieval.createRetriever([record], webcrypto);
  for (const query of [
    'Shulchan Arukh, Orach Chayim 117:4',
    '  SHULCHAN ARUKH, ORACH CHAYIM 117:4  ',
    'אורח חיים קי״ז:ד׳',
    'שולחן ערוך אורח חיים קי״ז:ד׳'
  ]) {
    const result = retriever.lookup(query);
    assert.equal(result.found, true, query);
    assert.equal(result.record.source_text, record.source_text);
  }
  assert.equal(retriever.summary().verifiedRecordCount, 1);
  assert.equal(retriever.summary().trainingAuthorizedCount, 0);
  assert.equal(retriever.summary().modelWeightsChanged, false);
  assert.deepEqual(retriever.listReferences().map(item => item.displayReference), ['אורח חיים קי״ז:ד׳']);
  assert.equal(retriever.lookup('אורח חיים קי״ז:ז׳').reason, 'exact_reference_not_found');
});

test('near matches are not guessed or returned', async () => {
  const retriever = await retrieval.createRetriever([await makeRecord()], webcrypto);
  assert.deepEqual(retriever.lookup('אורח חיים קי״ז:ה׳'), {
    found: false, reason: 'exact_reference_not_found'
  });
});

test('CC-BY and CC-BY-SA are accepted only with an exact read-only permission and attribution', async () => {
  const ccBy = await makeRecord({ source_id: 'cc-by', license: 'CC-BY' });
  const ccBySa = await makeRecord({ source_id: 'cc-by-sa', license: 'CC-BY-SA' });
  const retriever = await retrieval.createRetriever([ccBy, ccBySa], webcrypto);
  assert.equal(retriever.summary().verifiedRecordCount, 2);
  assert.equal(retriever.lookupBySourceId('cc-by').record.attribution_url, 'https://example.org/catalogue');
  assert.equal(retriever.lookupBySourceId('cc-by-sa').record.license, 'CC-BY-SA');
});

test('unsupported license, pending, training-enabled, rewrite-enabled, and evaluation-enabled rows are rejected', async () => {
  const pd = await makeRecord();
  const unsupported = await makeRecord({ source_id: 'unsupported', license: 'All Rights Reserved' });
  const pending = await makeRecord({ source_id: 'pending', runtime_retrieval_allowed: false });
  const training = await makeRecord({ source_id: 'training', sft_eligible: true });
  const rewrite = await makeRecord({ source_id: 'rewrite', model_rewrite_approved: true });
  const evaluation = await makeRecord({ source_id: 'evaluation', blind_evaluation_allowed: true });
  const retriever = await retrieval.createRetriever([pd, unsupported, pending, training, rewrite, evaluation], webcrypto);
  assert.equal(retriever.summary().verifiedRecordCount, 1);
  assert.equal(retriever.summary().rejectedRecordCount, 5);
  assert.equal(retriever.lookupBySourceId('unsupported').found, false);
});

test('a source with a mismatched SHA-256 is rejected', async () => {
  const row = await makeRecord({ source_text_sha256: '0'.repeat(64) });
  const retriever = await retrieval.createRetriever([row], webcrypto);
  assert.equal(retriever.summary().verifiedRecordCount, 0);
  assert.deepEqual(retriever.lookup(row.reference), {
    found: false, reason: 'exact_reference_not_found'
  });
});

test('conflicting reference keys are withheld instead of choosing arbitrarily', async () => {
  const one = await makeRecord();
  const two = await makeRecord({
    source_id: 'other',
    reference: 'Different canonical reference',
    reference_aliases: ['אורח חיים קי״ז:ד׳']
  });
  const retriever = await retrieval.createRetriever([one, two], webcrypto);
  assert.equal(retriever.lookup('אורח חיים קי״ז:ד׳').reason, 'reference_ambiguous');
  assert.equal(retriever.summary().ambiguousReferenceCount, 1);
});

test('public-domain records cannot opt into blind holdout or evaluation', async () => {
  const holdout = await makeRecord({
    record_type: 'approved_public_domain_source_memory',
    private_blind_holdout_eligible: true
  });
  const evaluation = await makeRecord({
    record_type: 'approved_public_domain_source_memory',
    source_id: 'public-evaluation',
    approval_id: 'public-evaluation',
    blind_evaluation_allowed: true
  });
  const retriever = await retrieval.createRetriever([holdout, evaluation], webcrypto);
  assert.equal(retriever.summary().verifiedRecordCount, 0);
  assert.equal(retriever.summary().rejectedRecordCount, 2);
  assert.equal(retriever.lookupBySourceId(holdout.source_id).found, false);
  assert.equal(retriever.lookupBySourceId(evaluation.source_id).found, false);
});

test('duplicate source or approval identities are rejected instead of overwriting lookup maps', async () => {
  const sameSourceA = await makeRecord();
  const sameSourceB = await makeRecord({
    approval_id: 'distinct-approval',
    reference: 'Different canonical source reference',
    reference_aliases: []
  });
  const sourceConflict = await retrieval.createRetriever([sameSourceA, sameSourceB], webcrypto);
  assert.equal(sourceConflict.summary().verifiedRecordCount, 0);
  assert.equal(sourceConflict.summary().rejectedRecordCount, 2);
  assert.equal(sourceConflict.lookupBySourceId(sameSourceA.source_id).found, false);

  const sameApprovalA = await makeRecord({ source_id: 'unique-source-a', approval_id: 'shared-approval' });
  const sameApprovalB = await makeRecord({
    source_id: 'unique-source-b',
    approval_id: 'shared-approval',
    reference: 'Another distinct source reference',
    reference_aliases: []
  });
  const approvalConflict = await retrieval.createRetriever([sameApprovalA, sameApprovalB], webcrypto);
  assert.equal(approvalConflict.summary().verifiedRecordCount, 0);
  assert.equal(approvalConflict.summary().rejectedRecordCount, 2);
  assert.equal(approvalConflict.lookupBySourceId('unique-source-a').found, false);
  assert.equal(approvalConflict.lookupBySourceId('unique-source-b').found, false);
});

test('retrieved records are deeply immutable', async () => {
  const retriever = await retrieval.createRetriever([await makeRecord()], webcrypto);
  const record = retriever.lookup('אורח חיים קי״ז:ד׳').record;
  assert.equal(Object.isFrozen(record), true);
  assert.equal(Object.isFrozen(record.source_checks), true);
  assert.throws(() => { record.source_text = 'changed'; }, TypeError);
});


test('committed browser memory contains only the verified approved source and is retrievable', async () => {
  const retriever = await retrieval.createRetriever(bundledMemory, webcrypto);
  const result = retriever.lookup('אורח חיים קי״ז:ד׳');
  assert.equal(retriever.summary().verifiedRecordCount, 38);
  assert.equal(result.found, true);
  assert.equal(result.record.reference, 'Shulchan Arukh, Orach Chayim 117:4');
  assert.equal(result.record.version_title, 'Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893');
  assert.equal(result.record.license, 'Public Domain');
  assert.equal(result.record.sft_eligible, false);
  assert.equal(result.record.model_weights_update_allowed, false);
  assert.equal(result.record.source_text_sha256, '30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513');
  const bava = retriever.lookup('בבא מציעא כ״ז ע״א:א׳');
  assert.equal(bava.found, true);
  assert.equal(bava.record.reference, 'Bava Metzia 27a:1');
  assert.equal(bava.record.license, 'CC-BY-SA');
  assert.equal(bava.record.source_text_sha256, '86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766');
  assert.equal(bava.record.public_test_overlap, true);
  assert.equal(bava.record.private_blind_holdout_eligible, false);
  assert.equal(bava.record.blind_evaluation_allowed, false);
  assert.equal(bava.record.sft_eligible, false);
  assert.equal(bava.record.lora_eligible, false);
  assert.equal(bava.record.model_weights_update_allowed, false);
  const torahStudy = retriever.lookup('Mishneh Torah, Torah Study 1:1');
  assert.equal(torahStudy.found, true);
  assert.equal(torahStudy.record.source_text_sha256, '77f5453bbd23cdbb6ffdd872ba6100776111f7d843e3fe659f5bd119dbf02891');
  assert.equal(torahStudy.record.runtime_retrieval_allowed, true);
  assert.equal(torahStudy.record.private_blind_holdout_eligible, false);
  assert.equal(torahStudy.record.blind_evaluation_allowed, false);
  assert.equal(torahStudy.record.sft_eligible, false);
  assert.equal(torahStudy.record.lora_eligible, false);
  assert.equal(torahStudy.record.model_weights_update_allowed, false);
  const slaves = retriever.lookup('Mishneh Torah, Slaves 1:1');
  assert.equal(slaves.found, true);
  assert.equal(slaves.record.runtime_retrieval_allowed, true);
  assert.equal(slaves.record.private_blind_holdout_eligible, false);
  const prayer = retriever.lookup('Mishneh Torah, Prayer and the Priestly Blessing 1:1');
  assert.equal(prayer.found, true);
  assert.equal(prayer.record.runtime_retrieval_allowed, true);
  assert.equal(prayer.record.blind_evaluation_allowed, false);
  const yoma = retriever.lookup('Yoma 38a:6');
  assert.equal(yoma.found, true);
  assert.equal(yoma.record.license, 'CC-BY-SA');
  assert.equal(yoma.record.runtime_retrieval_allowed, true);
  assert.equal(yoma.record.private_blind_holdout_eligible, false);
  assert.equal(yoma.record.blind_evaluation_allowed, false);
  assert.equal(retriever.summary().trainingAuthorizedCount, 0);
  assert.equal(retriever.summary().modelWeightsChanged, false);
});


test('read-only UI displays and copies the exact approved text without editing the document', async () => {
  class FakeElement {
    constructor(tagName, documentRef) {
      this.tagName = tagName;
      this.ownerDocument = documentRef;
      this.children = [];
      this.listeners = new Map();
      this.style = {};
      this.attributes = {};
      this.disabled = false;
      this.parentNode = null;
      this.textContent = '';
    }
    setAttribute(name, value) { this.attributes[name] = value; }
    appendChild(child) {
      child.parentNode = this;
      this.children.push(child);
      if (child.id) this.ownerDocument.elements.set(child.id, child);
      return child;
    }
    removeChild(child) {
      this.children = this.children.filter(item => item !== child);
      child.parentNode = null;
      if (child.id) this.ownerDocument.elements.delete(child.id);
    }
    addEventListener(name, fn) {
      const list = this.listeners.get(name) || [];
      list.push(fn);
      this.listeners.set(name, list);
    }
    removeEventListener(name, fn) {
      this.listeners.set(name, (this.listeners.get(name) || []).filter(item => item !== fn));
    }
    async dispatch(name, event) {
      const handlers = this.listeners.get(name) || [];
      const results = [];
      for (const handler of handlers) results.push(await handler(event || {}));
      return results;
    }
  }
  const documentRef = {
    elements: new Map(),
    createElement(tagName) { return new FakeElement(tagName, this); },
    getElementById(id) { return this.elements.get(id) || null; }
  };
  const container = documentRef.createElement('div');
  let copied = null;
  const record = await makeRecord();
  const retriever = await retrieval.createRetriever([record], webcrypto);
  const mounted = retrieval.mountPanel({
    document: documentRef,
    container,
    retriever,
    copyText: async text => { copied = text; }
  });
  assert.equal(mounted.mounted, true);
  const [, input, search, copy, status, output] = mounted.element.children;
  input.value = 'אורח חיים קי״ז:ד׳';
  await search.dispatch('click');
  assert.equal(output.textContent, record.source_text);
  assert.equal(copy.disabled, false);
  await copy.dispatch('click');
  assert.equal(copied, record.source_text);
  assert.match(status.textContent, /הועתק/);

  input.value = 'אורח חיים קי״ז:ז׳';
  await search.dispatch('click');
  assert.match(status.textContent, /לא נמצא מקור מאושר/);
  assert.match(status.textContent, /המקורות הזמינים כרגע: אורח חיים קי״ז:ד׳/);
  assert.equal(copy.disabled, true);

  mounted.destroy();
  assert.equal(container.children.length, 0);
});
