'use strict';

(function attach(root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) root.ApprovedTanachUxLCVerseRetrieval = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function factory() {
  const ALLOWED_TAGS = new Set(['v', 'w', 'k', 'q', 'pe', 'samekh', 'reversednun', 'x', 's']);
  const HEBREW_NUMERALS = [
    [400, 'ת'], [300, 'ש'], [200, 'ר'], [100, 'ק'], [90, 'צ'], [80, 'פ'],
    [70, 'ע'], [60, 'ס'], [50, 'נ'], [40, 'מ'], [30, 'ל'], [20, 'כ'],
    [10, 'י'], [9, 'ט'], [8, 'ח'], [7, 'ז'], [6, 'ו'], [5, 'ה'],
    [4, 'ד'], [3, 'ג'], [2, 'ב'], [1, 'א']
  ];

  function normalizeReference(value) {
    if (typeof value !== 'string') return '';
    return value.normalize('NFC')
      .replace(/[\u05F3\u05F4'"׳״]/g, '')
      .replace(/\s+/g, ' ')
      .trim()
      .toLocaleLowerCase();
  }

  function toHebrewNumeral(number) {
    if (!Number.isInteger(number) || number < 1 || number > 999) return '';
    if (number === 15) return 'טו';
    if (number === 16) return 'טז';
    let n = number;
    let out = '';
    for (const [value, letter] of HEBREW_NUMERALS) {
      while (n >= value) {
        out += letter;
        n -= value;
      }
    }
    return out;
  }

  function sha256Hex(value, cryptoProvider) {
    const provider = cryptoProvider || (typeof globalThis !== 'undefined' ? globalThis.crypto : null);
    if (!provider || !provider.subtle || typeof provider.subtle.digest !== 'function') {
      return Promise.reject(new Error('webcrypto_sha256_unavailable'));
    }
    return provider.subtle.digest('SHA-256', new TextEncoder().encode(value)).then(buffer =>
      Array.from(new Uint8Array(buffer), byte => byte.toString(16).padStart(2, '0')).join('')
    );
  }

  function authorizationProblems(data, authorization) {
    const problems = [];
    if (!data || !Array.isArray(data.books) || !Array.isArray(data.records)) problems.push('verse_data_invalid');
    if (!authorization || authorization.sourceProvider !== 'Tanach.us Inc.') problems.push('authorization_missing');
    if (authorization && (authorization.textVersion !== 'UXLC 2.6' || authorization.build !== '27.7')) {
      problems.push('unsupported_source_snapshot');
    }
    if (authorization && (!/^[a-f0-9]{64}$/.test(String(authorization.archiveSha256 || '')) ||
        !/^[a-f0-9]{64}$/.test(String(authorization.indexSha256 || '')))) problems.push('source_hash_missing');
    if (authorization && authorization.exactSnapshotIntegrityVerified !== true) problems.push('official_snapshot_integrity_not_verified');
    if (authorization && (authorization.publisherTrainingPermission !== true ||
        authorization.publisherModelWeightUpdatesPermission !== true ||
        authorization.publisherCommercialUsePermission !== true ||
        authorization.publisherModelWeightDistributionPermission !== true ||
        authorization.attributionRequired !== true)) problems.push('publisher_permission_scope_incomplete');
    if (authorization && authorization.historicalSefariaVersionMatchVerified !== false) {
      problems.push('historical_sefaria_snapshot_status_must_remain_explicit');
    }
    if (authorization && authorization.scopeOnlyBiblicalHebrewText !== true) problems.push('source_scope_not_limited_to_hebrew_text');
    if (authorization && (authorization.projectTrainingRunAuthorized !== false ||
        authorization.trainingDatasetCreated !== false || authorization.trainingStarted !== false ||
        authorization.modelWeightsChanged !== false)) problems.push('project_training_state_must_remain_locked');
    if (data && authorization && authorization.verifiedVerses !== data.records.length) {
      problems.push('verse_data_count_mismatch');
    }
    if (data && authorization && authorization.verifiedUnmarkedBooks !== data.books.length) {
      problems.push('book_data_count_mismatch');
    }
    return problems;
  }

  function createRetriever(data, authorization, cryptoProvider) {
    const problems = authorizationProblems(data, authorization);
    if (problems.length) throw new Error(problems.join(','));

    const books = new Map();
    for (const row of data.books) {
      if (!Array.isArray(row) || row.length !== 3 || !Number.isInteger(row[0]) ||
          typeof row[1] !== 'string' || typeof row[2] !== 'string') {
        throw new Error('invalid_book_metadata');
      }
      books.set(row[0], { number: row[0], he: row[1], en: row[2] });
    }

    const byReference = new Map();
    const ambiguous = new Set();
    for (const row of data.records) {
      if (!Array.isArray(row) || row.length !== 6) throw new Error('invalid_verse_record');
      const [bookNumber, chapter, verse, verseXml, digest, hasVariants] = row;
      const book = books.get(bookNumber);
      if (!book || !Number.isInteger(chapter) || !Number.isInteger(verse) ||
          typeof verseXml !== 'string' || !verseXml || !/^[a-f0-9]{64}$/.test(String(digest)) ||
          typeof hasVariants !== 'boolean') throw new Error('invalid_verse_record_fields');
      const record = Object.freeze({
        bookNumber, bookHebrew: book.he, bookEnglish: book.en,
        chapter, verse,
        referenceHebrew: book.he + ' ' + chapter + ':' + verse,
        referenceHebrewNumeral: book.he + ' ' + toHebrewNumeral(chapter) + ':' + toHebrewNumeral(verse),
        referenceEnglish: book.en + ' ' + chapter + ':' + verse,
        verseXml, sha256: digest, hasKetivQere: hasVariants
      });
      const aliases = [record.referenceHebrew, record.referenceHebrewNumeral, record.referenceEnglish];
      for (const alias of aliases) {
        const key = normalizeReference(alias);
        if (ambiguous.has(key)) continue;
        if (byReference.has(key)) {
          byReference.delete(key);
          ambiguous.add(key);
        } else {
          byReference.set(key, record);
        }
      }
    }

    const summary = Object.freeze({
      verifiedBooks: books.size,
      verifiedVerses: data.records.length,
      exactReferenceCount: byReference.size,
      ambiguousReferenceCount: ambiguous.size,
      ketivQereVerses: data.records.filter(row => row[5] === true).length,
      publisherTrainingPermission: true,
      publisherCommercialUsePermission: true,
      projectTrainingRunAuthorized: false,
      trainingDatasetCreated: false,
      trainingStarted: false,
      modelWeightsChanged: false
    });

    return Object.freeze({
      summary: () => summary,
      lookup(reference) {
        const key = normalizeReference(reference);
        if (!key) return { found: false, reason: 'empty_reference' };
        if (ambiguous.has(key)) return { found: false, reason: 'reference_ambiguous' };
        const record = byReference.get(key);
        return record ? { found: true, record } : { found: false, reason: 'exact_reference_not_found' };
      },
      async verifyRecord(record) {
        if (!record || typeof record.verseXml !== 'string') return { passed: false, reason: 'verse_record_missing' };
        let digest;
        try {
          digest = await sha256Hex(record.verseXml, cryptoProvider);
        } catch (error) {
          return { passed: false, reason: String(error && error.message || error) };
        }
        if (digest !== record.sha256) return { passed: false, reason: 'verse_xml_sha256_mismatch' };
        return { passed: true, reason: 'exact_verse_xml_verified' };
      },
      authorization
    });
  }

  function renderNode(node, target, doc) {
    if (node.nodeType === 3) {
      if (node.nodeValue) target.appendChild(doc.createTextNode(node.nodeValue));
      return;
    }
    if (node.nodeType !== 1) return;
    const tag = node.tagName;
    if (!ALLOWED_TAGS.has(tag)) throw new Error('unsupported_xml_tag:' + tag);

    if (tag === 'pe' || tag === 'samekh' || tag === 'reversednun') {
      const marker = doc.createElement('span');
      marker.className = 'tanach-source-marker';
      marker.textContent = tag === 'pe' ? '〔פ〕' : (tag === 'samekh' ? '〔ס〕' : '〔נו״ן הפוכה〕');
      marker.title = 'סימן מבני שנשמר במקור';
      target.appendChild(marker);
      return;
    }

    if (tag === 'k' || tag === 'q') {
      const wrapper = doc.createElement('span');
      wrapper.className = tag === 'k' ? 'tanach-ketiv' : 'tanach-qere';
      const label = doc.createElement('span');
      label.className = 'tanach-variant-label';
      label.textContent = tag === 'k' ? '〔כתיב: ' : '〔קרי: ';
      wrapper.appendChild(label);
      for (const child of Array.from(node.childNodes)) renderNode(child, wrapper, doc);
      wrapper.appendChild(doc.createTextNode('〕'));
      target.appendChild(wrapper);
      return;
    }

    if (tag === 's') {
      const special = doc.createElement('span');
      special.className = 'tanach-special-letter';
      const type = node.getAttribute('t');
      special.title = type === 'large' ? 'אות גדולה' : (type === 'small' ? 'אות קטנה' : 'אות תלויה');
      for (const child of Array.from(node.childNodes)) renderNode(child, special, doc);
      target.appendChild(special);
      return;
    }

    if (tag === 'x') {
      const marker = doc.createElement('span');
      marker.className = 'tanach-transcription-marker';
      marker.title = 'סימון תמלול UXLC; מוצג ללא פירוש נוסף';
      marker.textContent = '〔סימון ' + node.textContent + '〕';
      target.appendChild(marker);
      return;
    }

    const word = doc.createElement('span');
    word.className = tag === 'w' ? 'tanach-word' : 'tanach-node';
    for (const child of Array.from(node.childNodes)) renderNode(child, word, doc);
    target.appendChild(word);
  }

  function renderVerse(verseXml, documentRef) {
    const doc = documentRef;
    const Parser = typeof DOMParser !== 'undefined' ? DOMParser :
      (doc.defaultView && doc.defaultView.DOMParser ? doc.defaultView.DOMParser : null);
    if (!Parser) throw new Error('dom_parser_unavailable');
    const parsed = new Parser().parseFromString(verseXml, 'application/xml');
    if (!parsed.documentElement || parsed.documentElement.tagName !== 'v' ||
        parsed.querySelector('parsererror')) throw new Error('verse_xml_parse_failed');
    const container = doc.createElement('div');
    container.dir = 'rtl';
    container.style.cssText = 'white-space:pre-wrap;line-height:2.1;font-size:1.1em';
    const children = Array.from(parsed.documentElement.childNodes).filter(node => node.nodeType === 1);
    children.forEach((node, index) => {
      if (index > 0 && (node.tagName === 'w' || node.tagName === 'k' || node.tagName === 'q')) {
        container.appendChild(doc.createTextNode(' '));
      }
      renderNode(node, container, doc);
    });
    return container;
  }

  function mountPanel(options) {
    const opts = options || {};
    const doc = opts.document;
    const win = opts.window || {};
    const container = opts.container;
    const retriever = opts.retriever;
    if (!doc || !container || typeof container.appendChild !== 'function') {
      return { mounted: false, reason: 'document_and_container_required' };
    }
    if (!retriever || typeof retriever.lookup !== 'function') {
      return { mounted: false, reason: 'verified_tanach_retriever_required' };
    }
    if (doc.getElementById && doc.getElementById('approved-tanach-uxlc-retrieval-panel')) {
      return { mounted: false, reason: 'tanach_panel_already_exists' };
    }

    const panel = doc.createElement('section');
    panel.id = 'approved-tanach-uxlc-retrieval-panel';
    panel.dir = 'rtl';
    panel.style.cssText = 'display:flex;flex-direction:column;align-items:stretch;gap:7px;padding:10px;border:1px solid var(--line, #b5b5b5);border-radius:7px;max-width:100%;margin-top:8px';
    const heading = doc.createElement('strong');
    heading.textContent = 'שליפת פסוקי תנ״ך מאושרים · UXLC 2.6 (27.7)';
    const controls = doc.createElement('div');
    controls.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:6px';
    const input = doc.createElement('input');
    input.type = 'text';
    input.placeholder = 'מראה מקום מדויק, למשל בראשית א:א או Genesis 1:1';
    input.setAttribute('aria-label', 'מראה מקום מדויק לתנ״ך');
    input.style.cssText = 'min-width:250px;max-width:100%;padding:7px;border:1px solid var(--line, #aaa);border-radius:5px';
    const search = doc.createElement('button');
    search.type = 'button';
    search.textContent = 'אתר פסוק';
    const copy = doc.createElement('button');
    copy.type = 'button';
    copy.textContent = 'העתק XML מדויק';
    copy.disabled = true;
    const status = doc.createElement('span');
    status.setAttribute('role', 'status');
    const metadata = doc.createElement('div');
    metadata.style.cssText = 'font-size:12px;opacity:.9;display:none';
    const rendered = doc.createElement('div');
    rendered.style.cssText = 'display:none;padding:7px;border-radius:5px;background:var(--panel-2, #f4f4f4);overflow-wrap:anywhere';
    const details = doc.createElement('details');
    details.style.cssText = 'display:none';
    const summary = doc.createElement('summary');
    summary.textContent = 'מבנה XML המקורי — ללא שינוי';
    const raw = doc.createElement('pre');
    raw.style.cssText = 'white-space:pre-wrap;max-height:230px;overflow:auto;direction:ltr;text-align:left;padding:8px;border:1px solid var(--line, #aaa);border-radius:5px';
    details.appendChild(summary);
    details.appendChild(raw);
    controls.appendChild(input);
    controls.appendChild(search);
    controls.appendChild(copy);
    panel.appendChild(heading);
    panel.appendChild(controls);
    panel.appendChild(status);
    panel.appendChild(metadata);
    panel.appendChild(rendered);
    panel.appendChild(details);
    container.appendChild(panel);

    let currentXml = '';
    async function searchVerse() {
      currentXml = '';
      copy.disabled = true;
      rendered.style.display = 'none';
      details.style.display = 'none';
      metadata.style.display = 'none';
      const found = retriever.lookup(input.value);
      if (!found.found) {
        status.textContent = found.reason === 'reference_ambiguous'
          ? 'מראה המקום אינו ייחודי; השליפה נחסמה.'
          : 'לא נמצא פסוק במראה המקום המדויק.';
        return found;
      }
      const record = found.record;
      const integrity = await retriever.verifyRecord(record);
      if (!integrity.passed) {
        status.textContent = 'בדיקת שלמות הפסוק נכשלה; המקור לא יוצג.';
        return { found: false, reason: integrity.reason };
      }
      let view;
      try { view = renderVerse(record.verseXml, doc); }
      catch (error) {
        status.textContent = 'לא ניתן להציג את מבנה הפסוק: ' + String(error && error.message || error);
        return { found: false, reason: 'verse_render_failed' };
      }
      rendered.replaceChildren(view);
      rendered.style.display = 'block';
      raw.textContent = record.verseXml;
      details.style.display = 'block';
      const auth = retriever.authorization;
      metadata.textContent = record.referenceHebrew + ' · ' + record.referenceEnglish +
        ' · ' + auth.textVersion + ' build ' + auth.build +
        (record.hasKetivQere ? ' · רכיבי כתיב/קרי קיימים במקור' : '') +
        ' · ' + auth.sourceAttribution +
        ' · הרשאת המו״ל מתועדת; הרצת אימון בפרויקט לא אושרה · ';
      const licenseLink = doc.createElement('a');
      licenseLink.href = auth.licenseUrl;
      licenseLink.target = '_blank';
      licenseLink.rel = 'noopener noreferrer';
      licenseLink.textContent = 'תנאי שימוש';
      metadata.appendChild(licenseLink);
      metadata.style.display = 'block';
      currentXml = record.verseXml;
      copy.disabled = false;
      status.textContent = record.hasKetivQere
        ? 'נמצא פסוק מאומת. רכיבי כתיב/קרי כפי שסומנו במקור; לא נבחר נוסח במקום האחר.'
        : 'נמצא פסוק מאומת. סימני המקור נשמרו; לא בוצע נרמול.';
      return { found: true, record };
    }

    async function copyVerse() {
      if (!currentXml) return;
      try {
        if (typeof opts.copyText === 'function') await opts.copyText(currentXml);
        else if (win.navigator && win.navigator.clipboard && typeof win.navigator.clipboard.writeText === 'function') {
          await win.navigator.clipboard.writeText(currentXml);
        } else throw new Error('clipboard_unavailable');
        status.textContent = 'קטע ה-XML המקורי הועתק במדויק.';
      } catch (error) {
        status.textContent = 'ההעתקה אינה זמינה בדפדפן זה.';
      }
    }

    const onSearch = () => { searchVerse(); };
    const onEnter = event => { if (event && event.key === 'Enter') searchVerse(); };
    search.addEventListener('click', onSearch);
    input.addEventListener('keydown', onEnter);
    copy.addEventListener('click', copyVerse);
    return {
      mounted: true,
      element: panel,
      search: searchVerse,
      destroy() {
        search.removeEventListener('click', onSearch);
        input.removeEventListener('keydown', onEnter);
        copy.removeEventListener('click', copyVerse);
        if (panel.parentNode) panel.parentNode.removeChild(panel);
      }
    };
  }

  return Object.freeze({ normalizeReference, toHebrewNumeral, createRetriever, renderVerse, mountPanel });
});
