'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { webcrypto } = require('node:crypto');
const integration = require('./editor_feature_integration.js');

test('known read-only checks are available on verified exact source', () => {
  for (const action of ['spelling_scan', 'torah_terms_scan', 'proof_suggest', 'read_aloud', 'open_reference', 'copy_exact_source']) {
    assert.equal(integration.authorizeAction({ action, sourceMode: 'verified-exact' }).allowed, true, action);
  }
});

test('content-changing actions are blocked on verified exact source', () => {
  for (const action of ['dictation_corrections', 'glossary_replace', 'proof_apply', 'punctuation_apply', 'nikud_apply', 'manual_text_edit', 'paste_transform', 'clear_document']) {
    const result = integration.authorizeAction({ action, sourceMode: 'verified-exact' });
    assert.equal(result.allowed, false, action);
    assert.equal(result.reason, 'verified_source_is_read_only', action);
  }
});

test('visual formatting and export on exact source require an unchanged extracted text postcondition', () => {
  for (const action of ['visual_format', 'save_document', 'export_word', 'print_document']) {
    const result = integration.authorizeAction({ action, sourceMode: 'verified-exact' });
    assert.equal(result.allowed, true, action);
    assert.equal(result.verifyTextUnchanged, true, action);
    assert.equal(result.requiredPostcondition, 'extracted_text_must_match_verified_source_exactly');
  }
});

test('mixed document rejects document-wide mutating operations', async () => {
  const beforeText = 'draft SOURCE after';
  const start = beforeText.indexOf('SOURCE');
  const protectedRanges = [await makeRange(beforeText, start, start + 6)];
  const result = await integration.authorizeMixedAction({
    action: 'punctuation_apply', sourceMode: 'mixed', scope: 'document',
    targetRange: { start: 0, end: beforeText.length }, beforeText, protectedRanges
  }, webcrypto);
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'document_wide_change_blocked_for_mixed_source');
});

test('mixed document rejects mutation without verified protected ranges', async () => {
  const result = await integration.authorizeMixedAction({
    action: 'proof_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 5 }, beforeText: 'draft text', protectedRanges: []
  }, webcrypto);
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'protected_ranges_missing');
});

