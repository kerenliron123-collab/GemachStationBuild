'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');

const PINNED_EDITOR_BLOB = '4ebe8d793f52c0488b56e22bc1c6f63bf39ff871';
const INSTRUMENTATION_ANCHOR = '  function acceptAllReview(){';

function instrumentForDeterministicE2E(html) {
  const count = html.split(INSTRUMENTATION_ANCHOR).length - 1;
  assert.equal(count, 1, 'pinned editor review function anchor changed');
  const seam = [
    '  // Test-only seam injected in memory by live_editor_e2e_smoke_test.cjs.',
    '  // It does not alter the upstream source or any production files.',
    '  window.__torahEditorE2E = Object.freeze({',
    '    getText: () => extractPlainText(editor),',
    '    setText: (text) => { renderTextIntoEditor(String(text), null); pushHistory(true); },',
    '    showReview: (text, items) => showReview(text, items),',
    '    getReviewCount: () => reviewState ? reviewState.items.length : 0,',
    '    getCurrentDocId: () => currentDocId,',
    '    getCurrentDoc: () => currentDocId ? loadDocs()[currentDocId] || null : null,',
    '    getDocs: () => loadDocs(),',
    '    openVersions: (docId) => openVersionsModal(docId)',
    '  });',
    ''
  ].join('\n');
  return html.replace(INSTRUMENTATION_ANCHOR, seam + '\n' + INSTRUMENTATION_ANCHOR);
}

