'use strict';

/*
 * Browser add-on for the existing Hebrew editor.
 * Load after the editor page scripts. It does not copy or patch the editor's
 * proprietary source; it detects its public DOM controls and exposed APIs.
 */
(function attach(root, factory) {
  const core = (root && root.EditorFeatureIntegration) ||
    (typeof require === 'function' ? require('./editor_feature_integration.js') : null);
  const api = factory(core);
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) root.EditorRuntimeIntegration = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory(core) {
  const CONTRACT = Object.freeze({
    editor: 'editor',
    mode: 'tb-text-mode',
    panelToggle: 'panel-toggle',
    aiSettings: 'set-ai',
    offlineSettings: 'tb-offline-settings',
    torahRules: 'tr-open-voice',
    dictationFixes: 'dfix-open',
    runReview: 'chk-run-all',
    spelling: 'chk-spell',
    terms: 'chk-terms',
    proof: 'chk-proof',
    punctuationPanel: 'pn-open',
    punctuationRun: 'pn-punct-run',
    punctuationEnabled: 'chk-punct-run',
    nikudRun: 'pn-nikud-run',
    nikudEnabled: 'chk-nikud-run',
    combinedPunctuationNikud: 'pn-run-all',
    micOnline: 'tb-mic',
    micOffline: 'tb-mic-offline',
    tts: 'tb-tts',
    save: 'save-btn',
    files: 'files-btn',
    exportWord: 'export-btn',
    print: 'print-btn',
    clear: 'clear-page-btn',
    undo: 'tb-undo',
    redo: 'tb-redo'
  });

  const MUTATING_SELECTORS = Object.freeze([
    '#clear-page-btn', '#tb-undo', '#tb-redo',
    '#pn-punct-run', '#pn-nikud-run', '#pn-nikud-remove', '#pn-run-all',
    '.ai-unit .ai-run',
    '#proof-review-panel .proof-rv-accept',
    '#proof-review-panel .proof-rv-all',
    '.spell-menu .spell-sugg',
    '.dict-menu [data-replace]',
    '.check-popup [data-apply]'
  ].join(','));

  const REVIEW_ACCEPT_SELECTORS = Object.freeze([
    '#proof-review-panel .proof-rv-accept',
    '#proof-review-panel .proof-rv-all',
    '.spell-menu .spell-sugg',
    '.dict-menu [data-replace]',
    '.check-popup [data-apply]'
  ].join(','));

  function element(documentRef, id) {
    return documentRef && typeof documentRef.getElementById === 'function'
      ? documentRef.getElementById(id) : null;
  }

  function checked(documentRef, id) {
    const el = element(documentRef, id);
    return !!(el && el.checked);
  }

  function available(el) {
    return !!(el && !el.disabled && !el.hidden);
  }

  function inspectEditor(environment) {
    const env = environment || {};
    const doc = env.document;
    const win = env.window || {};
    const ed = element(doc, CONTRACT.editor);
    const punctAI = win.PunctAI;
    const proofAI = win.ProofAI;
    const nikudAI = win.NikudAI;
    const has = id => available(element(doc, id));
    const features = {
      editor: !!ed,
      contentEditable: !!(ed && (ed.isContentEditable || ed.contentEditable === 'true' ||
        (typeof ed.getAttribute === 'function' && ed.getAttribute('contenteditable') === 'true'))),
      undoRedo: has(CONTRACT.undo) && has(CONTRACT.redo),
      formatting: has('tb-basefont') && has('tb-basesize') && has('tb-linespacing'),
      tables: has('tb-table'),
      spelling: has(CONTRACT.spelling) && has(CONTRACT.runReview),
      torahTerms: has(CONTRACT.terms) && !!(win.TorahDict || win.TorahRules),
      proofing: has(CONTRACT.proof) && !!(proofAI && proofAI.supported && win.ProofMarks),
      punctuationRules: has(CONTRACT.punctuationRun) || typeof win.punctuateDocument === 'function',
      punctuationAI: !!(punctAI && punctAI.supported),
      nikudAI: !!(nikudAI && nikudAI.supported && typeof nikudAI.vocalizeParagraphs === 'function'),
      manualNikud: has('tb-nikud-pal'),
      onlineDictation: has(CONTRACT.micOnline) && !!(win.SpeechRecognition || win.webkitSpeechRecognition),
      offlineDictation: !!(element(doc, CONTRACT.micOffline) &&
        element(doc, CONTRACT.micOffline).classList &&
        element(doc, CONTRACT.micOffline).classList.contains('ready')),
      speechOutput: has(CONTRACT.tts) && !!win.speechSynthesis,
      save: has(CONTRACT.save),
      fileManager: has(CONTRACT.files),
      wordExport: has(CONTRACT.exportWord),
      print: has(CONTRACT.print)
    };
    const required = ['editor', 'spelling', 'save'];
    const missingCritical = required.filter(key => !features[key]);
    const present = Object.values(features).filter(Boolean).length;
    return {
      compatible: !!features.editor && missingCritical.length === 0,
      features,
      missingCritical,
      availableFeatureCount: present,
      totalFeatureCount: Object.keys(features).length,
      currentSettings: {
        spelling: checked(doc, CONTRACT.spelling),
        terms: checked(doc, CONTRACT.terms),
        proof: checked(doc, CONTRACT.proof),
        punctuation: checked(doc, CONTRACT.punctuationEnabled),
        nikud: checked(doc, CONTRACT.nikudEnabled)
      },
      limitations: [
        'בדיקת זמינות אינה מעידה שמודל עבר בדיקת self-test או שיש לו הרשאת שימוש.',
        'בדיקת האיות וההגהה ופיסוק/ניקוד מופעלות במסלולים נפרדים בעורך.',
        'חלק מפעולות העיבוד אינן תומכות בתאי טבלה.',
        'מצב הגנת מקור שמוסיף רכיב זה אינו מאמת בעצמו מהדורה או רישיון של מקור.'
      ]
    };
  }

  function readEditorText(win, editor) {
    if (win && typeof win.extractPlainText === 'function') {
      return String(win.extractPlainText(editor));
    }
    if (editor && typeof editor.innerText === 'string') return editor.innerText;
    return editor && typeof editor.textContent === 'string' ? editor.textContent : '';
  }

  function getSelectionRange(win, editor) {
    if (win && typeof win.getSelectionOffsets === 'function') {
      const range = win.getSelectionOffsets(editor);
      if (range && Number.isInteger(range.start) && Number.isInteger(range.end) && range.end >= range.start) return range;
    }
    return null;
  }

  function overlapsOrTouches(range, protectedRange) {
    if (!range || !protectedRange) return true;
    if (range.start === range.end) {
      return range.start >= protectedRange.start && range.start <= protectedRange.end;
    }
    return range.start < protectedRange.end && protectedRange.start < range.end;
  }

  function prevent(event) {
    if (event && typeof event.preventDefault === 'function') event.preventDefault();
    if (event && typeof event.stopImmediatePropagation === 'function') event.stopImmediatePropagation();
    else if (event && typeof event.stopPropagation === 'function') event.stopPropagation();
  }



  function withTimeout(value, milliseconds) {
    let timer;
    const timeout = new Promise(resolve => {
      timer = setTimeout(() => resolve({ __timeout: true }), milliseconds);
    });
    return Promise.race([Promise.resolve(value), timeout]).finally(() => clearTimeout(timer));
  }

  async function modelStatus(api, options) {
    const o = options || {};
    if (!api || !api.supported) return { status: 'not_supported' };
    if (typeof api.getInfo !== 'function') return { status: 'status_api_missing' };
    try {
      const info = await withTimeout(api.getInfo(o.level), o.timeoutMs || 3000);
      if (info && info.__timeout) return { status: 'probe_timeout' };
      if (!info) return { status: 'install_required' };
      if (info.selfTest && info.selfTest.ok === true) return { status: 'ready' };
      if (info.selfTest && info.selfTest.ok === false) return { status: 'self_test_failed' };
      return { status: 'self_test_required' };
    } catch (e) {
      return { status: 'probe_failed', detail: String(e && e.message || e) };
    }
  }

  async function inspectModelReadiness(environment, options) {
    const env = environment || {};
    const win = env.window || {};
    const o = options || {};
    const timeoutMs = o.timeoutMs || 3000;
    const statuses = {
      punctuation: await modelStatus(win.PunctAI, { timeoutMs }),
      nikud: await modelStatus(win.NikudAI, { timeoutMs }),
      proofing: { status: 'not_supported' }
    };
    const proof = win.ProofAI;
    if (proof && proof.supported && typeof proof.getInfo === 'function') {
      const levels = Array.isArray(proof.LEVELS) && proof.LEVELS.length
        ? proof.LEVELS : [{ id: undefined }];
      const results = await Promise.all(levels.map(level =>
        modelStatus(proof, { level: level && level.id, timeoutMs })));
      if (results.some(x => x.status === 'ready')) statuses.proofing = { status: 'ready' };
      else if (results.some(x => x.status === 'self_test_failed')) statuses.proofing = { status: 'self_test_failed' };
      else if (results.some(x => x.status === 'probe_timeout')) statuses.proofing = { status: 'probe_timeout' };
      else if (results.some(x => x.status === 'probe_failed')) statuses.proofing = { status: 'probe_failed' };
      else if (results.some(x => x.status === 'self_test_required')) statuses.proofing = { status: 'self_test_required' };
      else statuses.proofing = { status: 'install_required' };
    } else if (proof && proof.supported) {
      statuses.proofing = { status: 'status_api_missing' };
    }
    return {
      models: statuses,
      punctuationFallbackAvailable: typeof win.punctuateDocument === 'function',
      note: 'זמינות כפתור אינה מוכיחה שמודל מוכן; רק status=ready מעיד שבדיקת self-test זמינה ועברה.'
    };
  }

  function createEditorAdapter(options) {
    const opts = options || {};
    const doc = opts.document || (typeof document !== 'undefined' ? document : null);
    const win = opts.window || (typeof window !== 'undefined' ? window : null);
    const cryptoProvider = opts.crypto || (win && win.crypto) ||
      (typeof globalThis !== 'undefined' ? globalThis.crypto : null);
    const onStatus = typeof opts.onStatus === 'function' ? opts.onStatus : function noop() {};
    const ed = element(doc, CONTRACT.editor);
    const state = {
      sourceMode: 'editable',
      protectedRanges: [],
      baselineText: ed ? readEditorText(win, ed) : '',
      integrityBroken: false,
      originalContentEditable: null,
      observer: null,
      listeners: [],
      mounted: false,
      verifyQueue: Promise.resolve(),
      sourceRetrievalPanel: null
    };

    function tell(message, level) {
      try { onStatus({ message, level: level || 'info', sourceMode: state.sourceMode, integrityBroken: state.integrityBroken }); }
      catch (e) { /* status callbacks must not break editing */ }
    }

    function addListener(target, name, handler, capture) {
      if (!target || typeof target.addEventListener !== 'function') return;
      target.addEventListener(name, handler, !!capture);
      state.listeners.push([target, name, handler, !!capture]);
    }

    function getText() { return ed ? readEditorText(win, ed) : ''; }

    function getSelection() { return getSelectionRange(win, ed); }

    function freezeEditor(reason) {
      state.integrityBroken = true;
      if (ed) {
        try { ed.contentEditable = 'false'; } catch (e) { /* readonly fallback */ }
        try { ed.setAttribute('contenteditable', 'false'); } catch (e) { /* ignore */ }
        if (ed.classList && ed.classList.add) ed.classList.add('editor-source-integrity-error');
      }
      tell(reason || 'הגנת המקור הופעלה: נמצא שינוי לא מאושר. המסמך ננעל להמשך עריכה.', 'error');
    }

    async function verifyCurrentDocument(nextText) {
      if (state.integrityBroken) return { allowed: false, reason: 'integrity_already_broken' };
      const afterText = typeof nextText === 'string' ? nextText : getText();
      if (state.sourceMode === 'locked') {
        if (afterText !== state.baselineText) {
          freezeEditor('הנוסח הנעול השתנה מחוץ למסלול המותר. המסמך ננעל; יש להשוות לגרסה השמורה.');
          return { allowed: false, reason: 'locked_document_changed' };
        }
        return { allowed: true, reason: 'locked_document_unchanged' };
      }
      if (state.sourceMode !== 'mixed') {
        state.baselineText = afterText;
        return { allowed: true, reason: 'editable_document' };
      }
      const result = await core.verifyMixedMutation({
        beforeText: state.baselineText,
        afterText,
        protectedRanges: state.protectedRanges
      }, cryptoProvider);
      if (!result.allowed) {
        freezeEditor('שינוי שנעשה זוהה בתוך קטע המקור המוגן (' + result.reason + '). המסמך ננעל כדי למנוע נזק נוסף.');
        return result;
      }
      state.protectedRanges = result.protectedRanges;
      state.baselineText = afterText;
      return result;
    }

    function enqueueVerification(text) {
      state.verifyQueue = state.verifyQueue.then(() => verifyCurrentDocument(text)).catch(() => {
        freezeEditor('בדיקת שלמות המקור נכשלה. המסמך ננעל.');
        return { allowed: false, reason: 'integrity_queue_failed' };
      });
      return state.verifyQueue;
    }

    function installMutationObserver() {
      if (!ed || state.observer || !win || typeof win.MutationObserver !== 'function') return false;
      state.observer = new win.MutationObserver(() => {
        const current = getText();
        if (current === state.baselineText) return;
        enqueueVerification(current);
      });
      state.observer.observe(ed, { childList: true, characterData: true, subtree: true });
      return true;
    }

    function selectionAllowed() {
      const selected = getSelection();
      if (!selected || selected.end <= selected.start) return false;
      return !state.protectedRanges.some(r => overlapsOrTouches(selected, r));
    }

    function cursorAllowed() {
      const selected = getSelection();
      if (!selected || selected.start !== selected.end) return false;
      return !state.protectedRanges.some(r => overlapsOrTouches(selected, r));
    }

    function mutatingButtonClick(event) {
      const target = event && event.target;
      if (!target || typeof target.closest !== 'function') return;
      const mutating = target.closest(MUTATING_SELECTORS);
      if (!mutating) return;
      if (state.sourceMode === 'locked') {
        prevent(event);
        tell('הנוסח נעול: הפעולה נחסמה כדי לשמור על הטקסט המקורי.', 'warning');
        return;
      }
      if (state.sourceMode === 'mixed') {
        if (target.closest('#clear-page-btn')) {
          prevent(event);
          tell('ניקוי מסמך מעורב נחסם. יש להסיר תחילה את מקטעי המקור המוגנים או לעבוד בעותק חדש.', 'warning');
          return;
        }
        const accept = target.closest(REVIEW_ACCEPT_SELECTORS);
        if (accept) {
          prevent(event);
          tell('במסמך משולב, אישור הצעת הגהה דורש בדיקה ממוקדת של הטווח. ההצעה לא הוחלה.', 'warning');
          return;
        }
        if (target.closest('#tb-undo, #tb-redo')) {
          prevent(event);
          tell('במסמך משולב ביטול/ביצוע חוזר חסומים כדי שלא לשחזר שינוי שנוגע בקטע מקור מוגן.', 'warning');
          return;
        }
        if (!selectionAllowed()) {
          prevent(event);
          tell('במסמך משולב יש לבחור תחילה קטע עריכה שאינו חופף למקור הנעול.', 'warning');
        }
      }
    }

    function editableInputGuard(event) {
      if (!ed || !event) return;
      const targetInsideEditor = event.target === ed || (ed.contains && ed.contains(event.target));
      if (!targetInsideEditor) return;
      if (state.sourceMode === 'locked') {
        prevent(event);
        tell('הנוסח נעול לעריכה. פתח את הנעילה רק לאחר שמירת עותק.', 'warning');
        return;
      }
      if (state.sourceMode === 'mixed') {
        const selected = getSelection();
        if (!selectionAllowed() || state.protectedRanges.some(r => overlapsOrTouches(selected, r))) {
          prevent(event);
          tell('הקטע המסומן מוגן ואינו ניתן לשינוי.', 'warning');
        }
      }
    }

    function installGuards() {
      if (state.mounted || !doc) return;
      addListener(doc, 'click', mutatingButtonClick, true);
      addListener(ed, 'beforeinput', editableInputGuard, true);
      addListener(ed, 'paste', editableInputGuard, true);
      addListener(ed, 'cut', editableInputGuard, true);
      addListener(ed, 'drop', editableInputGuard, true);
      addListener(ed, 'input', () => { enqueueVerification(getText()); }, true);
      addListener(doc, 'keydown', event => {
        if (state.sourceMode === 'editable' || !ed) return;
        const target = event.target;
        if (target !== ed && !(ed.contains && ed.contains(target))) return;
        const key = String(event.key || '').toLowerCase();
        const mutatingShortcut = (event.ctrlKey || event.metaKey) && ['z', 'y', 'v', 'x'].includes(key);
        const undoRedoShortcut = (event.ctrlKey || event.metaKey) && (key === 'z' || key === 'y');
        if (state.sourceMode === 'locked' && mutatingShortcut) {
          prevent(event);
          tell('המסמך נעול: קיצור העריכה נחסם.', 'warning');
        } else if (state.sourceMode === 'mixed' && undoRedoShortcut) {
          prevent(event);
          tell('במסמך משולב ביטול/ביצוע חוזר חסומים כדי להגן על קטעי המקור.', 'warning');
        } else if (state.sourceMode === 'mixed' && mutatingShortcut && !selectionAllowed()) {
          prevent(event);
          tell('קיצור העריכה נחסם: יש לבחור קטע שאינו מוגן.', 'warning');
        }
      }, true);
      state.mounted = true;
      installMutationObserver();
    }

    function setTextMode(mode) {
      if (!['torani', 'regular'].includes(mode)) return { changed: false, reason: 'invalid_text_mode' };
      const button = element(doc, CONTRACT.mode);
      if (!button) return { changed: false, reason: 'text_mode_control_missing' };
      const currentlyTorani = /תורני/.test(button.textContent || '');
      if ((mode === 'torani') !== currentlyTorani) button.click();
      tell('מצב טקסט הוגדר: ' + (mode === 'torani' ? 'תורני' : 'רגיל'));
      return { changed: true, mode };
    }

    async function lockSelection() {
      if (!ed || !core || typeof core.createProtectedRange !== 'function') return { allowed: false, reason: 'protection_core_missing' };
      if (state.integrityBroken) return { allowed: false, reason: 'integrity_restore_required' };
      if (state.sourceMode === 'mixed') {
        const verifiedNow = await verifyCurrentDocument(getText());
        if (!verifiedNow.allowed) return verifiedNow;
      }
      const selected = getSelection();
      const text = getText();
      if (!selected || selected.end <= selected.start) return { allowed: false, reason: 'select_source_text_first' };
      const range = await core.createProtectedRange(text, selected, cryptoProvider);
      if (state.sourceMode === 'locked') return { allowed: false, reason: 'whole_document_is_locked' };
      state.protectedRanges.push(range);
      state.protectedRanges.sort((a, b) => a.start - b.start);
      for (let i = 1; i < state.protectedRanges.length; i++) {
        if (state.protectedRanges[i].start < state.protectedRanges[i - 1].end) {
          state.protectedRanges.splice(state.protectedRanges.indexOf(range), 1);
          return { allowed: false, reason: 'protected_ranges_overlap' };
        }
      }
      state.sourceMode = 'mixed';
      state.baselineText = text;
      installGuards();
      tell('הקטע המסומן ננעל במצב מסמך משולב. הנוסח נשמר עם טביעת SHA-256.', 'success');
      return { allowed: true, range };
    }

    function setSourceMode(mode) {
      if (!['editable', 'locked', 'mixed'].includes(mode)) return { allowed: false, reason: 'invalid_source_mode' };
      if (mode === 'mixed' && !state.protectedRanges.length) return { allowed: false, reason: 'lock_a_source_range_first' };
      if (mode === 'locked') {
        if (!ed) return { allowed: false, reason: 'editor_missing' };
        if (state.originalContentEditable === null) {
          state.originalContentEditable = ed.contentEditable !== undefined ? String(ed.contentEditable) : 'true';
        }
        state.baselineText = getText();
        state.sourceMode = 'locked';
        try { ed.contentEditable = 'false'; ed.setAttribute('contenteditable', 'false'); } catch (e) { /* ignore */ }
        installGuards();
        tell('המסמך כולו ננעל לעריכה. מצב זה מגן על התוכן הנוכחי בלבד ואינו מאמת מהדורה תורנית.', 'success');
        return { allowed: true, mode };
      }
      if (mode === 'editable') {
        if (state.integrityBroken) return { allowed: false, reason: 'integrity_restore_required' };
        if (state.originalContentEditable !== null && ed) {
          try { ed.contentEditable = state.originalContentEditable; ed.setAttribute('contenteditable', state.originalContentEditable); } catch (e) { /* ignore */ }
        }
        state.originalContentEditable = null;
        state.sourceMode = 'editable';
        state.protectedRanges = [];
        state.integrityBroken = false;
        state.baselineText = getText();
        if (ed && ed.classList && ed.classList.remove) ed.classList.remove('editor-source-integrity-error');
        tell('המסמך חזר למצב עריכה. קטעי ההגנה של ההפעלה הנוכחית הוסרו.', 'info');
        return { allowed: true, mode };
      }
      state.sourceMode = 'mixed';
      state.baselineText = getText();
      installGuards();
      tell('מצב מסמך משולב פעיל. רק בחירה שמחוץ למקטעי המקור המוגנים ניתנת לעריכה.', 'success');
      return { allowed: true, mode };
    }

    function setChecks(settings) {
      const s = settings || {};
      const fields = [['spelling', CONTRACT.spelling], ['terms', CONTRACT.terms], ['proof', CONTRACT.proof]];
      const changed = {};
      for (const [key, id] of fields) {
        if (typeof s[key] !== 'boolean') continue;
        const control = element(doc, id);
        if (!control) { changed[key] = false; continue; }
        control.checked = s[key];
        changed[key] = true;
      }
      return changed;
    }

    function click(id) {
      const control = element(doc, id);
      if (!available(control) || typeof control.click !== 'function') return { started: false, reason: 'control_missing_or_disabled', control: id };
      control.click();
      return { started: true, control: id };
    }

    async function runStep(step, settings) {
      const s = settings || {};
      if (!ed || state.integrityBroken) return { started: false, reason: state.integrityBroken ? 'source_integrity_broken' : 'editor_missing' };
      if (!core) return { started: false, reason: 'policy_core_missing' };

      if (step === 'set-torah-mode') return setTextMode('torani');
      if (step === 'set-general-mode') return setTextMode('regular');
      if (step === 'read-aloud') return click(CONTRACT.tts);
      if (step === 'save' || step === 'export-word' || step === 'print') {
        const integrity = await verifyCurrentDocument(getText());
        if (!integrity.allowed) return { started: false, reason: 'source_integrity_' + integrity.reason };
        if (step === 'save') return click(CONTRACT.save);
        if (step === 'export-word') return click(CONTRACT.exportWord);
        return click(CONTRACT.print);
      }
      if (step === 'open-files') return click(CONTRACT.files);
      if (step === 'open-format') return click(CONTRACT.panelToggle);
      if (step === 'open-ai-settings') return click(CONTRACT.aiSettings);
      if (step === 'open-voice-settings') return click(CONTRACT.offlineSettings);
      if (step === 'open-torah-rules') return click(CONTRACT.torahRules);
      if (step === 'open-dictation-fixes') return click(CONTRACT.dictationFixes);
      if (step === 'open-punctuation') return click(CONTRACT.punctuationPanel);

      if (step === 'dictation-online' || step === 'dictation-offline') {
        if (state.sourceMode === 'locked') return { started: false, reason: 'locked_document_cannot_receive_dictation' };
        if (state.sourceMode === 'mixed' && !cursorAllowed()) {
          return { started: false, reason: 'place_caret_in_unprotected_text_first' };
        }
        if (step === 'dictation-online') {
          const capability = inspectEditor({ document: doc, window: win }).features.onlineDictation;
          if (!capability) return { started: false, reason: 'online_dictation_not_available' };
          return click(CONTRACT.micOnline);
        }
        const offline = element(doc, CONTRACT.micOffline);
        if (!offline || !offline.classList || !offline.classList.contains('ready')) {
          click(CONTRACT.offlineSettings);
          return { started: false, reason: 'offline_engine_not_ready_settings_opened' };
        }
        return click(CONTRACT.micOffline);
      }

      if (step === 'review') {
        if (s.proof === true) {
          const health = await inspectModelReadiness({ window: win }, { timeoutMs: s.timeoutMs || 3000 });
          if (health.models.proofing.status !== 'ready') {
            return { started: false, reason: 'proof_model_' + health.models.proofing.status };
          }
        }
        if (state.sourceMode === 'mixed' && !selectionAllowed()) {
          return { started: false, reason: 'select_an_unprotected_range_first' };
        }
        const modeButton = element(doc, CONTRACT.mode);
        const isTorahMode = !modeButton || /תורני/.test(modeButton.textContent || '');
        setChecks({ spelling: s.spelling !== false, terms: s.terms !== false && isTorahMode, proof: s.proof === true });
        return click(CONTRACT.runReview);
      }

      if (step === 'punctuation' || step === 'nikud') {
        if (step === 'nikud') {
          const health = await inspectModelReadiness({ window: win }, { timeoutMs: s.timeoutMs || 3000 });
          if (!['ready', 'self_test_required'].includes(health.models.nikud.status)) {
            return { started: false, reason: 'nikud_model_' + health.models.nikud.status };
          }
        }
        const action = step === 'punctuation' ? 'punctuation_apply' : 'nikud_apply';
        if (state.sourceMode === 'locked') return { started: false, reason: 'verified_source_is_read_only' };
        if (state.sourceMode === 'mixed') {
          const selected = getSelection();
          if (!selected || selected.end <= selected.start) return { started: false, reason: 'select_an_unprotected_range_first' };
          const preflight = await core.authorizeMixedAction({
            action, sourceMode: 'mixed', textProfile: s.textProfile || 'torah',
            scope: 'selection', targetRange: selected, beforeText: getText(),
            protectedRanges: state.protectedRanges
          }, cryptoProvider);
          if (!preflight.allowed) return { started: false, reason: preflight.reason };
        }
        if (step === 'punctuation') {
          return click(CONTRACT.punctuationRun);
        }
        return click(CONTRACT.nikudRun);
      }

      return { started: false, reason: 'unknown_workflow_step' };
    }

    function mountPanel() {
      if (!doc || !ed || element(doc, 'editor-integration-panel')) return element(doc, 'editor-integration-panel');
      const toolbar = element(doc, 'toolbar');
      if (!toolbar || !toolbar.parentNode || typeof doc.createElement !== 'function') {
        tell('לא נמצא סרגל הכלים לעיגון מרכז העבודה.', 'warning');
        return null;
      }
      const panel = doc.createElement('section');
      panel.id = 'editor-integration-panel';
      panel.dir = 'rtl';
      panel.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:7px;padding:8px 14px;border-bottom:1px solid var(--line);background:var(--panel);color:var(--parchment);font:13px Rubik,Heebo,sans-serif';
      const heading = doc.createElement('strong');
      heading.textContent = 'מרכז עבודה משולב';
      const textMode = doc.createElement('select');
      textMode.setAttribute('aria-label', 'סוג טקסט');
      textMode.innerHTML = '<option value="torani">תורני</option><option value="regular">רגיל</option>';
      const status = doc.createElement('span');
      status.id = 'editor-integration-status';
      status.setAttribute('role', 'status');
      status.style.cssText = 'min-width:180px;color:var(--parchment-dim)';
      const btn = (label, handler) => {
        const b = doc.createElement('button');
        b.type = 'button'; b.textContent = label;
        b.style.cssText = 'border:1px solid var(--line);border-radius:5px;background:var(--panel-2);color:var(--parchment);padding:6px 10px;cursor:pointer;font:inherit';
        b.addEventListener('mousedown', event => event.preventDefault());
        b.addEventListener('click', async () => {
          try {
            const result = await handler();
            if (result && result.started === false) status.textContent = 'לא הופעל: ' + result.reason;
            else if (result && result.started === true) status.textContent = 'הפעולה הופעלה דרך העורך.';
            else if (result && result.allowed === false) status.textContent = 'נחסם: ' + result.reason;
          } catch (e) {
            status.textContent = 'שגיאה: ' + String(e && e.message || e);
          }
        });
        return b;
      };
      textMode.value = /תורני/.test((element(doc, CONTRACT.mode) || {}).textContent || '') ? 'torani' : 'regular';
      textMode.addEventListener('mousedown', event => event.preventDefault());
      textMode.addEventListener('change', () => setTextMode(textMode.value));
      panel.appendChild(heading);
      panel.appendChild(textMode);
      panel.appendChild(btn('בדיקת איות ומונחים', () => runStep('review', { spelling: true, terms: true, proof: false })));
      panel.appendChild(btn('הגהה', () => runStep('review', { spelling: false, terms: false, proof: true })));
      panel.appendChild(btn('בדיקת מוכנות AI', async () => {
        const result = await inspectModelReadiness({ window: win }, { timeoutMs: 3000 });
        const label = value => ({
          ready: 'מוכן',
          self_test_required: 'נדרשת בדיקה',
          self_test_failed: 'בדיקה נכשלה',
          not_supported: 'לא נתמך',
          install_required: 'נדרשת התקנה',
          probe_timeout: 'אין מענה',
          probe_failed: 'בדיקה נכשלה',
          status_api_missing: 'אין ממשק מצב'
        }[value] || value);
        status.textContent = 'פיסוק: ' + label(result.models.punctuation.status) +
          ' · ניקוד: ' + label(result.models.nikud.status) +
          ' · הגהה: ' + label(result.models.proofing.status);
        return { started: true, report: result };
      }));
      panel.appendChild(btn('התקנת כלי AI', () => runStep('open-ai-settings')));
      panel.appendChild(btn('פיסוק', () => runStep('punctuation', { textProfile: textMode.value })));
      panel.appendChild(btn('ניקוד', () => runStep('nikud', { textProfile: textMode.value })));
      panel.appendChild(btn('הכתבה אונליין', () => runStep('dictation-online')));
      panel.appendChild(btn('הכתבה אופליין', () => runStep('dictation-offline')));
      panel.appendChild(btn('הקראה', () => runStep('read-aloud')));
      panel.appendChild(btn('כללים תורניים', () => runStep('open-torah-rules')));
      panel.appendChild(btn('תיקוני הכתבה', () => runStep('open-dictation-fixes')));
      panel.appendChild(btn('הגדרות קול', () => runStep('open-voice-settings')));
      panel.appendChild(btn('עיצוב', () => runStep('open-format')));
      panel.appendChild(btn('קבצים', () => runStep('open-files')));
      panel.appendChild(btn('הדפסה', () => runStep('print')));
      panel.appendChild(btn('נעל קטע מקור מסומן', async () => {
        const result = await lockSelection();
        status.textContent = result.allowed ? 'הקטע ננעל.' : 'לא ננעל: ' + result.reason;
      }));
      panel.appendChild(btn('נעל מסמך', () => {
        const result = setSourceMode('locked');
        status.textContent = result.allowed ? 'המסמך נעול.' : result.reason;
      }));
      panel.appendChild(btn('פתח לעריכה', () => {
        const result = setSourceMode('editable');
        status.textContent = result.allowed ? 'המסמך פתוח לעריכה.' : result.reason;
      }));
      panel.appendChild(btn('שמור', () => runStep('save')));
      panel.appendChild(status);
      toolbar.parentNode.insertBefore(panel, toolbar.nextSibling);
      const report = inspectEditor({ document: doc, window: win });
      status.textContent = 'כלים זמינים: ' + report.availableFeatureCount + '/' + report.totalFeatureCount;
      return panel;
    }

    function mountApprovedSourcePanel(retrievalModule, retriever) {
      if (!retrievalModule || typeof retrievalModule.mountPanel !== 'function') {
        return { mounted: false, reason: 'approved_source_retrieval_module_missing' };
      }
      const container = element(doc, 'editor-integration-panel');
      if (!container) return { mounted: false, reason: 'integration_panel_missing' };
      if (state.sourceRetrievalPanel) return { mounted: true, existing: true };
      const panel = retrievalModule.mountPanel({ document: doc, container, retriever, window: win, onStatus: tell });
      if (!panel || !panel.mounted) {
        return { mounted: false, reason: panel && panel.reason || 'approved_source_panel_mount_failed' };
      }
      state.sourceRetrievalPanel = panel;
      return { mounted: true, existing: false };
    }

    function destroy() {
      if (state.observer) { state.observer.disconnect(); state.observer = null; }
      for (const [target, name, handler, capture] of state.listeners) {
        try { target.removeEventListener(name, handler, capture); } catch (e) { /* ignore */ }
      }
      state.listeners = [];
      if (state.sourceRetrievalPanel && typeof state.sourceRetrievalPanel.destroy === 'function') {
        try { state.sourceRetrievalPanel.destroy(); } catch (e) { /* optional panel cleanup */ }
      }
      state.sourceRetrievalPanel = null;
      state.mounted = false;
      const panel = element(doc, 'editor-integration-panel');
      if (panel && panel.parentNode) panel.parentNode.removeChild(panel);
      if (state.sourceMode === 'locked' && ed && state.originalContentEditable !== null) {
        try { ed.contentEditable = state.originalContentEditable; ed.setAttribute('contenteditable', state.originalContentEditable); } catch (e) {}
      }
    }

    return Object.freeze({
      inspect: () => inspectEditor({ document: doc, window: win }),
      inspectReadiness: options => inspectModelReadiness({ document: doc, window: win }, options),
      getState: () => ({
        sourceMode: state.sourceMode,
        protectedRanges: state.protectedRanges.map(r => Object.assign({}, r)),
        integrityBroken: state.integrityBroken,
        baselineText: state.baselineText
      }),
      getText,
      getSelection,
      setTextMode,
      setSourceMode,
      lockSelection,
      verifyCurrentDocument,
      runStep,
      mountPanel,
      mountApprovedSourcePanel,
      destroy
    });
  }

  return Object.freeze({ CONTRACT, MUTATING_SELECTORS, REVIEW_ACCEPT_SELECTORS, inspectEditor, inspectModelReadiness, createEditorAdapter });
});
