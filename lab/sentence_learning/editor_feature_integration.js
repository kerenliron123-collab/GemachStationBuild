'use strict';

/*
 * Research-only integration policy for the existing Hebrew editor.
 * This module does not attach to the editor DOM, change text, persist data,
 * call models, or claim a production integration. It provides fail-closed
 * decisions for a future authorized integration.
 */
(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) root.EditorFeatureIntegration = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  const EDITOR_TEXT_MODES = Object.freeze(['torani', 'regular']);
  const SOURCE_MODES = Object.freeze(['editable', 'verified-exact', 'mixed']);
  const INPUT_MODES = Object.freeze(['keyboard', 'voice-online', 'voice-offline']);

  const ACTIONS = Object.freeze({
    spelling_scan: { mutatesText: false, selector: '#chk-spell', description: 'בדיקת איות וסימון בלבד' },
    torah_terms_scan: { mutatesText: false, torahOnly: true, selector: '#chk-terms', description: 'בדיקת מונחים תורניים' },
    proof_suggest: { mutatesText: false, selector: '#chk-proof', description: 'הצעות הגהה וסימון חשדות' },
    punctuation_suggest: { mutatesText: false, selector: '#chk-punct-run', description: 'הצעת פיסוק, ללא שינוי אוטומטי' },
    nikud_suggest: { mutatesText: false, selector: '#chk-nikud-run', description: 'הצעת ניקוד, ללא אישור אוטומטי' },
    read_aloud: { mutatesText: false, selector: '#tb-tts', description: 'הקראת טקסט' },
    open_reference: { mutatesText: false, description: 'פתיחת מקור וייחוס' },
    copy_exact_source: { mutatesText: false, description: 'העתקת נוסח המקור' },
    save_document: { mutatesText: false, selector: '#save-btn', verifyAfter: true, description: 'שמירה' },
    export_word: { mutatesText: false, selector: '#export-btn', verifyAfter: true, description: 'ייצוא ל-Word' },
    print_document: { mutatesText: false, selector: '#print-btn', verifyAfter: true, description: 'הדפסה' },
    visual_format: { mutatesText: false, verifyAfter: true, description: 'עיצוב חזותי בלבד; יש לוודא שהטקסט המחולץ לא השתנה' },

    dictation_corrections: { mutatesText: true, torahOnly: true, selector: '#voice-terms, #voice-spell, #voice-alef', description: 'המרות ותיקונים בהכתבה' },
    personal_dictation_learning: { mutatesText: true, selector: '#voice-learn, #dfix-open', description: 'שמירת תיקון אישי במילון ההכתבה המקומי' },
    glossary_replace: { mutatesText: true, torahOnly: true, selector: '#chk-terms', description: 'החלפת מונחים לפי מילון העורך' },
    abbreviation_replace: { mutatesText: true, torahOnly: true, description: 'המרת ראשי תיבות וכללי כתיב' },
    proof_apply: { mutatesText: true, selector: '#chk-run-all', humanReview: true, description: 'החלת תיקוני הגהה לאחר סקירה ואישור' },
    punctuation_apply: { mutatesText: true, selector: '#pn-run-all', description: 'החלת פיסוק' },
    nikud_apply: { mutatesText: true, selector: '#pn-run-all', humanReview: true, description: 'החלת ניקוד לאחר סקירת ההצעות' },
    manual_text_edit: { mutatesText: true, selector: '#editor', description: 'עריכת טקסט ידנית' },
    paste_transform: { mutatesText: true, description: 'הדבקה עם שינויי עיצוב/ניקוי' },
    clear_document: { mutatesText: true, selector: '#clear-page-btn', description: 'ניקוי המסמך' }
  });

  const READ_ONLY_ACTIONS = new Set(Object.keys(ACTIONS).filter(k => !ACTIONS[k].mutatesText));
  const BLOCKED_EXACT_SOURCE_ACTIONS = new Set(Object.keys(ACTIONS).filter(k => ACTIONS[k].mutatesText));

  function fail(reason, extra) {
    return Object.assign({ allowed: false, reason, requiresHumanReview: false, verifyTextUnchanged: false }, extra || {});
  }

  function validRange(range) {
    return !!range && Number.isInteger(range.start) && Number.isInteger(range.end) &&
      range.start >= 0 && range.end > range.start;
  }

  function overlaps(a, b) {
    return a.start < b.end && b.start < a.end;
  }

  function authorizeAction(request) {
    const r = request || {};
    const action = r.action;
    const definition = ACTIONS[action];
    if (!definition) return fail('unknown_action');
    const textProfile = r.textProfile || 'torah';
    const sourceMode = r.sourceMode || 'editable';
    const scope = r.scope || 'document';
    if (!['torah', 'general'].includes(textProfile)) return fail('invalid_text_profile');
    if (!SOURCE_MODES.includes(sourceMode)) return fail('invalid_source_mode');
    if (!['document', 'selection', 'paragraph'].includes(scope)) return fail('invalid_scope');
    if (definition.torahOnly && textProfile !== 'torah') return fail('torah_feature_disabled_in_general_mode');

    if (sourceMode === 'verified-exact') {
      if (BLOCKED_EXACT_SOURCE_ACTIONS.has(action)) {
        return fail('verified_source_is_read_only', { protectedText: true });
      }
      return {
        allowed: true,
        reason: 'read_only_or_visual_operation',
        requiresHumanReview: false,
        verifyTextUnchanged: !!definition.verifyAfter,
        requiredPostcondition: definition.verifyAfter ? 'extracted_text_must_match_verified_source_exactly' : null
      };
    }

    if (sourceMode === 'mixed' && definition.mutatesText) {
      if (action === 'clear_document') return fail('clear_document_blocked_for_mixed_source');
      if (scope === 'document') return fail('document_wide_change_blocked_for_mixed_source');
      if (!validRange(r.targetRange)) return fail('valid_target_range_required');
      if (r.protectedRangesVerified !== true) return fail('protected_ranges_not_verified');
      if (!Array.isArray(r.protectedRanges) || r.protectedRanges.length === 0) {
        return fail('protected_ranges_missing');
      }
      for (const item of r.protectedRanges) {
        if (!validRange(item)) return fail('invalid_protected_range');
        if (overlaps(r.targetRange, item)) return fail('target_overlaps_protected_source');
      }
      if (typeof r.beforeText !== 'string' || typeof r.afterText !== 'string') {
        return fail('before_and_after_text_required_for_mixed_content');
      }
      return {
        allowed: true,
        reason: 'editable_range_is_disjoint_from_verified_source',
        requiresHumanReview: !!definition.humanReview,
        verifyTextUnchanged: true,
        requiredPostcondition: 'protected_ranges_and_source_hashes_must_remain_unchanged'
      };
    }

    return {
      allowed: true,
      reason: 'authored_text_operation',
      requiresHumanReview: !!definition.humanReview,
      verifyTextUnchanged: false,
      requiredPostcondition: null
    };
  }

  function verifyTextUnchanged(beforeText, afterText) {
    if (typeof beforeText !== 'string' || typeof afterText !== 'string') {
      return { passed: false, reason: 'text_values_must_be_strings' };
    }
    return beforeText === afterText
      ? { passed: true, reason: 'exact_text_unchanged' }
      : { passed: false, reason: 'extracted_text_changed' };
  }

  function buildWorkflowPlan(options) {
    const o = options || {};
    const textProfile = o.textProfile || 'torah';
    const sourceMode = o.sourceMode || 'editable';
    const inputMode = o.inputMode || 'keyboard';
    const selectionOnly = !!o.selectionOnly;
    const tools = Object.assign({ spelling: true, terms: true, proof: true, punctuation: false, nikud: false, readAloud: false }, o.tools || {});
    if (!['torah', 'general'].includes(textProfile)) throw new TypeError('textProfile must be torah or general');
    if (!SOURCE_MODES.includes(sourceMode)) throw new TypeError('invalid sourceMode');
    if (!INPUT_MODES.includes(inputMode)) throw new TypeError('inputMode must select exactly one input route');

    const scope = selectionOnly ? 'selection' : 'document';
    const plan = [];
    plan.push({
      step: 'set_text_profile',
      editorMode: textProfile === 'torah' ? 'torani' : 'regular',
      controls: ['#tb-text-mode'],
      note: 'מצב תורני/רגיל קובע כללי עיבוד; הוא אינו מסמן שמקור תורני מאומת או מוגן.'
    });
    plan.push({
      step: 'choose_one_input',
      inputMode,
      controls: inputMode === 'voice-online' ? ['#tb-mic'] :
        inputMode === 'voice-offline' ? ['#tb-mic-offline', '#tb-offline-settings'] : ['#editor'],
      voiceSettings: inputMode === 'keyboard' ? [] : [
        '#voice-terms (המרות קול בלבד)',
        '#voice-spell (איות בהכתבה)',
        '#voice-proof (הגהה להכתבה)',
        '#voice-alef (חידוד אותיות)',
        '#voice-learn (תיקוני משתמש מקומיים, לא אימון מודל)'
      ]
    });

    if (sourceMode === 'verified-exact') {
      plan.push({
        step: 'inspect_without_changing_source',
        actions: ['spelling_scan', 'torah_terms_scan', 'proof_suggest', 'read_aloud', 'open_reference', 'copy_exact_source'],
        note: 'במצב מקור מדויק: אין להפעיל החלפת מילים, פיסוק, ניקוד או תיקון אוטומטי על נוסח המקור.'
      });
      plan.push({
        step: 'save_or_export_with_integrity_check',
        actions: ['save_document', 'export_word', 'print_document'],
        postcondition: 'הטקסט המחולץ חייב להיות זהה לנוסח המקור לפני ואחרי הפעולה.'
      });
      return { textProfile, sourceMode, inputMode, scope, plan };
    }

    plan.push({
      step: 'run_spelling_terms_proof',
      controls: ['#chk-spell', '#chk-terms', '#chk-proof', '#chk-run-all'],
      enabled: { spelling: !!tools.spelling, terms: textProfile === 'torah' && !!tools.terms, proof: !!tools.proof },
      note: 'כפתור בדוק אינו מפעיל פיסוק או ניקוד. הגהה מביאה הצעות לסקירה; יש להכריע בהן ידנית.'
    });

    if (tools.punctuation || tools.nikud) {
      plan.push({
        step: 'run_punctuation_and_nikud_separately',
        controls: ['#pn-open', '#chk-punct-run', '#chk-nikud-run', '#pn-run-all'],
        enabled: { punctuation: !!tools.punctuation, nikud: !!tools.nikud },
        note: 'בחלון פיסוק וניקוד מסמנים במפורש את הפעולות הרצויות. פיסוק עשוי להשתנות מיד; הצעות ניקוד דורשות סקירה.'
      });
    }
    plan.push({
      step: 'review_and_accept',
      actions: ['proof_apply', ...(tools.nikud ? ['nikud_apply'] : [])],
      note: 'לא לאשר אוטומטית הצעות AI; לעבור על כל הצעה בהקשר שלה.'
    });
    plan.push({
      step: 'format_and_read',
      controls: ['#tb-basefont', '#tb-basesize', '#tb-linespacing', '#tb-align-right', '#tb-align-center', '#tb-align-left', '#tb-align-justify', '#tb-tts'],
      readAloud: !!tools.readAloud
    });
    plan.push({
      step: 'save_version_export',
      controls: ['#save-btn', '#files-btn', '#export-btn', '#print-btn'],
      note: 'לשמור גרסה לפני ייצוא/הדפסה, ולבדוק את המסמך הסופי.'
    });
    if (sourceMode === 'mixed') {
      plan.unshift({
        step: 'verify_protected_source_ranges',
        required: ['stable start/end offsets', 'exact source SHA-256 per range', 'protectedRangesVerified=true'],
        note: 'עד שתהיה תמיכת מקטעים מוגנים בעורך, אין להריץ פעולות משנות-טקסט על כל המסמך המעורב.'
      });
    }
    return { textProfile, sourceMode, inputMode, scope, plan };
  }

  return Object.freeze({
    EDITOR_TEXT_MODES,
    SOURCE_MODES,
    INPUT_MODES,
    ACTIONS,
    authorizeAction,
    verifyTextUnchanged,
    buildWorkflowPlan
  });
});
