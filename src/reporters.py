"""
reporters.py - Output formatting and persistence.

Provides:
  print_results_table()          - Console table using tabulate.
  save_outputs()                 - Write Markdown + JSON outputs to disk.
  generate_html_report()         - Single-document visual HTML report.
  generate_combined_html_report()- Multi-document / multi-method combined report.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Dict, List, Optional

from tabulate import tabulate

from src.config import EVALUATION_CRITERIA


# ---------------------------------------------------------------------------
# Console output
# ---------------------------------------------------------------------------

def print_results_table(
    evaluations: Dict,
    extraction_method: str,
    return_str: bool = False,
) -> Optional[str]:
    """
    Print (or return) a formatted comparison table.

    Args:
        evaluations:       Evaluation dict from evaluator.judge_responses().
        extraction_method: Human-readable label for the extraction method used.
        return_str:        If True, return the formatted string instead of printing.
    """
    if not evaluations.get("success"):
        msg = (
            f"\nERROR: Judge model failed to evaluate responses\n"
            f"Error: {evaluations.get('error', 'Unknown error')}"
        )
        if return_str:
            return msg
        print(msg)
        return None

    evals = evaluations["evaluations"]
    out: List[str] = []

    out.append("\n" + "=" * 100)
    out.append(f"MODEL COMPARISON RESULTS - {extraction_method}")
    out.append(f"Judge Model: {evaluations.get('judge_model', 'Unknown')}")
    if evaluations.get("is_mock"):
        out.append("(Demo mode - mock evaluation data)")
    out.append("=" * 100)

    # Detailed scores table
    headers = (
        ["Model"]
        + [c.replace("_", " ").title() for c in EVALUATION_CRITERIA]
        + ["Weighted Total"]
    )
    rows = [
        [e["model"]]
        + [e["scores"][c] for c in EVALUATION_CRITERIA]
        + [f"{e['weighted_total']:.2f}"]
        for e in evals
    ]
    fmt = "github" if return_str else "grid"
    out.append("\nDETAILED SCORES (0-10 per criterion):")
    out.append(tabulate(rows, headers=headers, tablefmt=fmt, stralign="center", numalign="center"))

    # Weights reference
    out.append("\nCRITERIA WEIGHTS (Total: 100%):")
    weight_rows = [
        [c.replace("_", " ").title(), f"{info['weight']}%", info["description"]]
        for c, info in EVALUATION_CRITERIA.items()
    ]
    out.append(tabulate(weight_rows, headers=["Criterion", "Weight", "Description"], tablefmt=fmt))

    # Ranking
    out.append("\nFINAL RANKING:")
    sorted_evals = sorted(evals, key=lambda x: x["weighted_total"], reverse=True)
    ranking_rows = [
        [i + 1, e["model"], f"{e['weighted_total']:.2f}/100"]
        for i, e in enumerate(sorted_evals)
    ]
    out.append(tabulate(ranking_rows, headers=["Rank", "Model", "Weighted Score"], tablefmt=fmt))

    # Judge feedback
    out.append("\nJUDGE FEEDBACK:")
    out.append("=" * 100)
    for e in sorted_evals:
        out.append(f"\n  {e['model']} ({e['weighted_total']:.2f}/100)")
        out.append(f"  {e['feedback']}")

    out.append("\n" + "=" * 100)

    result = "\n".join(out)
    if return_str:
        return result
    print(result)
    return None


# ---------------------------------------------------------------------------
# File persistence
# ---------------------------------------------------------------------------

def save_outputs(
    responses: List[Dict],
    evaluations: Dict,
    extraction_method: str,
    output_dir: str,
) -> None:
    """
    Persist model responses, evaluation JSON, and a Markdown summary to *output_dir*.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Individual model responses as Markdown
    for resp in responses:
        if not resp.get("success"):
            continue
        safe_name = resp["model"].replace("/", "_").replace(":", "_")
        with open(os.path.join(output_dir, f"{safe_name}.md"), "w") as fh:
            fh.write(f"# Model Response: {resp['model']}\n\n")
            fh.write(f"- **Extraction Method:** {extraction_method}\n")
            fh.write(f"- **Timestamp:** {timestamp}\n\n")
            fh.write("## Content\n\n")
            fh.write(resp["content"])
            fh.write("\n\n---\n")
            fh.write(f"**Usage:** {json.dumps(resp.get('usage', {}), indent=2)}\n")

    # Evaluation JSON
    eval_copy = {**evaluations, "extraction_method": extraction_method}
    with open(os.path.join(output_dir, "evaluation_data.json"), "w") as fh:
        json.dump(eval_copy, fh, indent=2)

    # Markdown summary
    markdown = print_results_table(evaluations, extraction_method, return_str=True) or ""
    with open(os.path.join(output_dir, "comparison_report.md"), "w") as fh:
        fh.write("# Model Comparison Report\n\n")
        fh.write(f"- **Date:** {timestamp}\n")
        fh.write(f"- **Extraction Method:** {extraction_method}\n\n")
        fh.write(markdown)

    print(f"\nOutputs saved to: {output_dir}/")
    print(f"   - comparison_report.md")
    print(f"   - evaluation_data.json")


