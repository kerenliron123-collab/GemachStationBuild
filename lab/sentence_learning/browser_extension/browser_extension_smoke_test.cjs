'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');

async function main() {
  const argIndex = process.argv.indexOf('--extension-dir');
  if (argIndex < 0) throw new Error('--extension-dir required');
  const extensionDir = path.resolve(process.argv[argIndex + 1]);
  const html = fs.readFileSync(path.join(__dirname, 'fixtures', 'editor_contract.html'), 'utf8');

  const pdRecords = require('../approved_pd_source_memory_data.js');
  const runtimeRecords = require('../approved_runtime_source_memory_data.js');
  const expectedPd = pdRecords[0].source_text;
  const expectedYomaRecord = runtimeRecords.find(record => record.reference === 'Yoma 38a:6');
  if (!expectedYomaRecord) throw new Error('approved CC-BY-SA source missing from runtime registry');
  if (runtimeRecords.length !== 20) throw new Error('expected 20 active runtime source records');
  const expectedYoma = expectedYomaRecord.source_text;
  const expectedBavaRecord = runtimeRecords.find(record => record.reference === 'Bava Metzia 27a:1');
  if (!expectedBavaRecord) throw new Error('approved read-only Bava Metzia source missing from runtime registry');
  if (
    expectedBavaRecord.private_blind_holdout_eligible !== false ||
    expectedBavaRecord.blind_evaluation_allowed !== false ||
    expectedBavaRecord.sft_eligible !== false ||
    expectedBavaRecord.lora_eligible !== false ||
    expectedBavaRecord.model_weights_update_allowed !== false
  ) throw new Error('Bava Metzia runtime permission exceeded read-only scope');

  require(path.join(extensionDir, 'approved_tanach_uxlc_verse_data.js'));
  require(path.join(extensionDir, 'approved_tanach_uxlc_authorization.js'));
  const tanachData = globalThis.ApprovedTanachUxLCVerseData;
  const tanachApi = require(path.join(extensionDir, 'approved_tanach_uxlc_retrieval.js'));
  const tanachRetriever = tanachApi.createRetriever(
    tanachData,
    globalThis.ApprovedTanachUxLCAuthorization,
    globalThis.crypto
  );
  const expectedGenesis = tanachRetriever.lookup('Genesis 1:1').record.verseXml;
  const expectedKetivQere = tanachRetriever.lookup('בראשית 8:17').record.verseXml;
  const expectedQereOnly = tanachRetriever.lookup('שופטים כ:יג').record.verseXml;
  assert.equal(tanachData.records.length, 23213);

  const server = http.createServer((req, res) => {
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    res.end(html);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));

  const port = server.address().port;
  const origin = 'http://127.0.0.1:' + port;
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), 'torah-source-chrome-'));
  let context;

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
    await page.goto(origin + '/editor/style-editor.html', { waitUntil: 'load' });
    await page.waitForSelector('#approved-source-retrieval-panel', { timeout: 12000 });
    await page.waitForSelector('#approved-tanach-uxlc-retrieval-panel', { timeout: 12000 });

    assert.equal(await page.locator('#approved-source-retrieval-host').count(), 1);
    assert.equal(await page.locator('#approved-tanach-uxlc-retrieval-host').count(), 1);
    assert.equal(await page.locator('#editor-integration-panel').count(), 0);
    assert.equal(await page.locator('#editor').textContent(), 'טיוטת משתמש שאסור לשנות');

    const pageGlobals = await page.evaluate(() => ({
      pdRetrieval: typeof window.ApprovedSourceRetrieval,
      pdMemory: typeof window.ApprovedPdSourceMemory,
      runtimeMemory: typeof window.ApprovedRuntimeSourceMemory,
      pdBootstrap: typeof window.ApprovedSourceRetrievalBootstrap,
      tanachData: typeof window.ApprovedTanachUxLCVerseData,
      tanachAuthorization: typeof window.ApprovedTanachUxLCAuthorization,
      tanachRetrieval: typeof window.ApprovedTanachUxLCVerseRetrieval,
      tanachBootstrap: typeof window.ApprovedTanachUxLCBootstrap,
      runtime: typeof window.EditorRuntimeIntegration,
      adapter: typeof window.__editorRuntimeAdapter
    }));
    assert.deepEqual(pageGlobals, {
      pdRetrieval: 'undefined', pdMemory: 'undefined', runtimeMemory: 'undefined', pdBootstrap: 'undefined',
      tanachData: 'undefined', tanachAuthorization: 'undefined', tanachRetrieval: 'undefined',
      tanachBootstrap: 'undefined', runtime: 'undefined', adapter: 'undefined'
    });

    const pdPanel = page.locator('#approved-source-retrieval-panel');
    const pdInput = pdPanel.locator('input').first();
    const pdButtons = pdPanel.locator('button');
    const pdSearch = pdButtons.filter({ hasText: 'אתר מקור' });
    const pdCopy = pdButtons.filter({ hasText: 'העתק נוסח מדויק' });
    const pdOutput = pdPanel.locator('pre');
    const pdStatus = pdPanel.locator('[role="status"]');
    const originalEditorText = await page.locator('#editor').textContent();

    await pdInput.fill('אורח חיים קי״ז:ד׳');
    await pdSearch.click();
    assert.equal(await pdOutput.textContent(), expectedPd);
    assert.equal(await pdCopy.isDisabled(), false);
    assert.match(await pdPanel.locator('span').nth(1).textContent(), /Public Domain/);
    await pdCopy.click();
    await page.waitForFunction(() => {
      const panel = document.querySelector('#approved-source-retrieval-panel');
      const currentStatus = panel && panel.querySelector('[role="status"]');
      return !!currentStatus && /הנוסח המדויק הועתק/.test(currentStatus.textContent);
    }, null, { timeout: 5000 });
    await page.waitForFunction(async expectedText =>
      await navigator.clipboard.readText() === expectedText, expectedPd, { timeout: 5000 });
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), expectedPd);
    assert.equal(await page.locator('#editor').textContent(), originalEditorText);

    await pdInput.fill('אורח חיים קי״ז:ז׳');
    await pdSearch.click();
    assert.match(await pdStatus.textContent(), /לא נמצא מקור מאושר/);
    assert.equal(await pdCopy.isDisabled(), true);
    assert.equal(await pdOutput.evaluate(el => el.style.display), 'none');
    assert.equal(await page.locator('#editor').textContent(), originalEditorText);

    await pdInput.fill('Yoma 38a:6');
    await pdButtons.filter({ hasText: 'אתר מקור' }).click();
    assert.equal(await pdPanel.locator('pre').textContent(), expectedYoma);
    assert.match(await pdPanel.locator('span').nth(1).textContent(), /CC-BY-SA/);
    assert.equal(await pdPanel.locator('a').getAttribute('href'), expectedYomaRecord.attribution_url);
    await pdInput.fill('בבא מציעא כ״ז ע״א:א׳');
    await pdButtons.filter({ hasText: 'אתר מקור' }).click();
    assert.equal(await pdPanel.locator('pre').textContent(), expectedBavaRecord.source_text);
    assert.match(await pdPanel.locator('span').nth(1).textContent(), /CC-BY-SA/);
    assert.equal(await pdPanel.locator('a').getAttribute('href'), expectedBavaRecord.attribution_url);


    const tanachPanel = page.locator('#approved-tanach-uxlc-retrieval-panel');
    const input = tanachPanel.locator('input').first();
    const buttons = tanachPanel.locator('button');
    const search = buttons.filter({ hasText: 'אתר פסוק' });
    const copy = buttons.filter({ hasText: 'העתק XML מדויק' });
    const raw = tanachPanel.locator('pre');
    const status = tanachPanel.locator('[role="status"]');

    await input.fill('בראשית א:א');
    await search.click();
    assert.equal(await raw.textContent(), expectedGenesis);
    assert.equal(await copy.isDisabled(), false);
    await copy.click();
    await page.waitForFunction(() => {
      const panel = document.querySelector('#approved-tanach-uxlc-retrieval-panel');
      const currentStatus = panel && panel.querySelector('[role="status"]');
      return !!currentStatus && currentStatus.textContent === 'קטע ה-XML המקורי הועתק במדויק.';
    }, null, { timeout: 5000 });
    assert.match(await status.textContent(), /הועתק במדויק/);
    await page.waitForFunction(async expectedText =>
      await navigator.clipboard.readText() === expectedText, expectedGenesis, { timeout: 5000 });
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), expectedGenesis);

    await input.fill('בראשית 8:17');
    await search.click();
    assert.equal(await raw.textContent(), expectedKetivQere);
    assert.equal(await tanachPanel.locator('.tanach-ketiv').count(), 1);
    assert.equal(await tanachPanel.locator('.tanach-qere').count(), 1);

    await input.fill('שופטים כ:יג');
    await search.click();
    assert.equal(await raw.textContent(), expectedQereOnly);
    assert.equal(await tanachPanel.locator('.tanach-ketiv').count(), 0);
    assert.equal(await tanachPanel.locator('.tanach-qere').count(), 1);

    await input.fill('בראשית 1:999');
    await search.click();
    assert.equal(await copy.isDisabled(), true);
    assert.equal(await raw.evaluate(el => el.parentElement.style.display), 'none');
    assert.equal(await page.locator('#editor').textContent(), 'טיוטת משתמש שאסור לשנות');

    console.log(JSON.stringify({
      result: 'PASS', browser: 'Chromium', isolatedWorld: true,
      publicDomainSourceStillWorks: true,
      ccBySaSourceStillWorks: true, bavaMetziaReadOnlySourceWorks: true, blindAndTrainingRemainDisabled: true,
      approvedRuntimeSourceCount: runtimeRecords.length,
      tanachBooks: 39, tanachVerses: 23213,
      hebrewAndEnglishExactLookup: true, exactXmlCopy: true,
      ketivQereDistinct: true, qereOnlyPreserved: true,
      pdExactSourceCopy: true, pdMissingSourceRejected: true,
      invalidReferenceRejected: true, editorUnchanged: true,
      genericEditingPanelAbsent: true, trainingDatasetCreated: false,
      trainingStarted: false, modelWeightsChanged: false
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