test('mixed document refuses a caller-supplied verification boolean', () => {
  const result = integration.authorizeAction({
    action: 'punctuation_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 8 },
    protectedRanges: [{ start: 20, end: 40 }],
    protectedRangesVerified: true,
    beforeText: 'draft text',
    afterText: 'draft text.'
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'mixed_requires_crypto_verified_guard');
});

test('mixed document blocks the legacy sync authorization path', () => {
  const result = integration.authorizeAction({
    action: 'nikud_apply', sourceMode: 'mixed', scope: 'paragraph',
    targetRange: { start: 15, end: 25 },
    protectedRanges: [{ start: 20, end: 40 }],
    protectedRangesVerified: true,
    beforeText: 'before',
    afterText: 'after'
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'mixed_requires_crypto_verified_guard');
});

test('Torah terminology tools are disabled in general text mode', () => {
  const result = integration.authorizeAction({
    action: 'torah_terms_scan', textProfile: 'general', sourceMode: 'editable'
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'torah_feature_disabled_in_general_mode');
});

test('unknown actions fail closed', () => {
  assert.equal(integration.authorizeAction({ action: 'rewrite_everything' }).reason, 'unknown_action');
});

test('proofing operations signal that human review is required', () => {
  const result = integration.authorizeAction({ action: 'proof_apply', sourceMode: 'editable' });
  assert.equal(result.allowed, true);
  assert.equal(result.requiresHumanReview, true);
});

test('text integrity check requires exact JavaScript string equality', () => {
  assert.deepEqual(integration.verifyTextUnchanged('אבג', 'אבג'), { passed: true, reason: 'exact_text_unchanged' });
  assert.deepEqual(integration.verifyTextUnchanged('אבג', 'אבג '), { passed: false, reason: 'extracted_text_changed' });
  assert.deepEqual(integration.verifyTextUnchanged('בְּ', 'ב'), { passed: false, reason: 'extracted_text_changed' });
});

test('workflow plan keeps online and offline dictation mutually exclusive', () => {
  const online = integration.buildWorkflowPlan({ inputMode: 'voice-online', textProfile: 'torah' });
  const offline = integration.buildWorkflowPlan({ inputMode: 'voice-offline', textProfile: 'general' });
  assert.deepEqual(online.plan[1].controls, ['#tb-mic']);
  assert.deepEqual(offline.plan[1].controls, ['#tb-mic-offline', '#tb-offline-settings']);
  assert.equal(offline.plan[0].editorMode, 'regular');
});

test('workflow plan separates spelling/proofing from punctuation/niqqud', () => {
  const plan = integration.buildWorkflowPlan({
    inputMode: 'keyboard', textProfile: 'torah',
    tools: { spelling: true, terms: true, proof: true, punctuation: true, nikud: true }
  });
  const checks = plan.plan.find(x => x.step === 'run_spelling_terms_proof');
  const punctuation = plan.plan.find(x => x.step === 'run_punctuation_and_nikud_separately');
  assert.deepEqual(checks.controls, ['#chk-spell', '#chk-terms', '#chk-proof', '#chk-run-all']);
  assert.deepEqual(punctuation.controls, ['#pn-open', '#chk-punct-run', '#chk-nikud-run', '#pn-run-all']);
  assert.equal(checks.note.includes('אינו מפעיל פיסוק או ניקוד'), true);
});

test('verified source workflow never schedules text-changing review passes', () => {
  const plan = integration.buildWorkflowPlan({ sourceMode: 'verified-exact', inputMode: 'keyboard' });
  assert.equal(plan.plan.some(x => x.step === 'run_spelling_terms_proof'), false);
  assert.equal(plan.plan.some(x => x.step === 'run_punctuation_and_nikud_separately'), false);
  assert.equal(plan.plan.some(x => x.step === 'inspect_without_changing_source'), true);
});

test('mixed document plan requires exact range anchoring before review', () => {
  const plan = integration.buildWorkflowPlan({ sourceMode: 'mixed', selectionOnly: true });
  assert.equal(plan.plan[0].step, 'verify_protected_source_ranges');
});


test('clear document is blocked for mixed content even when a selection is supplied', () => {
  const result = integration.authorizeAction({
    action: 'clear_document', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 5 },
    protectedRanges: [{ start: 20, end: 40 }],
    protectedRangesVerified: true,
    beforeText: 'before',
    afterText: ''
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'clear_document_blocked_for_mixed_source');
});


async function makeRange(text, start, end) {
  return integration.createProtectedRange(text, { start, end }, webcrypto);
}

test('protected source ranges carry SHA-256 of exact Unicode text', async () => {
  const text = 'טיוטה לפני בְּרֵאשִׁית מקור אחרי';
  const start = text.indexOf('בְּרֵאשִׁית');
  const end = start + 'בְּרֵאשִׁית'.length;
  const range = await makeRange(text, start, end);
  assert.equal(range.expectedText, 'בְּרֵאשִׁית');
  assert.match(range.sha256, /^[a-f0-9]{64}$/);
  assert.deepEqual(await integration.verifyProtectedRanges(text, [range], webcrypto), {
    allowed: true, reason: 'protected_ranges_hash_verified', protectedRanges: [range]
  });
});

test('protected ranges reject text mismatch and forged hashes', async () => {
  const text = 'לפני מקור אחרי';
  const range = await makeRange(text, 5, 9);
  assert.equal((await integration.verifyProtectedRanges('לפני שונה אחרי', [range], webcrypto)).reason, 'protected_source_text_mismatch');
  const forged = Object.assign({}, range, { sha256: '0'.repeat(64) });
  assert.equal((await integration.verifyProtectedRanges(text, [forged], webcrypto)).reason, 'protected_source_hash_mismatch');
});

test('protected ranges reject overlapping, empty, and out-of-bounds anchors', async () => {
  const text = 'abcdefghij';
  const one = await makeRange(text, 1, 5);
  const two = await makeRange(text, 4, 8);
  assert.equal((await integration.verifyProtectedRanges(text, [one, two], webcrypto)).reason, 'protected_ranges_overlap');
  assert.equal((await integration.createProtectedRange(text, { start: 2, end: 2 }, webcrypto).catch(e => e.message)), 'invalid_protected_range');
  assert.equal((await integration.verifyProtectedRanges(text, [{ start: 8, end: 12, expectedText: 'xx', sha256: 'a'.repeat(64) }], webcrypto)).reason, 'invalid_protected_range');
});

test('protected source validation fails closed without WebCrypto', async () => {
  const range = await makeRange('source here', 0, 6);
  assert.equal((await integration.verifyProtectedRanges('source here', [range], null)).reason, 'webcrypto_unavailable');
});

test('Myers diff detects multiple separated changes with original and new offsets', () => {
  const changes = integration.computeTextChanges('foo SOURCE bar', 'FOO SOURCE BAZ');
  assert.deepEqual(changes, [
    { oldStart: 0, oldEnd: 3, newStart: 0, newEnd: 3 },
    { oldStart: 11, oldEnd: 14, newStart: 11, newEnd: 14 }
  ]);
});

test('Myers diff treats niqqud and punctuation as real exact-text changes', () => {
  const marks = integration.computeTextChanges('בְּרֵאשִׁית׃', 'בראשית׃');
  assert.equal(marks.length, 3);
  assert.ok(marks.every(x => x.oldEnd > x.oldStart && x.newEnd === x.newStart));
  assert.deepEqual(integration.computeTextChanges('מִשְׁנָה א׳:', 'מִשְׁנָה א׳.'), [
    { oldStart: 11, oldEnd: 12, newStart: 11, newEnd: 12 }
  ]);
});

test('Myers diff enforces a bounded complexity budget and fails closed', () => {
  assert.throws(() => integration.computeTextChanges('a'.repeat(100), 'b'.repeat(100), { maxEditDistance: 5 }), /diff_complexity_limit_exceeded/);
  assert.throws(() => integration.computeTextChanges('a'.repeat(20), 'b'.repeat(20), { maxTextLength: 10 }), /diff_text_limit_exceeded/);
});

test('mixed authorization accepts a selected user range only after exact source hash validation', async () => {
  const beforeText = 'טיוטת משתמש כאן | מקור תורני מדויק | המשך טיוטה';
  const start = beforeText.indexOf('מקור תורני מדויק');
  const protectedRanges = [await makeRange(beforeText, start, start + 'מקור תורני מדויק'.length)];
  const result = await integration.authorizeMixedAction({
    action: 'punctuation_apply', sourceMode: 'mixed', textProfile: 'torah',
    scope: 'selection', targetRange: { start: 0, end: 18 },
    beforeText, protectedRanges
  }, webcrypto);
  assert.equal(result.allowed, true);
  assert.equal(result.reason, 'editable_range_is_disjoint_from_hash_verified_source');
});

test('mixed authorization rejects missing source hash, whole-document actions and clear', async () => {
  const beforeText = 'authored SOURCE authored';
  const protectedRanges = [await makeRange(beforeText, 9, 15)];
  const missing = Object.assign({}, protectedRanges[0], { sha256: undefined });
  assert.equal((await integration.authorizeMixedAction({
    action: 'proof_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 5 }, beforeText, protectedRanges: [missing]
  }, webcrypto)).reason, 'protected_source_hash_missing');
  assert.equal((await integration.authorizeMixedAction({
    action: 'punctuation_apply', sourceMode: 'mixed', scope: 'document',
    targetRange: { start: 0, end: beforeText.length }, beforeText, protectedRanges
  }, webcrypto)).reason, 'document_wide_change_blocked_for_mixed_source');
  assert.equal((await integration.authorizeMixedAction({
    action: 'clear_document', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 5 }, beforeText, protectedRanges
  }, webcrypto)).reason, 'clear_document_blocked_for_mixed_source');
});

test('mixed authorization rejects target selections overlapping protected source', async () => {
  const beforeText = 'before SOURCE after';
  const start = beforeText.indexOf('SOURCE');
  const protectedRanges = [await makeRange(beforeText, start, start + 6)];
  const result = await integration.authorizeMixedAction({
    action: 'nikud_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: start + 1, end: start + 4 }, beforeText, protectedRanges
  }, webcrypto);
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'target_overlaps_protected_source');
});

test('mixed mutation verification permits edits on both sides and re-anchors protected source', async () => {
  const beforeText = 'first authored | EXACT SOURCE | last authored';
  const start = beforeText.indexOf('EXACT SOURCE');
  const protectedRanges = [await makeRange(beforeText, start, start + 12)];
  const afterText = 'FIRST authored! | EXACT SOURCE | LAST authored.';
  const result = await integration.verifyMixedMutation({ beforeText, afterText, protectedRanges }, webcrypto);
  assert.equal(result.allowed, true);
  assert.equal(result.reason, 'all_protected_sources_remain_byte_exact');
  assert.equal(result.protectedRanges[0].expectedText, 'EXACT SOURCE');
  assert.equal(afterText.slice(result.protectedRanges[0].start, result.protectedRanges[0].end), 'EXACT SOURCE');
  assert.ok(result.changes.length >= 2);
});

test('mixed mutation verification blocks character, niqqud, punctuation and truncation changes inside source', async () => {
  const beforeText = 'draft | בְּרֵאשִׁית בָּרָא׃ | end';
  const source = 'בְּרֵאשִׁית בָּרָא׃';
  const start = beforeText.indexOf(source);
  const protectedRanges = [await makeRange(beforeText, start, start + source.length)];
  for (const afterText of [
    beforeText.replace('בְּרֵאשִׁית', 'בראשית'),
    beforeText.replace('׃', ':'),
    beforeText.replace(source, 'בְּרֵאשִׁית'),
    beforeText.replace('בָּרָא', 'בָּרָא בְּ')
  ]) {
    const result = await integration.verifyMixedMutation({ beforeText, afterText, protectedRanges }, webcrypto);
    assert.equal(result.allowed, false);
    assert.equal(result.reason, 'protected_source_was_modified');
  }
});

test('mixed mutation verification blocks insertions at protected boundaries', async () => {
  const beforeText = 'AA SOURCE ZZ';
  const start = beforeText.indexOf('SOURCE');
  const protectedRanges = [await makeRange(beforeText, start, start + 6)];
  const result = await integration.verifyMixedMutation({
    beforeText, afterText: 'AA xSOURCE ZZ', protectedRanges
  }, webcrypto);
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'protected_source_was_modified');
});

