from web.html_export import generate_html, save_html_to_disk


def test_generate_html_contains_report_content():
    html = generate_html(
        {
            "investment_plan": "最终建议：谨慎持有。",
            "market_report": "A股测试报告：中文内容应能正常导出。",
            "final_trade_decision": "最终决策：HOLD。",
        },
        ticker="300604",
        trade_date="2026-05-19",
        signal="HOLD",
    )

    assert "<!doctype html>" in html.lower()
    assert "TradingAgents-Astock" in html
    assert "300604" in html
    assert "最终建议：谨慎持有。" in html
    assert "A股测试报告：中文内容应能正常导出。" in html


def test_save_html_to_disk_writes_html_file(tmp_path):
    html = "<!doctype html><html><body>报告</body></html>"

    saved_path = save_html_to_disk(
        html,
        ticker="300604",
        trade_date="2026-05-19",
        output_dir=tmp_path,
    )

    assert saved_path == tmp_path / "TradingAgents-Astock_300604_2026-05-19.html"
    assert saved_path.read_text(encoding="utf-8") == html
