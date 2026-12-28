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
  const records = require('../approved_pd_source_memory_data.js');
  const expected = records[0].source_text;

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

    const panel = page.locator('#approved-source-retrieval-panel');
    assert.equal(await page.locator('#approved-source-retrieval-host').count(), 1);
    assert.equal(await page.locator('#editor-integration-panel').count(), 0);
    assert.equal(await page.locator('#editor').textContent(), 'טיוטת משתמש שאסור לשנות');

    // The package must not expose extension internals to the page's MAIN world.
    const pageGlobals = await page.evaluate(() => ({
      retrieval: typeof window.ApprovedSourceRetrieval,
      memory: typeof window.ApprovedPdSourceMemory,
      bootstrap: typeof window.ApprovedSourceRetrievalBootstrap,
      runtime: typeof window.EditorRuntimeIntegration,
      adapter: typeof window.__editorRuntimeAdapter
    }));
    assert.deepEqual(pageGlobals, {
      retrieval: 'undefined',
      memory: 'undefined',
      bootstrap: 'undefined',
      runtime: 'undefined',
      adapter: 'undefined'
    });

    const input = panel.locator('input').first();
    const buttons = panel.locator('button');
    const search = buttons.filter({ hasText: 'אתר מקור' });
    const copy = buttons.filter({ hasText: 'העתק נוסח מדויק' });
    const output = panel.locator('pre');
    const message = panel.locator('[role="status"]');

    await input.fill('אורח חיים קי״ז:ד׳');
    await search.click();
    assert.equal(await output.textContent(), expected);
    assert.equal(await copy.isDisabled(), false);
    await copy.click();
    await page.waitForFunction(() => {
      const status = document.querySelector('#approved-source-retrieval-panel [role="status"]');
      return !!status && status.textContent !== 'נמצא מקור מאומת. הנוסח מוצג ללא שינוי.';
    }, null, { timeout: 5000 });
    assert.match(await message.textContent(), /הועתק/);
    await page.waitForFunction(async expectedText =>
      await navigator.clipboard.readText() === expectedText, expected, { timeout: 5000 });
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), expected);

    await input.fill('אורח חיים קי״ז:ה׳');
    await search.click();
    assert.equal(await output.evaluate(el => el.style.display), 'none');
    assert.equal(await copy.isDisabled(), true);
    assert.equal(await page.locator('#editor').textContent(), 'טיוטת משתמש שאסור לשנות');

    console.log(JSON.stringify({
      result: 'PASS',
      browser: 'Chromium',
      mounted: true,
      isolatedWorld: true,
      verifiedSources: 1,
      hebrewLookup: true,
      exactCopy: true,
      wrongReferenceRejected: true,
      editorUnchanged: true,
      genericEditingPanelAbsent: true,
      trainingAuthorized: 0,
      modelWeightsChanged: false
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
