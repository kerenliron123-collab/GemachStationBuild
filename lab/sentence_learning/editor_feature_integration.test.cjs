'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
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

test('mixed document rejects document-wide mutating operations', () => {
  const result = integration.authorizeAction({ action: 'punctuation_apply', sourceMode: 'mixed', scope: 'document' });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'document_wide_change_blocked_for_mixed_source');
});

test('mixed document rejects mutation without verified protected ranges', () => {
  const result = integration.authorizeAction({
    action: 'proof_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 10, end: 20 }
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'protected_ranges_not_verified');
});

test('mixed document allows an authored range disjoint from verified source', () => {
  const result = integration.authorizeAction({
    action: 'punctuation_apply', sourceMode: 'mixed', scope: 'selection',
    targetRange: { start: 0, end: 8 },
    protectedRanges: [{ start: 20, end: 40 }],
    protectedRangesVerified: true,
    beforeText: 'draft text',
    afterText: 'draft text.'
  });
  assert.equal(result.allowed, true);
  assert.equal(result.verifyTextUnchanged, true);
  assert.equal(result.requiredPostcondition, 'protected_ranges_and_source_hashes_must_remain_unchanged');
});

test('mixed document blocks a target range that overlaps canonical source', () => {
  const result = integration.authorizeAction({
    action: 'nikud_apply', sourceMode: 'mixed', scope: 'paragraph',
    targetRange: { start: 15, end: 25 },
    protectedRanges: [{ start: 20, end: 40 }],
    protectedRangesVerified: true,
    beforeText: 'before',
    afterText: 'after'
  });
  assert.equal(result.allowed, false);
  assert.equal(result.reason, 'target_overlaps_protected_source');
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
