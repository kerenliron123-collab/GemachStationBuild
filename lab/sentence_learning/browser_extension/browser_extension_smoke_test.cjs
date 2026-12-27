'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),http=require('node:http'),os=require('node:os'),path=require('node:path');
const {chromium}=require('playwright');
async function main(){
 const i=process.argv.indexOf('--extension-dir'); if(i<0) throw new Error('--extension-dir required');
 const extensionDir=path.resolve(process.argv[i+1]);
 const html=fs.readFileSync(path.join(__dirname,'fixtures','editor_contract.html'),'utf8');
 const records=require('../approved_pd_source_memory_data.js'),expected=records[0].source_text;
 const server=http.createServer((req,res)=>{res.writeHead(200,{'content-type':'text/html; charset=utf-8'});res.end(html);});
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const port=server.address().port,userData=fs.mkdtempSync(path.join(os.tmpdir(),'torah-source-chrome-'));
 let context;
 try{
  context=await chromium.launchPersistentContext(userData,{headless:false,args:['--no-sandbox','--disable-dev-shm-usage','--disable-extensions-except='+extensionDir,'--load-extension='+extensionDir]});
  const page=await context.newPage(); await page.goto('http://127.0.0.1:'+port+'/editor/style-editor.html',{waitUntil:'load'});
  await page.waitForSelector('#approved-source-retrieval-panel',{timeout:12000});
  const status=await page.evaluate(()=>window.EditorIntegrationStatus);
  assert.equal(status.installed,true); assert.equal(status.approvedSourceRetrieval.ready,true);
  assert.equal(status.approvedSourceRetrieval.verifiedSources,1); assert.equal(status.approvedSourceRetrieval.trainingAuthorized,0);
  assert.equal(status.approvedSourceRetrieval.modelWeightsChanged,false);
  const panel=page.locator('#approved-source-retrieval-panel'),input=panel.locator('input').first(),buttons=panel.locator('button');
  const search=buttons.filter({hasText:'אתר מקור'}),copy=buttons.filter({hasText:'העתק נוסח מדויק'}),output=panel.locator('pre'),message=panel.locator('[role="status"]');
  await input.fill('אורח חיים קי״ז:ד׳'); await search.click(); assert.equal(await output.textContent(),expected);
  await copy.click(); assert.equal(await page.evaluate(()=>window.__approvedSourceCopied),expected);
  await input.fill('אורח חיים קי״ז:ה׳'); await search.click(); assert.equal(await output.evaluate(el=>el.style.display),'none');
  assert.equal(await page.locator('#editor').textContent(),'טיוטת משתמש שאסור לשנות');
  console.log(JSON.stringify({result:'PASS',browser:'Chromium',mounted:true,verifiedSources:1,hebrewLookup:true,exactCopy:true,wrongReferenceRejected:true,editorUnchanged:true,trainingAuthorized:0,modelWeightsChanged:false},null,2));
 }finally{if(context)await context.close();await new Promise(resolve=>server.close(resolve));fs.rmSync(userData,{recursive:true,force:true});}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
