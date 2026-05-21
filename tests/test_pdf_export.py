from web.pdf_export import generate_pdf


def test_generate_pdf_supports_chinese_text():
    pdf_bytes = generate_pdf(
        {
            "market_report": "A股测试报告：中文内容应能正常导出。",
            "final_trade_decision": "最终决策：持有。",
        },
        ticker="300604",
        trade_date="2026-05-18",
        signal="HOLD",
    )

    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000
