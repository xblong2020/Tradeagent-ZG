from web.html_export import save_html_to_disk


def test_report_viewer_html_save_helper_writes_html_file(tmp_path):
    html = "<!doctype html><html><body>报告</body></html>"

    saved_path = save_html_to_disk(
        html,
        ticker="300604",
        trade_date="2026-05-18",
        output_dir=tmp_path,
    )

    assert saved_path == tmp_path / "TradingAgents-Astock_300604_2026-05-18.html"
    assert saved_path.read_text(encoding="utf-8") == html
