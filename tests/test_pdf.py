"""Smoke tests for the PDF report generator."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.tools.pdf_report import _esc, generate_pdf


def _sample_result() -> dict:
    return {
        "query": "Series A AI startups in the US hiring sales & engineering",
        "confidence": 0.82,
        "total_duration_ms": 12345,
        "retries": 1,
        "plan": {"strategy": "Focus on <fast-growing> AI companies"},
        "results": [
            {
                "company": {
                    "company_id": "c1",
                    "name": "Acme & Co",
                    "industry": "ai",
                    "geography": "us",
                    "employee_count": 120,
                    "funding_stage": "series_a",
                    "domain": "acme.example",
                    "description": "Builds <agents> for sales teams",
                },
                "hiring": {
                    "open_roles": 15,
                    "engineering_roles": 8,
                    "sales_roles": 4,
                    "notable_roles": ["Head of Sales", "ML Engineer"],
                },
                "growth": {
                    "revenue_estimate": "$5M-$10M",
                    "employee_growth_6m": 0.3,
                    "web_traffic_trend": "up",
                },
                "tech_stack": {"detected_technologies": ["Python", "React"]},
                "competitors": {
                    "likely_competitors": ["Globex"],
                    "churn_indicators": ["pricing complaints"],
                },
            },
        ],
        "icp_scores": [
            {
                "company_id": "c1",
                "composite_score": 0.78,
                "fit_score": 0.8,
                "intent_score": 0.7,
                "growth_score": 0.85,
                "breakdown": {"industry": 1.0},
            },
        ],
        "gtm_strategy": {
            "strategies": [
                {
                    "company_id": "c1",
                    "recommended_channel": "email",
                    "hooks": [{"persona": "VP Sales", "hook": "Scale outbound", "angle": "growth"}],
                    "email_snippets": [
                        {"persona": "VP Sales", "subject": "Quick idea", "body": "Hi,\nShort note."},
                    ],
                    "competitive_positioning": "Cheaper than Globex",
                },
            ],
        },
        "reasoning_trace": [
            {"agent": "planner", "status": "success", "duration_ms": 120.0, "attempt": 1},
            {"agent": "critic", "status": "success", "duration_ms": None, "attempt": 2},
        ],
    }


def test_generate_pdf_full_result_returns_pdf_bytes():
    pdf = generate_pdf(_sample_result())
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF-")
    assert b"%%EOF" in pdf[-1024:]


def test_generate_pdf_empty_result_does_not_crash():
    pdf = generate_pdf({})
    assert pdf.startswith(b"%PDF-")


def test_email_body_newlines_become_line_breaks(monkeypatch):
    import src.tools.pdf_report as pdf_report

    texts = []
    real_paragraph = pdf_report.Paragraph

    def recording_paragraph(text, *args, **kwargs):
        texts.append(text)
        return real_paragraph(text, *args, **kwargs)

    monkeypatch.setattr(pdf_report, "Paragraph", recording_paragraph)
    result = _sample_result()
    result["gtm_strategy"]["strategies"][0]["email_snippets"][0]["body"] = "Hi <team>,\nShort note."
    generate_pdf(result)

    assert "Hi &lt;team&gt;,<br/>Short note." in texts
    assert not any("&lt;br/&gt;" in t for t in texts)


def test_esc_escapes_xml_special_chars():
    assert _esc("a & b <c> \"d\" 'e'") == "a &amp; b &lt;c&gt; &quot;d&quot; &#39;e&#39;"
    assert _esc("") == ""
