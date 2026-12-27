#!/usr/bin/env node
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync("lab/training_data/training-rights-review.html", "utf8");
const scriptStart = html.indexOf("<script>");
const scriptEnd = html.indexOf("</script>", scriptStart);
assert.ok(scriptStart >= 0 && scriptEnd > scriptStart, "the rights review form must contain an inline script");
const script = html.slice(scriptStart + 8, scriptEnd);
const start = script.indexOf("function isSa(");
const end = script.indexOf("function updateStatus(");
assert.ok(start >= 0 && end > start, "could not locate the policy helper functions");
const policySource = script.slice(start, end) + "\nglobalThis.validPacket = validPacket;";
const sandbox = { URL };
vm.runInNewContext(policySource, sandbox, { timeout: 1000 });
const validPacket = sandbox.validPacket;

function common(license, eligible = true) {
  const pd = license === "Public Domain";
  return {
    eligible_for_independent_pd_basis_review: eligible,
    decision: "approved_for_independent_review",
    rights_basis: pd ? "public_domain_verified" : "cc_license_terms_checked",
    jurisdiction: pd ? "Israel" : "",
    license_version: pd ? "" : "4.0",
    rights_holder_or_basis: pd ? "ראיית נחלת הכלל למקור המדויק" : "אישור בעל הזכויות",
    evidence_reference: "https://example.org/evidence",
    evidence_sha256: "a".repeat(64),
    ai_training_permission_confirmed: !pd,
    weight_updates_permission_confirmed: !pd,
    public_domain_training_scope_assessed: pd,
    public_domain_weight_update_scope_assessed: pd,
    commercial_use_status: "not_in_scope",
    distribution_plan: "internal_only",
    attribution_plan_confirmed: true,
    share_alike_plan_confirmed: license === "CC-BY-SA",
    reviewer_name: "בודק",
    reviewer_role: "בודק זכויות",
    authorized_to_submit_for_review: true,
    user_scope_acknowledged: true
  };
}

const pd = common("Public Domain");
assert.equal(validPacket({ license: "Public Domain", eligible_for_independent_pd_basis_review: true }, pd), true,
  "an eligible PD packet should pass without fictitious rights-holder permission flags");
const pdNotEligible = common("Public Domain", false);
assert.equal(validPacket({ license: "Public Domain", eligible_for_independent_pd_basis_review: false }, pdNotEligible), false,
  "a PD source without exact-source audit eligibility must not be submitted for review");
const pdMissingScope = { ...pd, public_domain_weight_update_scope_assessed: false };
assert.equal(validPacket({ license: "Public Domain", eligible_for_independent_pd_basis_review: true }, pdMissingScope), false,
  "PD must not pass without the model-weight scope assessment");

const cc = common("CC-BY-SA");
assert.equal(validPacket({ license: "CC-BY-SA", eligible_for_independent_pd_basis_review: true }, cc), true,
  "CC-BY-SA should require and accept explicit SFT/LoRA and weight-update permission plus ShareAlike planning");
const ccMissingPermission = { ...cc, ai_training_permission_confirmed: false };
assert.equal(validPacket({ license: "CC-BY-SA", eligible_for_independent_pd_basis_review: true }, ccMissingPermission), false,
  "CC sources must retain explicit rights-holder permission requirements");

assert.match(html, /row\.note_he/);
assert.match(html, /row\.version_source_url/);
assert.match(html, /external_source_audit_blockers/);
assert.match(html, /row\.eligible_for_independent_pd_basis_review===true/);
assert.match(html, /data-field="public_domain_training_scope_assessed"/);
assert.match(html, /data-field="public_domain_weight_update_scope_assessed"/);
assert.match(html, /public_domain_training_scope_assessed","public_domain_weight_update_scope_assessed/);

console.log("PD/CC form and eligibility rules passed (5 policy cases + UI binding checks).");
