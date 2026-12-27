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
      // A boolean "protectedRangesVerified" is not proof. Mixed-document changes
      // must use authorizeMixedAction(), which validates exact range hashes.
      return fail('mixed_requires_crypto_verified_guard');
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



  function toHex(bytes) {
    return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, '0')).join('');
  }

  async function sha256Text(value, cryptoProvider) {
    const provider = cryptoProvider === undefined
      ? (typeof globalThis !== 'undefined' ? globalThis.crypto : null)
      : cryptoProvider;
    if (!provider || !provider.subtle || typeof provider.subtle.digest !== 'function') {
      throw new Error('webcrypto_unavailable');
    }
    const bytes = new TextEncoder().encode(value);
    return toHex(await provider.subtle.digest('SHA-256', bytes));
  }

  async function createProtectedRange(text, range, cryptoProvider) {
    if (typeof text !== 'string' || !validRange(range) || range.end > text.length) {
      throw new TypeError('invalid_protected_range');
    }
    const expectedText = text.slice(range.start, range.end);
    if (!expectedText) throw new TypeError('empty_protected_range');
    return {
      start: range.start,
      end: range.end,
      expectedText,
      sha256: await sha256Text(expectedText, cryptoProvider)
    };
  }

  async function verifyProtectedRanges(text, protectedRanges, cryptoProvider) {
    if (typeof text !== 'string') return fail('before_text_must_be_string');
    if (!Array.isArray(protectedRanges) || protectedRanges.length === 0) {
      return fail('protected_ranges_missing');
    }
    const sorted = protectedRanges.slice().sort((a, b) => a.start - b.start);
    let previousEnd = -1;
    for (const item of sorted) {
      if (!validRange(item) || item.end > text.length) return fail('invalid_protected_range');
      if (item.start < previousEnd) return fail('protected_ranges_overlap');
      if (typeof item.expectedText !== 'string' || !item.expectedText) return fail('protected_text_missing');
      if (text.slice(item.start, item.end) !== item.expectedText) return fail('protected_source_text_mismatch');
      if (typeof item.sha256 !== 'string' || !/^[a-f0-9]{64}$/.test(item.sha256)) return fail('protected_source_hash_missing');
      let digest;
      try { digest = await sha256Text(item.expectedText, cryptoProvider); }
      catch (e) { return fail(e && e.message === 'webcrypto_unavailable' ? 'webcrypto_unavailable' : 'protected_source_hash_check_failed'); }
      if (digest !== item.sha256) return fail('protected_source_hash_mismatch');
      previousEnd = item.end;
    }
    return { allowed: true, reason: 'protected_ranges_hash_verified', protectedRanges: sorted };
  }

  // Myers shortest-edit-script. Coordinates are JavaScript UTF-16 offsets,
  // matching contenteditable selection offsets in this editor.
  function computeTextChanges(beforeText, afterText, options) {
    if (typeof beforeText !== 'string' || typeof afterText !== 'string') throw new TypeError('text_must_be_string');
    const n = beforeText.length, m = afterText.length;
    if (beforeText === afterText) return [];
    const o = options || {};
    if (n + m > (o.maxTextLength || 150000)) throw new Error('diff_text_limit_exceeded');
    const maxD = Math.min(n + m, o.maxEditDistance || 12000);
    let v = new Map([[1, 0]]);
    const trace = [];
    let distance = -1;
    outer: for (let d = 0; d <= maxD; d++) {
      trace.push(new Map(v));
      for (let k = -d; k <= d; k += 2) {
        const left = v.has(k - 1) ? v.get(k - 1) : Number.NEGATIVE_INFINITY;
        const down = v.has(k + 1) ? v.get(k + 1) : Number.NEGATIVE_INFINITY;
        let x = (k === -d || (k !== d && left < down)) ? down : left + 1;
        if (!Number.isFinite(x)) x = 0;
        let y = x - k;
        while (x < n && y < m && beforeText.charCodeAt(x) === afterText.charCodeAt(y)) { x++; y++; }
        v.set(k, x);
        if (x >= n && y >= m) { distance = d; break outer; }
      }
    }
    if (distance < 0) throw new Error('diff_complexity_limit_exceeded');
    let x = n, y = m;
    const ops = [];
    for (let d = distance; d >= 0; d--) {
      const vd = trace[d], k = x - y;
      const left = vd.has(k - 1) ? vd.get(k - 1) : Number.NEGATIVE_INFINITY;
      const down = vd.has(k + 1) ? vd.get(k + 1) : Number.NEGATIVE_INFINITY;
      const previousK = (k === -d || (k !== d && left < down)) ? k + 1 : k - 1;
      const previousX = d === 0 ? 0 : (vd.has(previousK) ? vd.get(previousK) : 0);
      const previousY = previousX - previousK;
      while (x > previousX && y > previousY) { ops.push('equal'); x--; y--; }
      if (d === 0) break;
      if (x === previousX) { ops.push('insert'); y--; }
      else { ops.push('delete'); x--; }
    }
    while (x > 0 && y > 0) { ops.push('equal'); x--; y--; }
    while (x > 0) { ops.push('delete'); x--; }
    while (y > 0) { ops.push('insert'); y--; }
    ops.reverse();

    const changes = [];
    let oldPos = 0, newPos = 0, current = null;
    const flush = () => { if (current) changes.push(current); current = null; };
    for (const op of ops) {
      if (op === 'equal') { flush(); oldPos++; newPos++; continue; }
      if (!current) current = { oldStart: oldPos, oldEnd: oldPos, newStart: newPos, newEnd: newPos };
      if (op === 'delete') { oldPos++; current.oldEnd = oldPos; }
      else { newPos++; current.newEnd = newPos; }
    }
    flush();
    return changes;
  }

  function changeTouchesRange(change, range) {
    if (change.oldStart === change.oldEnd) {
      // Insertions at either boundary are blocked: source anchors must not drift ambiguously.
      return change.oldStart >= range.start && change.oldStart <= range.end;
    }
    return change.oldStart < range.end && range.start < change.oldEnd;
  }

  async function authorizeMixedAction(request, cryptoProvider) {
    const r = request || {};
    const action = r.action, definition = ACTIONS[action];
    if (!definition) return fail('unknown_action');
    if (!definition.mutatesText) return authorizeAction(Object.assign({}, r, { sourceMode: 'mixed' }));
    if (action === 'clear_document') return fail('clear_document_blocked_for_mixed_source');
    if (r.sourceMode !== 'mixed') return fail('mixed_source_mode_required');
    if (!['torah', 'general'].includes(r.textProfile || 'torah')) return fail('invalid_text_profile');
    if (definition.torahOnly && (r.textProfile || 'torah') !== 'torah') return fail('torah_feature_disabled_in_general_mode');
    if (!['selection', 'paragraph'].includes(r.scope)) return fail('document_wide_change_blocked_for_mixed_source');
    if (!validRange(r.targetRange)) return fail('valid_target_range_required');
    if (typeof r.beforeText !== 'string') return fail('before_text_must_be_string');
    const verified = await verifyProtectedRanges(r.beforeText, r.protectedRanges, cryptoProvider);
    if (!verified.allowed) return verified;
    for (const item of verified.protectedRanges) {
      if (overlaps(r.targetRange, item) ||
          (r.targetRange.start === r.targetRange.end && r.targetRange.start >= item.start && r.targetRange.start <= item.end)) {
        return fail('target_overlaps_protected_source');
      }
    }
    return {
      allowed: true,
      reason: 'editable_range_is_disjoint_from_hash_verified_source',
      requiresHumanReview: !!definition.humanReview,
      verifyTextUnchanged: true,
      beforeTextSha256: await sha256Text(r.beforeText, cryptoProvider),
      protectedRanges: verified.protectedRanges,
      targetRange: r.targetRange
    };
  }

  async function verifyMixedMutation(request, cryptoProvider) {
    const r = request || {};
    if (typeof r.beforeText !== 'string' || typeof r.afterText !== 'string') return fail('before_and_after_text_required');
    const verified = await verifyProtectedRanges(r.beforeText, r.protectedRanges, cryptoProvider);
    if (!verified.allowed) return verified;
    let changes;
    try { changes = computeTextChanges(r.beforeText, r.afterText, r.diffOptions); }
    catch (e) { return fail(e && e.message ? e.message : 'diff_failed'); }
    for (const change of changes) {
      for (const protectedRange of verified.protectedRanges) {
        if (changeTouchesRange(change, protectedRange)) {
          return fail('protected_source_was_modified', { change, protectedRange });
        }
      }
    }
    const moved = verified.protectedRanges.map(item => {
      let shift = 0;
      for (const change of changes) {
        if (change.oldEnd <= item.start && change.oldStart !== change.oldEnd) {
          shift += (change.newEnd - change.newStart) - (change.oldEnd - change.oldStart);
        } else if (change.oldStart < item.start && change.oldStart === change.oldEnd) {
          shift += change.newEnd - change.newStart;
        }
      }
      return Object.assign({}, item, { start: item.start + shift, end: item.start + shift + item.expectedText.length });
    });
    for (const item of moved) {
      if (r.afterText.slice(item.start, item.end) !== item.expectedText) {
        return fail('protected_source_position_verification_failed', { protectedRange: item });
      }
      let digest;
      try { digest = await sha256Text(r.afterText.slice(item.start, item.end), cryptoProvider); }
      catch (e) { return fail('webcrypto_unavailable'); }
      if (digest !== item.sha256) return fail('protected_source_hash_changed', { protectedRange: item });
    }
    return {
      allowed: true,
      reason: 'all_protected_sources_remain_byte_exact',
      changes,
      protectedRanges: moved,
      textChanged: changes.length > 0
    };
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
    createProtectedRange,
    verifyProtectedRanges,
    computeTextChanges,
    authorizeMixedAction,
    verifyMixedMutation,
    buildWorkflowPlan
  });
});
