"""Generate standalone HTML reports from analysis results."""

from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path
from typing import Any


_ANALYST_SECTIONS = [
    ("market_report", "技术分析"),
    ("sentiment_report", "市场情绪"),
    ("news_report", "新闻舆情"),
    ("fundamentals_report", "基本面"),
    ("policy_report", "政策分析"),
    ("hot_money_report", "游资追踪"),
    ("lockup_report", "解禁/减持"),
]


def _strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>\s*", "", text, flags=re.DOTALL).strip()


def _format_text(text: Any) -> str:
    cleaned = _strip_think(str(text))
    return html.escape(cleaned).replace("\n", "<br>\n")


def _signal_class(signal: str) -> str:
    s = signal.upper()
    if "BUY" in s:
        return "buy"
    if "SELL" in s:
        return "sell"
    return "hold"


def _section(title: str, content: Any) -> str:
    if not content:
        return ""
    return f"""
    <section class="section">
      <h2>{html.escape(title)}</h2>
      <div class="content">{_format_text(content)}</div>
    </section>
    """


def generate_html(
    final_state: dict[str, Any],
    ticker: str,
    trade_date: str,
    signal: str,
) -> str:
    """Generate a complete standalone HTML report."""
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    signal_upper = html.escape(signal.upper())
    signal_class = _signal_class(signal)

    body_sections: list[str] = []

    investment_plan = final_state.get("investment_plan", "")
    if investment_plan:
        body_sections.append(_section("最终投资建议", investment_plan))

    for key, title in _ANALYST_SECTIONS:
        content = final_state.get(key, "")
        if content:
            body_sections.append(_section(title, content))

    debate = final_state.get("investment_debate_state")
    if isinstance(debate, dict):
        parts = []
        if debate.get("bull_history"):
            parts.append(f"【多方观点】\n{debate['bull_history']}")
        if debate.get("bear_history"):
            parts.append(f"【空方观点】\n{debate['bear_history']}")
        if debate.get("judge_decision"):
            parts.append(f"【研究经理】\n{debate['judge_decision']}")
        if parts:
            body_sections.append(_section("多空辩论", "\n\n".join(parts)))

    trader_decision = final_state.get("trader_investment_decision", "")
    if trader_decision:
        body_sections.append(_section("交易员决策", trader_decision))

    risk = final_state.get("risk_debate_state")
    if isinstance(risk, dict):
        parts = []
        for key_name, label in [
            ("aggressive_history", "激进观点"),
            ("conservative_history", "保守观点"),
            ("neutral_history", "中性观点"),
        ]:
            if risk.get(key_name):
                parts.append(f"【{label}】\n{risk[key_name]}")
        if risk.get("judge_decision"):
            parts.append(f"【风控决策】\n{risk['judge_decision']}")
        if parts:
            body_sections.append(_section("风控评估", "\n\n".join(parts)))

    final_decision = final_state.get("final_trade_decision", "")
    if final_decision:
        body_sections.append(_section("最终决策", final_decision))

    data_quality = final_state.get("data_quality_summary", "")
    if data_quality:
        body_sections.append(_section("数据质量", data_quality))

    sections_html = "\n".join(body_sections) or _section("报告内容", "暂无报告内容")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TradingAgents-Astock {html.escape(ticker)} {html.escape(trade_date)}</title>
  <style>
    :root {{
      color-scheme: light;
      --accent: #ff5a1f;
      --text: #1f2937;
      --muted: #6b7280;
      --line: #e5e7eb;
      --bg: #f8fafc;
      --panel: #ffffff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif;
      line-height: 1.72;
    }}
    main {{
      max-width: 980px;
      margin: 0 auto;
      padding: 40px 24px 64px;
    }}
    .hero {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 12px;
      padding: 32px;
      text-align: center;
      box-shadow: 0 12px 30px rgba(15, 23, 42, 0.06);
    }}
    .brand {{ color: var(--accent); font-weight: 800; letter-spacing: 0; }}
    h1 {{ margin: 8px 0 12px; font-size: 32px; }}
    .meta {{ color: var(--muted); font-size: 14px; }}
    .signal {{
      display: inline-block;
      margin-top: 22px;
      padding: 10px 22px;
      border-radius: 8px;
      font-size: 32px;
      font-weight: 800;
      letter-spacing: 0;
    }}
    .signal.buy {{ color: #16a34a; background: #dcfce7; }}
    .signal.sell {{ color: #dc2626; background: #fee2e2; }}
    .signal.hold {{ color: #b45309; background: #fef3c7; }}
    .notice {{ margin-top: 18px; color: var(--muted); font-size: 13px; }}
    .section {{
      margin-top: 22px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 24px;
    }}
    h2 {{
      margin: 0 0 14px;
      color: var(--accent);
      font-size: 22px;
    }}
    .content {{
      white-space: normal;
      overflow-wrap: anywhere;
    }}
    footer {{
      margin-top: 32px;
      color: var(--muted);
      text-align: center;
      font-size: 12px;
    }}
  </style>
</head>
<body>
  <main>
    <header class="hero">
      <div class="brand">TradingAgents-Astock</div>
      <h1>A股多Agent投研分析报告</h1>
      <div class="meta">股票代码：{html.escape(ticker)} · 分析日期：{html.escape(trade_date)} · 生成时间：{generated_at}</div>
      <div class="signal {signal_class}">{signal_upper}</div>
      <div class="notice">本报告由 AI 自动生成，仅供学习研究与技术演示，不构成任何投资建议。</div>
    </header>
    {sections_html}
    <footer>Generated by TradingAgents-Astock</footer>
  </main>
</body>
</html>
"""


def save_html_to_disk(
    html_content: str,
    ticker: str,
    trade_date: str,
    output_dir: Path | str = Path("reports") / "html",
) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    file_path = output_path / f"TradingAgents-Astock_{ticker}_{trade_date}.html"
    file_path.write_text(html_content, encoding="utf-8")
    return file_path
