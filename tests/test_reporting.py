def test_report_imports():
    from app.reporting.generator import mitre_tags
    assert "T1105" in mitre_tags(["wget observed"])