async function main() {
  const args = process.argv.slice(2);
  const getArg = (name) => {
    const i = args.indexOf(name);
    if (i < 0 || !args[i + 1]) throw new Error(name + ' argument required');
    return path.resolve(args[i + 1]);
  };
  const extensionDir = getArg('--extension-dir');
  const editorPath = getArg('--editor-html');
  const original = fs.readFileSync(editorPath);
  const actualBlob = crypto.createHash('sha1')
    .update(Buffer.concat([Buffer.from('blob ' + original.length + '\0'), original]))
    .digest('hex');
  assert.equal(actualBlob, PINNED_EDITOR_BLOB, 'upstream editor snapshot differs from the pinned read-only contract');
  const html = instrumentForDeterministicE2E(original.toString('utf8'));

  const server = http.createServer((req, res) => {
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' });
    res.end(html);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = 'http://127.0.0.1:' + server.address().port;
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), 'torah-editor-live-e2e-'));
  let context;
  const checks = {};

  try {
    context = await chromium.launchPersistentContext(userData, {
      headless: false,
      args: [
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-extensions-except=' + extensionDir,
        '--load-extension=' + extensionDir
      ]
    });
    await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin });
    const page = await context.newPage();
    const pageErrors = [];
    page.on('pageerror', error => pageErrors.push(String(error)));
    await page.route('https://**/*', route => route.abort());
    await page.goto(origin + '/editor/style-editor.html', { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('#editor', { timeout: 15000 });
    await page.waitForFunction(
      () => window.DocStore && typeof window.DocStore.isReady === 'function' && window.DocStore.isReady(),
      null, { timeout: 20000 }
    );
    // The pinned upstream editor intentionally shows its welcome dialog in a fresh profile.
    // Dismiss it as a real first-time user would before exercising the source-retrieval controls.
    const welcomeModal = page.locator('#welcome-modal');
    await page.waitForFunction(() => {
      const modal = document.querySelector('#welcome-modal');
      return !!modal && !modal.hasAttribute('hidden');
    }, null, { timeout: 10000 });
    await page.locator('#welcome-start').click();
    await welcomeModal.waitFor({ state: 'hidden', timeout: 5000 });
    checks.welcomeDialogDismissed = true;
    await page.waitForFunction(() => typeof window.__torahEditorE2E?.showReview === 'function', null, { timeout: 10000 });
    checks.pinnedEditorLoaded = true;
    checks.indexedDbReady = true;

    // Approved-source lookup/display/copy on the pinned editor DOM.
    const sourcePanel = page.locator('#approved-source-retrieval-panel');
    await sourcePanel.waitFor({ state: 'visible', timeout: 12000 });
    const sourceInput = sourcePanel.locator('input').first();
    await sourceInput.fill('אורח חיים קי״ז:ד׳');
    await sourcePanel.locator('button').filter({ hasText: 'אתר מקור' }).click();
    const sourceText = await sourcePanel.locator('pre').textContent();
    assert.ok(sourceText && sourceText.length > 0, 'approved source lookup returned empty text');
    const editorBeforeCopy = await page.evaluate(() => window.__torahEditorE2E.getText());
    await sourcePanel.locator('button').filter({ hasText: 'העתק נוסח מדויק' }).click();
    await page.waitForFunction(async expected =>
      await navigator.clipboard.readText() === expected, sourceText, { timeout: 6000 });
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), sourceText);
    assert.equal(await page.evaluate(() => window.__torahEditorE2E.getText()), editorBeforeCopy);
    checks.sourceLookupExactDisplayAndCopy = true;
    checks.copyDoesNotMutateUserText = true;

    // Rejected suggestion must leave the document unchanged.
    const rejectedText = 'שיעור לדוגמה';
    await page.evaluate(text => window.__torahEditorE2E.setText(text), rejectedText);
    await page.evaluate(text => window.__torahEditorE2E.showReview(text, [
      { start: 0, end: 5, word: 'שיעור', to: 'קריאה', kind: 'proof' }
    ]), rejectedText);
    await page.locator('#proof-review-panel .proof-rv-item .proof-rv-reject').click();
    assert.equal(await page.evaluate(() => window.__torahEditorE2E.getText()), rejectedText);
    assert.equal(await page.locator('#proof-review-panel').count(), 0);
    checks.rejectedCorrectionLeavesTextUnchanged = true;

    // Accepted suggestion changes the text only after explicit approval.
    const acceptedText = 'תמלול מדויק';
    await page.evaluate(text => window.__torahEditorE2E.setText(text), acceptedText);
    await page.evaluate(text => window.__torahEditorE2E.showReview(text, [
      { start: 0, end: 5, word: 'תמלול', to: 'נוסח', kind: 'proof' }
    ]), acceptedText);
    assert.equal(await page.evaluate(() => window.__torahEditorE2E.getText()), acceptedText);
    await page.locator('#proof-review-panel .proof-rv-item .proof-rv-accept').click();
    await page.waitForFunction(() => window.__torahEditorE2E.getText() === 'נוסח מדויק', null, { timeout: 5000 });
    checks.acceptedCorrectionAppliedOnlyAfterApproval = true;

    // Stale suggestions must be cancelled rather than applied to changed text.
    const staleText = 'נוסח בדיקה';
    await page.evaluate(text => window.__torahEditorE2E.setText(text), staleText);
    await page.evaluate(text => window.__torahEditorE2E.showReview(text, [
      { start: 0, end: 4, word: 'נוסח', to: 'טקסט', kind: 'proof' }
    ]), staleText);
    const editedAway = 'עריכה אחרת';
    await page.evaluate(text => window.__torahEditorE2E.setText(text), editedAway);
    await page.locator('#proof-review-panel .proof-rv-item .proof-rv-accept').click();
    assert.equal(await page.evaluate(() => window.__torahEditorE2E.getText()), editedAway);
    assert.equal(await page.locator('#proof-review-panel').count(), 0);
    checks.staleSuggestionRejectedWithoutTextDamage = true;

    // Save, overwrite, restore an earlier version, and exercise undo/redo.
    const originalSavedText = 'מסמך שנשמר לפני התיקון';
    const updatedSavedText = 'מסמך לאחר תיקון שאושר';
    await page.evaluate(text => window.__torahEditorE2E.setText(text), originalSavedText);
    await page.evaluate(() => { window.prompt = () => 'ASR live E2E'; });
    await page.locator('#save-btn').click();
    await page.waitForFunction(
      () => !!window.__torahEditorE2E.getCurrentDoc() &&
        window.__torahEditorE2E.getCurrentDoc().text === 'מסמך שנשמר לפני התיקון',
      null, { timeout: 10000 }
    );
    await page.evaluate(text => window.__torahEditorE2E.setText(text), updatedSavedText);
    await page.locator('#save-btn').click();
    await page.waitForFunction(() => {
      const doc = window.__torahEditorE2E.getCurrentDoc();
      return !!doc && doc.text === 'מסמך לאחר תיקון שאושר' &&
        Array.isArray(doc.versions) && doc.versions.length >= 1 &&
        doc.versions[0].state && doc.versions[0].state.text === 'מסמך שנשמר לפני התיקון';
    }, null, { timeout: 10000 });
    checks.saveAndVersionSnapshot = true;

    await page.evaluate(() => {
      window.confirm = () => true;
      window.__torahEditorE2E.openVersions(window.__torahEditorE2E.getCurrentDocId());
    });
    await page.locator('#versions-modal .version-item .restore').first().click();
    await page.waitForFunction(() => window.__torahEditorE2E.getText() === 'מסמך שנשמר לפני התיקון', null, { timeout: 5000 });
    checks.restorePreviousSavedVersion = true;

    await page.locator('#tb-undo').click();
    await page.waitForFunction(() => window.__torahEditorE2E.getText() === 'מסמך לאחר תיקון שאושר', null, { timeout: 5000 });
    await page.locator('#tb-redo').click();
    await page.waitForFunction(() => window.__torahEditorE2E.getText() === 'מסמך שנשמר לפני התיקון', null, { timeout: 5000 });
    checks.undoRedoAfterRestore = true;

    await page.locator('#save-btn').click();
    await page.waitForFunction(
      () => window.__torahEditorE2E.getCurrentDoc().text === 'מסמך שנשמר לפני התיקון',
      null, { timeout: 10000 }
    );
    checks.restoredTextCanBeSaved = true;
    assert.deepEqual(pageErrors, [], 'the pinned editor reported browser runtime errors');

    console.log(JSON.stringify({
      result: 'PASS',
      editor_repository: 'netivdosIL/style-editor-models',
      editor_commit: '5f6d0b6959994189b6cb6caf827240ccd3f4e120',
      editor_blob_sha: actualBlob,
      environment: 'isolated Chromium profile; localhost; outbound HTTPS blocked',
      model_inference: false,
      production_files_modified: false,
      checks
    }, null, 2));
  } finally {
    if (context) await context.close();
    await new Promise(resolve => server.close(resolve));
    fs.rmSync(userData, { recursive: true, force: true });
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