# ---------------------------------------------------------------------------
# HTML report - single document
# ---------------------------------------------------------------------------

def generate_html_report(
    responses: List[Dict],
    evaluations: Dict,
    extraction_method: str,
    doc_name: str,
) -> str:
    """Return a self-contained HTML report for a single document comparison."""
    evals = evaluations["evaluations"]
    judge_model = evaluations.get("judge_model", "Unknown")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sorted_evals = sorted(evals, key=lambda x: x["weighted_total"], reverse=True)

    cards_html = ""
    for i, item in enumerate(sorted_evals):
        cards_html += f"""
        <div class="card">
            <span class="rank-badge rank-{i + 1}">RANK #{i + 1}</span>
            <div style="font-weight:700;font-size:1.2rem;margin-bottom:.5rem">{item['model']}</div>
            <div class="score-value">{item['weighted_total']}</div>
            <div class="score-label">Weighted Score / 100</div>
            <div style="margin-top:1.5rem;font-size:.9rem;color:var(--secondary)">{item['feedback']}</div>
        </div>"""

    crit_headers = "".join(
        f"<th>{c.replace('_', ' ').title()}</th>" for c in EVALUATION_CRITERIA
    )
    heatmap_rows = ""
    for item in evals:
        cells = ""
        for c in EVALUATION_CRITERIA:
            score = item["scores"][c]
            color = f"hsl({score * 12 + 120},70%,45%)"
            cells += f'<td class="heatmap-cell" style="color:{color}">{score}</td>'
        heatmap_rows += (
            f"<tr><td><strong>{item['model']}</strong></td>"
            f"{cells}"
            f"<td><strong>{item['weighted_total']}</strong></td></tr>"
        )

    resp_tabs = ""
    resp_panels = ""
    for i, resp in enumerate(responses):
        active = "active" if i == 0 else ""
        display = "block" if i == 0 else "none"
        content = (
            resp.get("content", "")
            if resp.get("success")
            else f"Error: {resp.get('error', 'Unknown error')}"
        ).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        resp_tabs += (
            f'<button class="tab-btn {active}" onclick="showTab(event,\'tab-{i}\')">'
            f'{resp.get("model", f"Model {i + 1}")}</button>'
        )
        resp_panels += (
            f'<div id="tab-{i}" class="model-tab" style="display:{display}">'
            f"<pre>{content}</pre></div>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1.0">
    <title>Model Comparison: {doc_name}</title>
    <style>
        :root{{--primary:#2563eb;--secondary:#64748b;--bg:#f8fafc;--card:#fff;--text:#1e293b}}
        body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;line-height:1.6;
              color:var(--text);background:var(--bg);margin:0;padding:2rem}}
        .container{{max-width:1200px;margin:0 auto}}
        header{{text-align:center;margin-bottom:3rem}}
        h1{{margin-bottom:.5rem;color:#0f172a}}
        .meta{{color:var(--secondary);font-size:.9rem}}
        .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1.5rem;margin-bottom:3rem}}
        .card{{background:var(--card);padding:1.5rem;border-radius:12px;box-shadow:0 4px 6px -1px rgba(0,0,0,.1)}}
        .rank-badge{{display:inline-block;padding:.25rem .75rem;border-radius:9999px;font-weight:600;font-size:.8rem;margin-bottom:1rem}}
        .rank-1{{background:#fef3c7;color:#92400e}} .rank-2{{background:#f1f5f9;color:#475569}} .rank-3{{background:#ffedd5;color:#9a3412}}
        .score-value{{font-size:2.5rem;font-weight:700;color:var(--primary)}}
        .score-label{{font-size:.9rem;color:var(--secondary)}}
        table{{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;margin-bottom:3rem;box-shadow:0 4px 6px -1px rgba(0,0,0,.1)}}
        th,td{{padding:1rem;text-align:left;border-bottom:1px solid #e2e8f0}}
        th{{background:#f1f5f9;font-weight:600;color:#475569}}
        .heatmap-cell{{text-align:center;font-weight:600}}
        .tab-buttons{{display:flex;gap:.5rem}}
        .tab-btn{{padding:.75rem 1.5rem;background:#e2e8f0;border:none;border-radius:12px 12px 0 0;cursor:pointer;font-weight:600;color:#64748b}}
        .tab-btn.active{{background:var(--card);color:var(--primary)}}
        .model-tab{{background:var(--card);padding:2rem;border-radius:0 0 12px 12px;box-shadow:0 4px 6px -1px rgba(0,0,0,.1)}}
        pre{{white-space:pre-wrap;background:#f1f5f9;padding:1rem;border-radius:8px;font-size:.9rem}}
    </style>
</head>
<body>
<div class="container">
    <header>
        <h1>Model Comparison Report</h1>
        <div class="meta">Document: <strong>{doc_name}</strong> | Method: {extraction_method} | Judge: {judge_model} | {timestamp}</div>
    </header>
    <div class="grid">{cards_html}</div>
    <h2>Detailed Heatmap</h2>
    <div style="overflow-x:auto">
        <table>
            <thead><tr><th>Model</th>{crit_headers}<th>Total</th></tr></thead>
            <tbody>{heatmap_rows}</tbody>
        </table>
    </div>
    <h2>Model Responses</h2>
    <div class="tab-buttons">{resp_tabs}</div>
    {resp_panels}
</div>
<script>
function showTab(evt,id){{
    document.querySelectorAll('.model-tab').forEach(e=>e.style.display='none');
    document.querySelectorAll('.tab-btn').forEach(e=>e.classList.remove('active'));
    document.getElementById(id).style.display='block';
    evt.currentTarget.classList.add('active');
}}
</script>
</body>
</html>"""


# ---------------------------------------------------------------------------
# HTML report - combined multi-document / multi-method
# ---------------------------------------------------------------------------

def generate_combined_html_report(all_results: List[Dict]) -> str:
    """
    Return a single combined HTML report for all documents and extraction methods.

    Args:
        all_results: list of result dicts produced by pipeline.run_comparison_for_document().
                     Each dict must have: doc_name, method, extraction_method,
                     responses, evaluations.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Group by document name preserving insertion order
    docs_map: Dict[str, List] = {}
    for r in all_results:
        docs_map.setdefault(r["doc_name"], []).append(r)

    doc_names = list(docs_map.keys())
    num_docs = len(doc_names)
    num_runs = len(all_results)

    doc_tab_buttons_html = ""
    doc_panels_html = ""

    _method_labels = {"simple": "Simple", "docling": "Docling AI", "raw": "Raw (Direct)"}

    for doc_idx, doc_name in enumerate(doc_names):
        doc_results = docs_map[doc_name]
        doc_active = "active" if doc_idx == 0 else ""
        doc_display = "block" if doc_idx == 0 else "none"

        doc_tab_buttons_html += (
            f'<button class="doc-tab {doc_active}" '
            f"onclick=\"showDoc(event,'doc-{doc_idx}')\">{doc_name}</button>\n"
        )

        method_btns = ""
        method_panels = ""

        for m_idx, result in enumerate(doc_results):
            m_active = "active" if m_idx == 0 else ""
            m_display = "block" if m_idx == 0 else "none"
            m_label = _method_labels.get(result["method"], result["method"].title())

            method_btns += (
                f'<button class="method-tab {m_active}" '
                f"onclick=\"showMethod(event,'doc-{doc_idx}','method-{doc_idx}-{m_idx}')\">"
                f"{m_label}</button>\n"
            )

            evals = result["evaluations"]
            eval_items = evals.get("evaluations", [])
            sorted_evals = sorted(eval_items, key=lambda x: x["weighted_total"], reverse=True)
            judge_name = evals.get("judge_model", "Unknown")
            is_mock = evals.get("is_mock", False)

            rank_labels = ["🥇 RANK #1", "🥈 RANK #2", "🥉 RANK #3"]
            rank_classes = ["rank-1", "rank-2", "rank-3"]
            cards_html = ""
            for ri, e in enumerate(sorted_evals):
                rl = rank_labels[ri] if ri < 3 else f"RANK #{ri + 1}"
                rc = rank_classes[ri] if ri < 3 else "rank-other"
                cards_html += (
                    f'<div class="card {rc}">'
                    f'<div class="rank-badge">{rl}</div>'
                    f'<div class="model-name">{e["model"]}</div>'
                    f'<div class="score-value">{e["weighted_total"]:.2f}</div>'
                    f'<div class="score-label">/ 100 points</div>'
                    f'<p class="feedback">{e["feedback"]}</p>'
                    f"</div>"
                )

            crit_headers = "".join(
                f"<th>{c.replace('_', ' ').title()}</th>" for c in EVALUATION_CRITERIA
            )
            heatmap_rows = ""
            for e in eval_items:
                cells = ""
                for c in EVALUATION_CRITERIA:
                    score = e["scores"].get(c, 0)
                    cells += (
                        f'<td class="heatmap-cell" style="color:hsl({int(score*12+120)},70%,42%)">'
                        f"{score}</td>"
                    )
                heatmap_rows += (
                    f"<tr><td class='model-col'><strong>{e['model']}</strong></td>"
                    f"{cells}"
                    f"<td class='total-col'><strong>{e['weighted_total']:.2f}</strong></td></tr>"
                )

            resp_tabs = ""
            resp_panels = ""
            for ri, resp in enumerate(result["responses"]):
                r_active = "active" if ri == 0 else ""
                r_display = "block" if ri == 0 else "none"
                content = (
                    resp.get("content", "")
                    if resp.get("success")
                    else f"Error: {resp.get('error', 'Unknown error')}"
                ).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                resp_tabs += (
                    f'<button class="resp-tab {r_active}" '
                    f"onclick=\"showResp(event,'resp-{doc_idx}-{m_idx}-{ri}')\">"
                    f"{resp.get('model', f'Model {ri+1}')}</button>"
                )
                resp_panels += (
                    f'<div id="resp-{doc_idx}-{m_idx}-{ri}" class="resp-panel" '
                    f'style="display:{r_display}"><pre>{content}</pre></div>'
                )

            mock_badge = (
                '<span class="mock-badge">Demo Mode (Mock Evaluation)</span>'
                if is_mock else ""
            )
            method_panels += f"""
            <div id="method-{doc_idx}-{m_idx}" class="method-panel" style="display:{m_display}">
                <div class="method-meta">
                    <span class="method-label">{result['extraction_method']}</span>
                    <span class="judge-label">Judge: <strong>{judge_name}</strong></span>
                    {mock_badge}
                </div>
                <div class="cards-grid">{cards_html}</div>
                <h3>Detailed Scores Heatmap</h3>
                <div class="table-wrap">
                    <table>
                        <thead><tr><th>Model</th>{crit_headers}<th>Total</th></tr></thead>
                        <tbody>{heatmap_rows}</tbody>
                    </table>
                </div>
                <h3>Model Responses</h3>
                <div class="resp-tabs">{resp_tabs}</div>
                {resp_panels}
            </div>"""

        show_method_tabs = "flex" if len(doc_results) > 1 else "none"
        doc_panels_html += f"""
        <div id="doc-{doc_idx}" class="doc-panel" style="display:{doc_display}">
            <div class="method-tabs-row" style="display:{show_method_tabs}">{method_btns}</div>
            {method_panels}
        </div>"""

    show_doc_tabs = "flex" if num_docs > 1 else "none"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1.0">
    <title>Model Comparison Report</title>
    <style>
        *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
        body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f1f5f9;color:#1e293b;min-height:100vh}}
        header{{background:#0f172a;color:white;padding:2.5rem 2rem;text-align:center}}
        header h1{{font-size:2rem;font-weight:800;margin-bottom:.5rem;letter-spacing:-.02em}}
        .header-meta{{color:#94a3b8;font-size:.875rem}}
        .container{{max-width:1400px;margin:0 auto;padding:2rem 1.5rem}}
        .doc-tabs-row{{display:flex;gap:0;margin-bottom:1.5rem;border-bottom:2px solid #e2e8f0;overflow-x:auto}}
        .doc-tab{{padding:.75rem 1.75rem;background:none;border:none;border-bottom:3px solid transparent;cursor:pointer;font-size:.95rem;font-weight:600;color:#64748b;margin-bottom:-2px;white-space:nowrap}}
        .doc-tab:hover{{color:#2563eb}} .doc-tab.active{{color:#2563eb;border-bottom-color:#2563eb}}
        .method-tabs-row{{display:flex;gap:.5rem;margin-bottom:1.5rem}}
        .method-tab{{padding:.5rem 1.25rem;background:#e2e8f0;border:none;border-radius:9999px;cursor:pointer;font-size:.875rem;font-weight:600;color:#64748b}}
        .method-tab:hover{{background:#cbd5e1}} .method-tab.active{{background:#2563eb;color:white}}
        .method-meta{{display:flex;align-items:center;gap:.75rem;margin-bottom:2rem;flex-wrap:wrap}}
        .method-label{{background:#dbeafe;color:#1d4ed8;padding:.3rem .8rem;border-radius:6px;font-size:.8rem;font-weight:700}}
        .judge-label{{color:#64748b;font-size:.85rem}}
        .mock-badge{{background:#fef3c7;color:#92400e;padding:.3rem .8rem;border-radius:6px;font-size:.8rem;font-weight:700}}
        .cards-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;margin-bottom:2.5rem}}
        .card{{background:white;padding:1.75rem;border-radius:14px;box-shadow:0 2px 8px rgba(0,0,0,.07);border-top:4px solid #e2e8f0}}
        .rank-1{{border-top-color:#f59e0b}} .rank-2{{border-top-color:#94a3b8}} .rank-3{{border-top-color:#f97316}}
        .rank-badge{{font-size:.75rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:#94a3b8;margin-bottom:.75rem}}
        .rank-1 .rank-badge{{color:#d97706}} .rank-2 .rank-badge{{color:#64748b}} .rank-3 .rank-badge{{color:#c2410c}}
        .model-name{{font-size:.95rem;font-weight:700;color:#0f172a;margin-bottom:1rem;word-break:break-all}}
        .score-value{{font-size:3rem;font-weight:900;color:#2563eb;line-height:1;letter-spacing:-.04em}}
        .score-label{{font-size:.8rem;color:#94a3b8;margin-top:.25rem;margin-bottom:1rem}}
        .feedback{{font-size:.85rem;color:#64748b;line-height:1.65;border-top:1px solid #f1f5f9;padding-top:1rem}}
        h3{{font-size:1rem;font-weight:700;color:#0f172a;margin-bottom:1rem}}
        .table-wrap{{overflow-x:auto;margin-bottom:2.5rem;border-radius:14px;box-shadow:0 2px 8px rgba(0,0,0,.07)}}
        table{{width:100%;border-collapse:collapse;background:white}}
        th,td{{padding:.75rem 1rem;text-align:left;border-bottom:1px solid #f8fafc;font-size:.875rem;white-space:nowrap}}
        th{{background:#f8fafc;font-weight:700;color:#64748b;font-size:.78rem;text-transform:uppercase;letter-spacing:.04em}}
        tr:last-child td{{border-bottom:none}}
        .heatmap-cell{{text-align:center;font-weight:800;font-size:1rem}}
        .model-col{{font-size:.9rem;min-width:180px}} .total-col{{font-size:1rem;min-width:80px}}
        .resp-tabs{{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:0}}
        .resp-tab{{padding:.5rem 1rem;background:#e2e8f0;border:none;border-radius:8px 8px 0 0;cursor:pointer;font-size:.78rem;font-weight:600;color:#64748b;max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
        .resp-tab.active{{background:white;color:#2563eb;box-shadow:0 -2px 6px rgba(0,0,0,.06)}}
        .resp-panel{{background:white;padding:1.5rem;border-radius:0 8px 8px 8px;box-shadow:0 2px 8px rgba(0,0,0,.07);margin-bottom:2.5rem}}
        .resp-panel pre{{white-space:pre-wrap;word-wrap:break-word;font-size:.875rem;line-height:1.75;color:#334155;font-family:inherit}}
    </style>
</head>
<body>
    <header>
        <h1>Model Comparison Report</h1>
        <p class="header-meta">
            Generated: {timestamp} &bull; {num_runs} run(s) &bull; {num_docs} document(s)
        </p>
    </header>
    <div class="container">
        <div class="doc-tabs-row" style="display:{show_doc_tabs}">
            {doc_tab_buttons_html}
        </div>
        {doc_panels_html}
    </div>
    <script>
        function showDoc(evt,id){{
            document.querySelectorAll('.doc-panel').forEach(p=>p.style.display='none');
            document.querySelectorAll('.doc-tab').forEach(t=>t.classList.remove('active'));
            document.getElementById(id).style.display='block';
            evt.currentTarget.classList.add('active');
        }}
        function showMethod(evt,docId,methodId){{
            var dp=document.getElementById(docId);
            dp.querySelectorAll('.method-panel').forEach(p=>p.style.display='none');
            dp.querySelectorAll('.method-tab').forEach(t=>t.classList.remove('active'));
            document.getElementById(methodId).style.display='block';
            evt.currentTarget.classList.add('active');
        }}
        function showResp(evt,respId){{
            var mp=evt.currentTarget.closest('.method-panel');
            mp.querySelectorAll('.resp-panel').forEach(p=>p.style.display='none');
            mp.querySelectorAll('.resp-tab').forEach(t=>t.classList.remove('active'));
            document.getElementById(respId).style.display='block';
            evt.currentTarget.classList.add('active');
        }}
    </script>
</body>
</html>"""
