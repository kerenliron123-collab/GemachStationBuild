'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { webcrypto } = require('node:crypto');
const retrieval = require('./approved_source_retrieval.js');
const bundledMemory = require('./approved_pd_source_memory_data.js');

async function makeRecord(overrides) {
  const sourceText = 'אם לא שאל מטר בימות  הגשמים מחזירין אותו  אע"פ ששאל  טל אבל אם שאל מטר ולא טל אין מחזירין אותו:';
  const digest = Array.from(new Uint8Array(await webcrypto.subtle.digest(
    'SHA-256', new TextEncoder().encode(sourceText)
  )), b => b.toString(16).padStart(2, '0')).join('');
  return Object.assign({
    record_type: 'approved_public_domain_source_memory',
    usage_scope: 'read_only_exact_source_retrieval',
    source_id: 'shulchan_aruch-8b59fda9120fb9e9f49d',
    approval_id: 'human-source-preservation-source-preservation-shulchan_aruch-8b59fda9120fb9e9',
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
    model_weights_update_allowed: false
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
});

test('near matches are not guessed or returned', async () => {
  const retriever = await retrieval.createRetriever([await makeRecord()], webcrypto);
  assert.deepEqual(retriever.lookup('אורח חיים קי״ז:ה׳'), {
    found: false, reason: 'exact_reference_not_found'
  });
});

test('non-PD, pending, training-enabled, and rewrite-enabled rows are rejected', async () => {
  const pd = await makeRecord();
  const cc = await makeRecord({ source_id: 'cc', license: 'CC-BY-SA' });
  const pending = await makeRecord({ source_id: 'pending', runtime_retrieval_allowed: false });
  const training = await makeRecord({ source_id: 'training', sft_eligible: true });
  const rewrite = await makeRecord({ source_id: 'rewrite', model_rewrite_approved: true });
  const retriever = await retrieval.createRetriever([pd, cc, pending, training, rewrite], webcrypto);
  assert.equal(retriever.summary().verifiedRecordCount, 1);
  assert.equal(retriever.summary().rejectedRecordCount, 4);
  assert.equal(retriever.lookupBySourceId('cc').found, false);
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
  assert.equal(retriever.summary().verifiedRecordCount, 1);
  assert.equal(result.found, true);
  assert.equal(result.record.reference, 'Shulchan Arukh, Orach Chayim 117:4');
  assert.equal(result.record.version_title, 'Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893');
  assert.equal(result.record.license, 'Public Domain');
  assert.equal(result.record.sft_eligible, false);
  assert.equal(result.record.model_weights_update_allowed, false);
  assert.equal(result.record.source_text_sha256, '30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513');
});
