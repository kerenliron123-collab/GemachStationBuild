/* Read-only Torah source bridge for research staging; never writes into the editor. */
(function (root) {
  'use strict';
  const REQUIRED = ['reference_checked','edition_checked','source_text_checked','license_checked','attribution_checked'];
  const SCOPE = 'exact_source_preservation_only';
  const nonempty = x => typeof x === 'string' && x.trim().length > 0;
  const httpUrl = (x, https) => { try { const u = new URL(x); return nonempty(x) && (https ? u.protocol === 'https:' : ['https:','http:'].includes(u.protocol)); } catch (_) { return false; } };

  async function sha256(text, subtle) {
    if (subtle === null) throw Error('webcrypto_unavailable');
    const c = subtle || (root.crypto && root.crypto.subtle);
    if (!c || !c.digest) throw Error('webcrypto_unavailable');
    const hash = await c.digest('SHA-256', new TextEncoder().encode(text));
    return [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2,'0')).join('');
  }

  async function validate(record, options) {
    const fail = reason => ({ eligible:false, reason });
    const o = options || {};
    if (!record || typeof record !== 'object' || Array.isArray(record)) return fail('invalid_record');
    if (!nonempty(record.approval_id)) return fail('approval_id_missing');
    if (record.status !== 'approved') return fail('source_not_approved');
    if (record.approval_type !== 'exact_source_preservation') return fail('unsupported_approval_type');
    if (record.approval_scope !== SCOPE) return fail('approval_scope_missing_or_too_broad');
    if (record.model_rewrite_approval !== false) return fail('model_rewrite_not_explicitly_disallowed');
    if (record.license_conflict_detected === true) return fail('license_conflict_detected');
    if (!nonempty(record.reference) || !nonempty(record.source_text)) return fail('source_text_or_reference_missing');
    if (record.approved_text !== record.source_text) return fail('approved_text_differs_from_source');
    if (!/^[a-f0-9]{64}$/i.test(record.source_text_sha256 || '')) return fail('source_sha256_invalid');
    let digest;
    try { digest = await sha256(record.source_text, o.subtle); }
    catch (_) { return fail('webcrypto_unavailable'); }
    if (digest !== record.source_text_sha256.toLowerCase()) return fail('source_sha256_mismatch');
    if (!record.source_checks || REQUIRED.some(k => record.source_checks[k] !== true)) return fail('source_checks_incomplete');
    const consent = record.user_consent;
    if (!consent || consent.received !== true || consent.scope !== SCOPE || !nonempty(consent.evidence)) return fail('user_consent_incomplete');
    if (consent.source_text_sha256 !== record.source_text_sha256) return fail('user_consent_hash_mismatch');
    if (record.approved_by !== 'user_explicit_chat_approval') return fail('explicit_user_approval_missing');
    if (!nonempty(record.version_title) || !nonempty(record.license)) return fail('edition_or_license_missing');
    if (!httpUrl(record.attribution_url, true)) return fail('canonical_attribution_missing');
    const p = record.source_verification_provenance;
    if (!p || p.reviewer_type !== 'assistant_independent_source_audit' || p.source_text_sha256 !== record.source_text_sha256 || p.canonical_attribution_url !== record.attribution_url) return fail('source_provenance_invalid');
    if (!p.evidence_by_check) return fail('source_evidence_incomplete');
    for (const k of REQUIRED) if (!Array.isArray(p.evidence_by_check[k]) || !p.evidence_by_check[k].length || p.evidence_by_check[k].some(u => !httpUrl(u, false))) return fail('source_audit_evidence_incomplete:' + k);
    return { eligible:true, reason:'exact_copy_only_read_only_review', approval_id:record.approval_id, reference:record.reference, work:record.work || '', source_text:record.source_text, source_sha256:digest, attribution_url:record.attribution_url };
  }

  function parseJsonl(text) {
    if (typeof text !== 'string') throw TypeError('jsonl_text_must_be_string');
    const records = [], errors = [], lines = text.split(/\r?\n/);
    if (lines.length > 1001) throw Error('too_many_jsonl_lines');
    lines.forEach((line, i) => {
      if (!line.trim()) return;
      try { const x = JSON.parse(line); if (!x || typeof x !== 'object' || Array.isArray(x)) errors.push({line:i+1,reason:'record_must_be_object'}); else records.push(x); }
      catch (_) { errors.push({line:i+1,reason:'invalid_json'}); }
    });
    return { records, errors };
  }

  function mount(options) {
    const o = options || {}, doc = o.document || root.document;
    if (!doc || !doc.body) throw Error('document_required');
    if (doc.getElementById('torah-source-review-bridge')) return { mounted:false, reason:'already_mounted' };
    const make = (tag, text, attrs) => { const n = doc.createElement(tag); if (text !== undefined) n.textContent = text; Object.entries(attrs || {}).forEach(([k,v]) => n.setAttribute(k,v)); return n; };
    const host = make('details'); host.id = 'torah-source-review-bridge';
    Object.assign(host.style,{position:'fixed',left:'14px',bottom:'14px',zIndex:'2147483000',direction:'rtl',background:'#fff',color:'#17212b',border:'1px solid #9aa9b7',borderRadius:'10px',padding:'10px',width:'min(410px,calc(100vw - 32px))',maxHeight:'70vh',overflow:'auto',boxShadow:'0 4px 20px #0004',font:'14px/1.5 Arial'});
    host.appendChild(make('summary','מקורות מדויקים — בדיקה בלבד'));
    host.appendChild(make('p','קריאה והעתקה בלבד. אין הזרקה לעורך, אין שמירה ואין הפעלת מודל. הדבקה ידנית בעורך עשויה לעבור עיבוד רגיל; יש לבדוק את הטקסט לאחר ההדבקה.'));
    const input = make('input'); input.type='file'; input.accept='.jsonl,.txt'; input.style.width='100%'; host.appendChild(input);
    const status = make('p','בחרי את human_approvals.jsonl המקומי.'); host.appendChild(status);
    const select = make('select'); select.disabled=true; select.style.width='100%'; host.appendChild(select);
    const preview = make('textarea'); preview.readOnly=true; preview.dir='rtl'; preview.style.cssText='width:100%;height:150px;box-sizing:border-box;margin-top:8px'; host.appendChild(preview);
    const copy = make('button','העתק נוסח מדויק'); copy.type='button'; copy.disabled=true; host.appendChild(copy);
    const link = make('a','פתיחת מקור וייחוס'); link.target='_blank'; link.rel='noopener noreferrer'; link.hidden=true; host.appendChild(link);
    doc.body.appendChild(host);
    let approved=[], chosen=null, disposed=false;
    input.addEventListener('change', async () => {
      approved=[]; chosen=null; preview.value=''; copy.disabled=true; link.hidden=true; select.replaceChildren(); select.disabled=true;
      const file=input.files && input.files[0]; if(!file)return;
      if(file.size>2*1024*1024){status.textContent='הקובץ גדול מדי (מגבלת 2MB).';return;}
      try {
        const parsed=parseJsonl(await file.text());
        const checked=await Promise.all(parsed.records.map(r=>validate(r,{subtle:o.subtle})));
        const ids=new Set(); approved=checked.filter(x=>x.eligible && !ids.has(x.approval_id) && ids.add(x.approval_id));
        select.appendChild(make('option','בחר מקור',{value:''}));
        approved.forEach((x,i)=>select.appendChild(make('option',[x.reference,x.work].filter(Boolean).join(' — '),{value:String(i)})));
        select.disabled=!approved.length;
        status.textContent='רשומות: '+parsed.records.length+'; עברו אימות מלא: '+approved.length+'; נחסמו: '+(checked.length-approved.length)+'; שורות פגומות: '+parsed.errors.length+'.';
      } catch(e) { status.textContent='טעינת המקורות נכשלה: '+(e.message || 'שגיאה'); }
    });
    select.addEventListener('change',()=>{
      const i=Number(select.value); chosen=Number.isInteger(i)&&i>=0?approved[i]||null:null;
      preview.value=chosen?chosen.source_text:''; copy.disabled=!chosen; link.hidden=!chosen;
      if(chosen)link.href=chosen.attribution_url;
    });
    copy.addEventListener('click',async()=>{
      if(!chosen||disposed)return;
      const clipboard=o.clipboard||(root.navigator&&root.navigator.clipboard);
      try { if(!clipboard||!clipboard.writeText)throw Error(); await clipboard.writeText(chosen.source_text); status.textContent='הנוסח המדויק הועתק ללוח בלבד.'; }
      catch(_){preview.focus();preview.select();status.textContent='העתקה אוטומטית לא זמינה; הנוסח סומן להעתקה ידנית.';}
    });
    return {mounted:true,dispose(){disposed=true;approved=[];chosen=null;if(host.parentNode)host.parentNode.removeChild(host);}};
  }

  const api = Object.freeze({ REQUIRED_CHECKS:REQUIRED, validateSourceRecord:validate, parseApprovalJsonl:parseJsonl, mount });
  if (typeof module !== 'undefined' && module.exports) module.exports=api;
  root.TorahSourceReviewBridge=api;
})(typeof window !== 'undefined' ? window : globalThis);
