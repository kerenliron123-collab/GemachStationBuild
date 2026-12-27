from audit_nli_public_domain_candidates import classify_page

def test_unrestricted_public_domain():
    html = """<html><h1>תלמוד בבלי</h1><p>נחלת הכלל שימוש חופשי</p>
    <p>מותר להשתמש בפריט לכל מטרה לרבות שימוש מסחרי.</p></html>"""
    result = classify_page(html)
    assert result["classification"] == "verified_public_domain_unrestricted"
    assert result["commercial_use_explicit"] is True

def test_noncommercial_only_is_rejected():
    html = """<html><h1>תלמוד בבלי</h1><p>נחלת הכלל</p>
    <p>השימוש בפריט מותר לשימוש לא מסחרי בלבד.</p></html>"""
    result = classify_page(html)
    assert result["classification"] == "public_domain_restricted_noncommercial"
    assert result["eligible_for_candidate_pool"] is False

def test_missing_commercial_scope_is_not_assumed():
    html = """<html><p>נחלת הכלל</p><p>שימוש חופשי</p></html>"""
    result = classify_page(html)
    assert result["classification"] == "public_domain_scope_unclear"
    assert result["eligible_for_candidate_pool"] is False

def test_attribution_requirement_detected():
    html = """<html><p>נחלת הכלל שימוש חופשי</p>
    <p>מותר להשתמש בפריט לכל מטרה לרבות שימוש מסחרי.</p>
    <p>בכל שימוש יש לציין את מקור הפריט בנוסח הבא: Library.</p></html>"""
    result = classify_page(html)
    assert result["classification"] == "verified_public_domain_unrestricted"
    assert result["attribution_required"] is True