test('mixed mutation verification allows deletions before source and shifts its anchor', async () => {
  const beforeText = 'remove this | KEEP THIS SOURCE | end';
  const start = beforeText.indexOf('KEEP THIS SOURCE');
  const protectedRanges = [await makeRange(beforeText, start, start + 16)];
  const afterText = 'remove | KEEP THIS SOURCE | end';
  const result = await integration.verifyMixedMutation({ beforeText, afterText, protectedRanges }, webcrypto);
  assert.equal(result.allowed, true);
  assert.equal(result.protectedRanges[0].start, afterText.indexOf('KEEP THIS SOURCE'));
});

test('mixed mutation verification requires the exact same source hash after offset remapping', async () => {
  const beforeText = 'head | protected text | tail';
  const start = beforeText.indexOf('protected text');
  const protectedRanges = [await makeRange(beforeText, start, start + 14)];
  const result = await integration.verifyMixedMutation({
    beforeText, afterText: 'longer head | protected text | tail', protectedRanges
  }, webcrypto);
  assert.equal(result.allowed, true);
  assert.equal(result.protectedRanges[0].start, 'longer head | '.length);
});

test('two protected source passages remain independently anchored', async () => {
  const beforeText = 'draft A | SOURCE ONE | draft B | SOURCE TWO | end';
  const one = beforeText.indexOf('SOURCE ONE');
  const two = beforeText.indexOf('SOURCE TWO');
  const protectedRanges = [
    await makeRange(beforeText, one, one + 10),
    await makeRange(beforeText, two, two + 10)
  ];
  const afterText = 'DRAFT A | SOURCE ONE | draft B expanded | SOURCE TWO | END';
  const result = await integration.verifyMixedMutation({ beforeText, afterText, protectedRanges }, webcrypto);
  assert.equal(result.allowed, true);
  assert.equal(result.protectedRanges.length, 2);
  assert.equal(afterText.slice(result.protectedRanges[1].start, result.protectedRanges[1].end), 'SOURCE TWO');
});

test('mixed verification fails closed when protected source is already corrupted before operation', async () => {
  const beforeText = 'head SOURCE tail';
  const range = await makeRange(beforeText, 5, 11);
  assert.equal((await integration.verifyMixedMutation({
    beforeText: 'head source tail', afterText: 'head source! tail', protectedRanges: [range]
  }, webcrypto)).reason, 'protected_source_text_mismatch');
});
