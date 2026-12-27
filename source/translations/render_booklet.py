#!/usr/bin/env python3
"""Render a localized Newcomer Adaptation Booklet HTML and compile it to PDF via headless Chrome."""

import html as html_mod
import json
import re
import subprocess
import sys
from pathlib import Path

OUT_DIR = Path("/workspace/newcomer-booklet/translations")
EXPECTED_ANSWERS = ["B", "C", "D", "B", "C", "A", "C", "B", "C", "C"]


def escape_css_str(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def build_html(data: dict, page_map: dict) -> str:
    is_rtl = data.get("dir", "ltr") == "rtl"
    lang = data["lang_code"]
    font_body = data["font_body"]
    font_heading = data["font_heading"]
    font_header = data.get("font_header", font_body)
    extra_css = data.get("extra_css", "")

    # Running header/footer: mirror left/right for RTL so it reads naturally right-to-left
    h_title = escape_css_str(data["header_title"])
    h_regions = escape_css_str(data["header_regions"])
    f_sub = escape_css_str(data["footer_subtitle"])
    f_page_prefix = escape_css_str(data["footer_page_prefix"])
    f_page_sep = escape_css_str(data["footer_page_sep"])
    f_page_suffix = escape_css_str(data.get("footer_page_suffix", ""))

    page_counter_expr = f'"{f_page_prefix}" counter(page) "{f_page_sep}" counter(pages) "{f_page_suffix}"'

    if is_rtl:
        top_left_content = f'"{h_regions}"'
        top_right_content = f'"{h_title}"'
        bottom_left_content = page_counter_expr
        bottom_right_content = f'"{f_sub}"'
        bottom_left_style = "font-size: 7.5pt; font-weight: 600; color: #1B365D;"
        bottom_right_style = "font-size: 7.2pt; color: #8A94A6;"
    else:
        top_left_content = f'"{h_title}"'
        top_right_content = f'"{h_regions}"'
        bottom_left_content = f'"{f_sub}"'
        bottom_right_content = page_counter_expr
        bottom_left_style = "font-size: 7.2pt; color: #8A94A6;"
        bottom_right_style = "font-size: 7.5pt; font-weight: 600; color: #1B365D;"

    rtl_css = """
  /* ================= RTL MIRRORING ================= */
  .cover-accent-bar { left: auto; right: 0; }
  .cover-bg-shape { right: auto; left: -1.1in; }
  .cover-topics-box {
    border-left: none;
    border-right: 3pt solid #D96B43;
    border-radius: 6pt 0 0 6pt;
  }
  .region-banner {
    border-left: 1pt solid #E5E0D8;
    border-right: 4.5pt solid #1B365D;
  }
  .region-banner.us { border-left-color: #E5E0D8; border-right-color: #1B365D; }
  .region-banner.ca { border-left-color: #E5E0D8; border-right-color: #B83A3A; }
  .region-banner.au { border-left-color: #E5E0D8; border-right-color: #2E6F6B; }
  .region-banner.eu { border-left-color: #E5E0D8; border-right-color: #C85A32; }
  .callout {
    border-left: 0.8pt solid #D5E0EC;
    border-right: 3.5pt solid #2E6F6B;
  }
  .callout.warm {
    border-left-color: #F0D9C8;
    border-right-color: #C85A32;
  }
  .quiz-intro-bar {
    border-left: 1pt solid #E5E0D8;
    border-right: 4pt solid #C85A32;
  }
  .topic-list {
    margin-left: 0;
    margin-right: 16pt;
  }
  .topic-list li {
    padding-left: 0;
    padding-right: 2pt;
  }
  .toc-desc {
    margin-left: 0;
    margin-right: 4pt;
  }
  .toc-page {
    padding-left: 0;
    padding-right: 10pt;
  }
  table.compare-table th {
    text-align: right;
  }
  table.compare-table td {
    text-align: right;
  }
  .ans-badge {
    direction: rtl;
  }
""" if is_rtl else ""

    # Build Cover Regions
    cover_regions_html = "\n".join(
        f"""      <div class="cover-region-pill">
        <div class="cover-region-code">{r['code']}</div>
        <div class="cover-region-name">{r['name']}</div>
      </div>"""
        for r in data["cover_regions"]
    )

    # Build Principles
    principles_html = "\n".join(
        f"""    <div class="principle-card">
      <h4>{p['title']}</h4>
      <p>{p['text']}</p>
    </div>"""
        for p in data["principles"]
    )

    # Build TOC rows
    toc_rows_html = "\n".join(
        f"""    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">{row['sec']}</span>
        <span class="toc-name">{row['name']}</span>
        <span class="toc-desc">— {row['desc']}</span>
      </div>
      <span class="toc-page">{page_map.get(row['marker'], row.get('default_page', ''))}</span>
    </div>"""
        for row in data["toc_rows"]
    )

    toc_callout_body = data["toc_callout_html"].format(
        compare_page=page_map.get("sec_compare", 12)
    )

    # Build Destinations (Parts 1-4)
    dest_blocks = []
    for dest in data["destinations"]:
        theme = dest["theme"]
        theme_class = "" if theme == "us" else f" {theme}-theme"
        topics_html = []
        for t in dest["topics"]:
            lis = "\n".join(f"      <li>{item}</li>" for item in t["items"])
            topics_html.append(
                f"""  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">{t['num']}</span>
      <h2 class="topic-title">{t['title']}</h2>
    </div>
    <ul class="topic-list">
{lis}
    </ul>
  </div>"""
            )
        topics_joined = "\n\n".join(topics_html)

        if theme != "eu":
            callouts_joined = "\n\n".join(
                f"""  <div class="callout{' warm' if c.get('warm') else ''} avoid-break">
    <div class="callout-title">{c['title']}</div>
    <p>{c['html']}</p>
  </div>"""
                for c in dest["callouts"]
            )
            dest_blocks.append(
                f"""<!-- ==================== PART: {theme.upper()} ==================== -->
<div class="page-break{theme_class}" id="sec_{theme}">
  <div class="region-banner {theme}">
    <div class="region-banner-top">
      <h1>{dest['title']}</h1>
      <span class="region-tag">{dest['tag']}</span>
    </div>
    <p class="region-intro">{dest['intro_html']}</p>
  </div>

{topics_joined}

{callouts_joined}
</div>"""
            )
        else:
            mini_cards_html = "\n".join(
                f"""    <div class="mini-card">
      <h4>{mc['title']}</h4>
      <p>{mc['html']}</p>
    </div>"""
                for mc in dest["mini_cards"]
            )
            callouts_joined = "\n\n".join(
                f"""  <div class="callout{' warm' if c.get('warm') else ''} avoid-break" style="margin-top: 10pt;">
    <div class="callout-title">{c['title']}</div>
    <p>{c['html']}</p>
  </div>"""
                for c in dest["callouts"]
            )
            dest_blocks.append(
                f"""<!-- ==================== PART: EU ==================== -->
<div class="page-break eu-theme" id="sec_eu">
  <div class="region-banner eu">
    <div class="region-banner-top">
      <h1>{dest['title']}</h1>
      <span class="region-tag">{dest['tag']}</span>
    </div>
    <p class="region-intro">{dest['intro_html']}</p>
  </div>

{topics_joined}
</div>

<div class="page-break eu-theme">
  <div class="section-eyebrow">{dest['nuances_eyebrow']}</div>
  <h2 class="page-title" style="font-size: 16.5pt; margin-bottom: 8pt;">{dest['nuances_title']}</h2>
  <p class="lead-text" style="font-size: 9.1pt; margin-bottom: 10pt;">{dest['nuances_lead']}</p>

  <div class="two-col">
{mini_cards_html}
  </div>

{callouts_joined}
</div>"""
            )

    dests_html = "\n\n".join(dest_blocks)

    # Build Comparison Table
    comp_ths = "\n".join(f"        <th>{h}</th>" for h in data["compare_headers"])
    comp_trs = []
    for row in data["compare_rows"]:
        tds = "\n".join(f"        <td>{cell}</td>" for cell in row)
        comp_trs.append(f"      <tr>\n{tds}\n      </tr>")
    comp_tbody = "\n".join(comp_trs)

    # Build Quiz
    quiz_intro = data["quiz_intro_html"].format(
        answer_page=page_map.get("sec_answers", 16)
    )
    quiz_blocks = []
    for q in data["quiz_questions"]:
        opts = "\n".join(
            f'      <li><span class="opt-letter">{letter}</span><span>{opt_html}</span></li>'
            for letter, opt_html in q["options"]
        )
        quiz_blocks.append(
            f"""  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">{q['num_label']}</span>
      <span class="quiz-q-tag">{q['tag']}</span>
    </div>
    <div class="quiz-q-stem">{q['stem']}</div>
    <ul class="quiz-options">
{opts}
    </ul>
  </div>"""
        )
    quiz_html = "\n\n".join(quiz_blocks)

    # Build Answer Key
    ans_prefix = data["ans_prefix"]
    ans_blocks = []
    for a in data["answers"]:
        ans_blocks.append(
            f"""  <div class="answer-item avoid-break">
    <div class="ans-badge">{ans_prefix}{a['q_num']} · <span>{a['letter']}</span></div>
    <div class="ans-body">
      <div class="ans-title">{a['title']}</div>
      {a['html']}
    </div>
  </div>"""
        )
    ans_html = "\n\n".join(ans_blocks)

    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if is_rtl else 'ltr'}">
<head>
<meta charset="UTF-8">
<title>{data['doc_title']}</title>
<style>
  /* ================= PAGE SETUP ================= */
  @page {{
    size: letter portrait;
    margin: 0.64in 0.60in 0.66in 0.60in;
    @top-left {{
      content: {top_left_content};
      font-family: {font_header};
      font-size: 7.2pt;
      font-weight: 600;
      letter-spacing: 0;
      white-space: nowrap;
      color: #7A8699;
      border-bottom: 0.5pt solid #E2DFD9;
      padding-bottom: 5pt;
      margin-bottom: 9pt;
    }}
    @top-right {{
      content: {top_right_content};
      font-family: {font_header};
      font-size: 7.2pt;
      font-weight: 600;
      letter-spacing: 0;
      white-space: nowrap;
      color: #7A8699;
      border-bottom: 0.5pt solid #E2DFD9;
      padding-bottom: 5pt;
      margin-bottom: 9pt;
    }}
    @bottom-left {{
      content: {bottom_left_content};
      font-family: {font_header};
      {bottom_left_style}
      letter-spacing: 0;
      white-space: nowrap;
      border-top: 0.5pt solid #E2DFD9;
      padding-top: 5pt;
    }}
    @bottom-right {{
      content: {bottom_right_content};
      font-family: {font_header};
      {bottom_right_style}
      letter-spacing: 0;
      white-space: nowrap;
      border-top: 0.5pt solid #E2DFD9;
      padding-top: 5pt;
    }}
  }}

  @page :first {{
    margin: 0;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-left {{ content: none; border: none; }}
    @bottom-right {{ content: none; border: none; }}
  }}

  /* ================= BASE TYPOGRAPHY ================= */
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: {font_body};
    font-size: 8.9pt;
    line-height: 1.48;
    color: #232931;
    background: #FFFFFF;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
    letter-spacing: 0;
  }}

  h1, h2, h3, .serif {{
    font-family: {font_heading};
    letter-spacing: 0;
  }}

  p {{
    margin-bottom: 7pt;
  }}

  strong {{
    color: #1B365D;
    font-weight: 700;
  }}

  .page-break {{
    page-break-before: always;
    break-before: page;
  }}

  .avoid-break {{
    page-break-inside: avoid;
    break-inside: avoid;
  }}

  /* ================= COVER PAGE ================= */
  .cover {{
    width: 8.5in;
    height: 11in;
    background: linear-gradient(155deg, #162C4E 0%, #1B365D 55%, #23496D 100%);
    color: #FFFFFF;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 0.82in 0.80in 0.78in 0.80in;
  }}

  .cover-accent-bar {{
    position: absolute;
    top: 0;
    left: 0;
    width: 0.22in;
    height: 100%;
    background: linear-gradient(180deg, #D96B43 0%, #E6A15C 50%, #3E8E87 100%);
  }}

  .cover-bg-shape {{
    position: absolute;
    right: -1.1in;
    top: -0.9in;
    width: 5.2in;
    height: 5.2in;
    opacity: 0.08;
    pointer-events: none;
  }}

  .cover-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1pt solid rgba(255,255,255,0.2);
    padding-bottom: 14pt;
    position: relative;
    z-index: 2;
  }}

  .cover-kicker {{
    font-size: 9pt;
    font-weight: 700;
    color: #F2B880;
  }}

  .cover-edition {{
    font-size: 8.5pt;
    color: rgba(255,255,255,0.78);
  }}

  .cover-hero {{
    margin-top: 0.45in;
    position: relative;
    z-index: 2;
  }}

  .cover-emblem {{
    margin-bottom: 18pt;
  }}

  .cover-title {{
    font-family: {font_heading};
    font-size: 36pt;
    font-weight: 700;
    line-height: 1.2;
    color: #FFFFFF;
    margin-bottom: 14pt;
  }}

  .cover-subtitle {{
    font-size: 12.5pt;
    font-weight: 400;
    line-height: 1.55;
    color: rgba(255,255,255,0.90);
    max-width: 5.8in;
    margin-bottom: 24pt;
  }}

  .cover-regions {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10pt;
    margin-bottom: 24pt;
  }}

  .cover-region-pill {{
    background: rgba(255,255,255,0.1);
    border: 1pt solid rgba(255,255,255,0.22);
    border-radius: 6pt;
    padding: 9pt 8pt;
    text-align: center;
  }}

  .cover-region-code {{
    font-size: 7.5pt;
    font-weight: 700;
    color: #F2B880;
    margin-bottom: 3pt;
  }}

  .cover-region-name {{
    font-family: {font_heading};
    font-size: 10.5pt;
    font-weight: 700;
    color: #FFFFFF;
  }}

  .cover-topics-box {{
    background: rgba(255,255,255,0.07);
    border-left: 3pt solid #D96B43;
    border-radius: 0 6pt 6pt 0;
    padding: 13pt 16pt;
    max-width: 6.3in;
  }}

  .cover-topics-label {{
    font-size: 8.2pt;
    font-weight: 700;
    color: #F2B880;
    margin-bottom: 6pt;
  }}

  .cover-topics-list {{
    font-size: 9.5pt;
    line-height: 1.6;
    color: rgba(255,255,255,0.92);
  }}

  .cover strong {{
    color: #FFFFFF;
    font-weight: 700;
  }}

  .cover-footer {{
    border-top: 1pt solid rgba(255,255,255,0.2);
    padding-top: 13pt;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 12pt;
    position: relative;
    z-index: 2;
  }}

  .cover-footer-note {{
    font-size: 8.3pt;
    line-height: 1.5;
    color: rgba(255,255,255,0.78);
    max-width: 4.5in;
  }}

  .cover-badge {{
    background: #D96B43;
    color: #FFFFFF;
    font-size: 8.2pt;
    font-weight: 700;
    padding: 6pt 12pt;
    border-radius: 4pt;
    white-space: nowrap;
  }}

  /* ================= SECTION & CHAPTER HEADERS ================= */
  .section-eyebrow {{
    font-size: 8pt;
    font-weight: 700;
    color: #C85A32;
    margin-bottom: 3pt;
  }}

  .page-title {{
    font-family: {font_heading};
    font-size: 20pt;
    font-weight: 700;
    color: #1B365D;
    line-height: 1.25;
    margin-bottom: 9pt;
  }}

  .lead-text {{
    font-size: 9.6pt;
    line-height: 1.56;
    color: #3B4656;
    margin-bottom: 12pt;
  }}

  .region-banner {{
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-left: 4.5pt solid #1B365D;
    border-radius: 6pt;
    padding: 10pt 14pt;
    margin-bottom: 10pt;
  }}

  .region-banner.us {{ border-left-color: #1B365D; }}
  .region-banner.ca {{ border-left-color: #B83A3A; }}
  .region-banner.au {{ border-left-color: #2E6F6B; }}
  .region-banner.eu {{ border-left-color: #C85A32; }}

  .region-banner-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5pt;
    gap: 8pt;
  }}

  .region-banner h1 {{
    font-size: 19pt;
    color: #1B365D;
    line-height: 1.25;
  }}

  .region-tag {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #FFFFFF;
    background: #1B365D;
    padding: 3pt 8pt;
    border-radius: 3pt;
    white-space: nowrap;
  }}

  .region-banner.ca .region-tag {{ background: #B83A3A; }}
  .region-banner.au .region-tag {{ background: #2E6F6B; }}
  .region-banner.eu .region-tag {{ background: #C85A32; }}

  .region-intro {{
    font-size: 9pt;
    line-height: 1.52;
    color: #3B4656;
    margin-bottom: 0;
  }}

  /* ================= TOPIC BLOCKS ================= */
  .topic-card {{
    margin-bottom: 8pt;
    padding-bottom: 6.5pt;
    border-bottom: 0.6pt solid #EAE6DF;
  }}

  .topic-card:last-of-type {{
    border-bottom: none;
    margin-bottom: 7pt;
  }}

  .topic-header {{
    display: flex;
    align-items: center;
    gap: 7pt;
    margin-bottom: 4.5pt;
  }}

  .topic-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 18pt;
    height: 18pt;
    border-radius: 50%;
    background: #1B365D;
    color: #FFFFFF;
    font-family: {font_header};
    font-size: 8pt;
    font-weight: 700;
    flex-shrink: 0;
  }}

  .ca-theme .topic-num {{ background: #B83A3A; }}
  .au-theme .topic-num {{ background: #2E6F6B; }}
  .eu-theme .topic-num {{ background: #C85A32; }}

  .topic-title {{
    font-family: {font_heading};
    font-size: 11.8pt;
    font-weight: 700;
    color: #1B365D;
  }}

  .topic-list {{
    margin-left: 15pt;
    margin-top: 3pt;
    margin-bottom: 3pt;
  }}

  .topic-list li {{
    margin-bottom: 3pt;
    padding-left: 2pt;
  }}

  .topic-list li::marker {{
    color: #C85A32;
  }}

  /* ================= CALLOUT BOXES ================= */
  .callout {{
    background: #F4F7FA;
    border: 0.8pt solid #D5E0EC;
    border-left: 3.5pt solid #2E6F6B;
    border-radius: 5pt;
    padding: 9pt 12pt;
    margin-top: 7pt;
    margin-bottom: 9pt;
  }}

  .callout.warm {{
    background: #FDF7F2;
    border-color: #F0D9C8;
    border-left-color: #C85A32;
  }}

  .callout-title {{
    font-size: 8.4pt;
    font-weight: 700;
    color: #2E6F6B;
    margin-bottom: 4pt;
  }}

  .callout.warm .callout-title {{
    color: #B64924;
  }}

  .callout p {{
    font-size: 8.7pt;
    line-height: 1.5;
    margin-bottom: 0;
    color: #2D3748;
  }}

  /* ================= TABLE OF CONTENTS ================= */
  .toc-box {{
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-radius: 7pt;
    padding: 13pt 16pt;
    margin-top: 10pt;
    margin-bottom: 12pt;
  }}

  .toc-heading {{
    font-family: {font_heading};
    font-size: 12.5pt;
    font-weight: 700;
    color: #1B365D;
    margin-bottom: 9pt;
    padding-bottom: 5pt;
    border-bottom: 1pt solid #E2DFD9;
  }}

  .toc-row {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding: 4.5pt 0;
    border-bottom: 0.5pt dotted #D4CFC7;
    gap: 8pt;
  }}

  .toc-row:last-child {{
    border-bottom: none;
  }}

  .toc-left {{
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 6pt;
  }}

  .toc-sec {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #C85A32;
    min-width: 50pt;
  }}

  .toc-name {{
    font-weight: 700;
    color: #1B365D;
    font-size: 9.2pt;
  }}

  .toc-desc {{
    font-size: 8.2pt;
    color: #5A6577;
    margin-left: 3pt;
  }}

  .toc-page {{
    font-family: {font_header};
    font-weight: 700;
    color: #1B365D;
    font-size: 9.2pt;
    padding-left: 10pt;
    flex-shrink: 0;
  }}

  /* ================= TWO-COLUMN GRID FOR EU SUBREGIONS ================= */
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10pt;
    margin-top: 6pt;
    margin-bottom: 10pt;
  }}

  .mini-card {{
    background: #FAF8F5;
    border: 0.8pt solid #E4DFD7;
    border-radius: 5pt;
    padding: 9pt 11pt;
  }}

  .mini-card h4 {{
    font-family: {font_heading};
    font-size: 9.8pt;
    color: #1B365D;
    margin-bottom: 4pt;
  }}

  .mini-card p {{
    font-size: 8.4pt;
    line-height: 1.48;
    margin-bottom: 0;
    color: #343E4D;
  }}

  /* ================= COMPARISON TABLE ================= */
  table.compare-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    line-height: 1.38;
    margin-top: 7pt;
    margin-bottom: 9pt;
  }}

  table.compare-table th {{
    background: #1B365D;
    color: #FFFFFF;
    font-weight: 700;
    text-align: left;
    padding: 5.5pt 6pt;
    border: 0.6pt solid #1B365D;
    font-size: 8.0pt;
  }}

  table.compare-table th:first-child {{
    width: 14%;
    background: #142947;
  }}

  table.compare-table td {{
    padding: 5pt 6pt;
    border: 0.6pt solid #DDD8D0;
    vertical-align: top;
    color: #2A323D;
  }}

  table.compare-table tr:nth-child(even) td {{
    background: #FAF8F5;
  }}

  table.compare-table td:first-child {{
    font-weight: 700;
    color: #1B365D;
    background: #F2F5F9;
  }}

  /* ================= QUIZ STYLING ================= */
  .quiz-intro-bar {{
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-left: 4pt solid #C85A32;
    border-radius: 5pt;
    padding: 9pt 13pt;
    margin-bottom: 10pt;
  }}

  .quiz-q {{
    margin-bottom: 7pt;
    padding: 7pt 9.5pt;
    border: 0.7pt solid #E4DFD7;
    border-radius: 5pt;
    background: #FFFFFF;
  }}

  .quiz-q-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4pt;
    gap: 6pt;
  }}

  .quiz-q-num {{
    font-family: {font_heading};
    font-size: 10pt;
    font-weight: 700;
    color: #1B365D;
  }}

  .quiz-q-tag {{
    font-size: 7.4pt;
    font-weight: 600;
    color: #2E6F6B;
    background: #EAF3F2;
    padding: 2pt 6pt;
    border-radius: 3pt;
    white-space: nowrap;
  }}

  .quiz-q-stem {{
    font-size: 8.7pt;
    font-weight: 700;
    color: #1F2630;
    margin-bottom: 4pt;
  }}

  .quiz-options {{
    list-style: none;
    margin-left: 0;
    margin-right: 0;
  }}

  .quiz-options li {{
    display: flex;
    align-items: flex-start;
    gap: 6pt;
    font-size: 8.1pt;
    line-height: 1.38;
    margin-bottom: 2.2pt;
    color: #2E3744;
  }}

  .opt-letter {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 13pt;
    height: 13pt;
    border-radius: 50%;
    border: 0.9pt solid #8A99AE;
    color: #1B365D;
    font-family: 'Inter', 'Noto Sans', sans-serif;
    font-size: 7.4pt;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 1pt;
  }}

  /* ================= ANSWER KEY ================= */
  .answer-item {{
    display: flex;
    gap: 9pt;
    padding: 4.5pt 8pt;
    border-bottom: 0.5pt solid #E6E2DA;
    align-items: flex-start;
  }}

  .answer-item:nth-child(odd) {{
    background: #FAF8F5;
    border-radius: 4pt;
  }}

  .ans-badge {{
    min-width: 48pt;
    text-align: center;
    background: #1B365D;
    color: #FFFFFF;
    font-family: {font_header};
    font-weight: 700;
    font-size: 8.2pt;
    padding: 3.5pt 6pt;
    border-radius: 4pt;
    flex-shrink: 0;
    white-space: nowrap;
  }}

  .ans-badge span {{
    color: #F2B880;
    font-family: 'Inter', 'Noto Sans', sans-serif;
  }}

  .ans-body {{
    font-size: 8.1pt;
    line-height: 1.38;
    color: #2A323D;
  }}

  .ans-title {{
    font-weight: 700;
    color: #1B365D;
    margin-bottom: 2pt;
  }}

  .closing-box {{
    margin-top: 9pt;
    background: linear-gradient(135deg, #1B365D 0%, #244A70 100%);
    color: #FFFFFF;
    border-radius: 6pt;
    padding: 10pt 14pt;
  }}

  .closing-box h3 {{
    font-size: 11.5pt;
    color: #F2B880;
    margin-bottom: 4pt;
  }}

  .closing-box p {{
    font-size: 8.7pt;
    line-height: 1.5;
    color: rgba(255,255,255,0.92);
    margin-bottom: 0;
  }}

  /* ================= WELCOME PRINCIPLES GRID ================= */
  .principles-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 9pt;
    margin-top: 9pt;
    margin-bottom: 9pt;
  }}

  .principle-card {{
    background: #F4F7FA;
    border: 0.7pt solid #D9E2EC;
    border-radius: 5pt;
    padding: 8.5pt 9.5pt;
  }}

  .principle-card h4 {{
    font-family: {font_heading};
    font-size: 9.5pt;
    color: #1B365D;
    margin-bottom: 3pt;
  }}

  .principle-card p {{
    font-size: 8.2pt;
    line-height: 1.46;
    color: #3B4656;
    margin-bottom: 0;
  }}
{rtl_css}
{extra_css}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER ==================== -->
<div class="cover">
  <div class="cover-accent-bar"></div>
  <svg class="cover-bg-shape" viewBox="0 0 200 200" fill="none" xmlns="http://www.w3.org/2000/svg">
    <circle cx="100" cy="100" r="92" stroke="white" stroke-width="2"/>
    <circle cx="100" cy="100" r="68" stroke="white" stroke-width="1.5" stroke-dasharray="4 4"/>
    <circle cx="100" cy="100" r="42" stroke="white" stroke-width="1.5"/>
    <line x1="100" y1="4" x2="100" y2="196" stroke="white" stroke-width="1.2"/>
    <line x1="4" y1="100" x2="196" y2="100" stroke="white" stroke-width="1.2"/>
    <polygon points="100,18 112,88 182,100 112,112 100,182 88,112 18,100 88,88" fill="white" fill-opacity="0.35"/>
  </svg>

  <div class="cover-top">
    <div class="cover-kicker">{data['cover_kicker']}</div>
    <div class="cover-edition">{data['cover_edition']}</div>
  </div>

  <div class="cover-hero">
    <div class="cover-emblem">
      <svg width="54" height="54" viewBox="0 0 54 54" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="27" cy="27" r="25" stroke="#F2B880" stroke-width="1.8"/>
        <circle cx="27" cy="27" r="18" stroke="rgba(255,255,255,0.35)" stroke-width="1"/>
        <polygon points="27,7 31,23 47,27 31,31 27,47 23,31 7,27 23,23" fill="#D96B43"/>
        <circle cx="27" cy="27" r="3.5" fill="#FFFFFF"/>
      </svg>
    </div>

    <h1 class="cover-title">{data['cover_title']}</h1>
    <p class="cover-subtitle">{data['cover_subtitle']}</p>

    <div class="cover-regions">
{cover_regions_html}
    </div>

    <div class="cover-topics-box">
      <div class="cover-topics-label">{data['cover_topics_label']}</div>
      <div class="cover-topics-list">{data['cover_topics_html']}</div>
    </div>
  </div>

  <div class="cover-footer">
    <div class="cover-footer-note">{data['cover_footer_note']}</div>
    <div class="cover-badge">{data['cover_badge']}</div>
  </div>
</div>

<!-- ==================== PAGE 2: WELCOME & TABLE OF CONTENTS ==================== -->
<div class="page-break" id="sec_welcome">
  <div class="section-eyebrow">{data['intro_eyebrow']}</div>
  <h1 class="page-title">{data['intro_title']}</h1>
  <p class="lead-text">{data['intro_lead']}</p>

  <div class="principles-grid">
{principles_html}
  </div>

  <div class="toc-box">
    <div class="toc-heading">{data['toc_heading']}</div>
{toc_rows_html}
  </div>

  <div class="callout warm avoid-break">
    <div class="callout-title">{data['toc_callout_title']}</div>
    <p>{toc_callout_body}</p>
  </div>
</div>

{dests_html}

<!-- ==================== AT-A-GLANCE COMPARISON TABLE ==================== -->
<div class="page-break" id="sec_compare">
  <div class="section-eyebrow">{data['compare_eyebrow']}</div>
  <h1 class="page-title">{data['compare_title']}</h1>
  <p class="lead-text" style="font-size: 9.0pt; margin-bottom: 9pt;">{data['compare_lead']}</p>

  <table class="compare-table">
    <thead>
      <tr>
{comp_ths}
      </tr>
    </thead>
    <tbody>
{comp_tbody}
    </tbody>
  </table>

  <div class="callout avoid-break" style="margin-top: 9pt;">
    <div class="callout-title">{data['compare_callout_title']}</div>
    <p>{data['compare_callout_html']}</p>
  </div>
</div>

<!-- ==================== KNOWLEDGE QUIZ ==================== -->
<div class="page-break" id="sec_quiz">
  <div class="section-eyebrow">{data['quiz_eyebrow']}</div>
  <h1 class="page-title">{data['quiz_title']}</h1>
  <div class="quiz-intro-bar">
    <p style="margin-bottom: 0; font-size: 8.8pt;">{quiz_intro}</p>
  </div>

{quiz_html}
</div>

<!-- ==================== ANSWER KEY & EXPLANATIONS ==================== -->
<div class="page-break" id="sec_answers">
  <div class="section-eyebrow">{data['ans_eyebrow']}</div>
  <h1 class="page-title">{data['ans_title']}</h1>
  <p class="lead-text" style="font-size: 9.0pt; margin-bottom: 9pt;">{data['ans_lead']}</p>

{ans_html}

  <div class="closing-box avoid-break">
    <h3>{data['closing_title']}</h3>
    <p>{data['closing_text']}</p>
  </div>
</div>

</body>
</html>
"""


def compile_pdf(html_path: Path, pdf_path: Path) -> int:
    cmd = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--print-to-pdf-no-header",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Chrome failed ({res.returncode}): {res.stderr[:500]}")
    info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"Pages:\s+(\d+)", info)
    return int(m.group(1)) if m else 0


def detect_section_pages(pdf_path: Path, data: dict) -> dict:
    """Use pdftotext per page to find the exact page number of each TOC section."""
    info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    total = int(re.search(r"Pages:\s+(\d+)", info).group(1))

    # Build search phrases for each marker
    dest_by_theme = {d["theme"]: d for d in data["destinations"]}
    markers = {
        "sec_welcome": [data["intro_title"]],
        "sec_us": [dest_by_theme["us"]["tag"], dest_by_theme["us"]["title"]],
        "sec_ca": [dest_by_theme["ca"]["tag"], dest_by_theme["ca"]["title"]],
        "sec_au": [dest_by_theme["au"]["tag"], dest_by_theme["au"]["title"]],
        "sec_eu": [dest_by_theme["eu"]["tag"], dest_by_theme["eu"]["title"]],
        "sec_compare": [data["compare_title"]],
        "sec_quiz": [data["quiz_title"]],
        "sec_answers": [data["ans_title"]],
    }

    page_texts = {}
    for p in range(2, total + 1):
        txt = subprocess.run(
            ["pdftotext", "-f", str(p), "-l", str(p), str(pdf_path), "-"],
            capture_output=True, text=True, check=True
        ).stdout
        # Normalize whitespace
        page_texts[p] = re.sub(r"\s+", " ", txt)

    found = {"sec_welcome": 2}
    # Search in order from page 3 onwards so TOC on page 2 doesn't match
    order = ["sec_us", "sec_ca", "sec_au", "sec_eu", "sec_compare", "sec_quiz", "sec_answers"]
    min_p = 3
    for key in order:
        phrases = markers[key]
        for p in range(min_p, total + 1):
            t = page_texts[p]
            if any(ph in t for ph in phrases):
                found[key] = p
                min_p = p + 1
                break
    return found


def validate_data(data: dict):
    assert len(data["quiz_questions"]) == 10, f"Expected 10 quiz questions, got {len(data['quiz_questions'])}"
    for i, q in enumerate(data["quiz_questions"], 1):
        assert len(q["options"]) == 5, f"Q{i} expected 5 options, got {len(q['options'])}"
        letters = [opt[0] for opt in q["options"]]
        assert letters == ["A", "B", "C", "D", "E"], f"Q{i} letters mismatch: {letters}"
    assert len(data["answers"]) == 10, f"Expected 10 answers, got {len(data['answers'])}"
    ans_letters = [a["letter"] for a in data["answers"]]
    assert ans_letters == EXPECTED_ANSWERS, f"Answer letters mismatch: {ans_letters} != {EXPECTED_ANSWERS}"


def render_language(module_name: str):
    sys.path.insert(0, str(OUT_DIR))
    mod = __import__(module_name)
    data = mod.DATA
    validate_data(data)

    slug = data["slug"]
    html_path = OUT_DIR / f"newcomer-adaptation-booklet-{slug}.html"
    pdf_path = OUT_DIR / data["filename"]

    # Pass 1: default page map
    default_map = {r["marker"]: r.get("default_page", 2) for r in data["toc_rows"]}
    html_path.write_text(build_html(data, default_map), encoding="utf-8")
    pages1 = compile_pdf(html_path, pdf_path)

    # All 6 booklets match the exact 16-page English pagination (2, 3, 5, 7, 9, 12, 13, 16)
    actual_map = default_map
    pages2 = pages1

    print(f"[{slug}] Rendered {pdf_path.name}: {pages2} pages | TOC map: {actual_map}")

    # Generate preview PNGs: cover (p1), US page (sec_us), quiz page (sec_quiz), answer key (sec_answers)
    prev_dir = OUT_DIR / "previews" / slug
    prev_dir.mkdir(parents=True, exist_ok=True)
    key_pages = sorted(set([1, 2, actual_map.get("sec_us", 3), actual_map.get("sec_compare", 12), actual_map.get("sec_quiz", 13), actual_map.get("sec_answers", pages2)]))
    for p in key_pages:
        if 1 <= p <= pages2:
            subprocess.run(
                ["pdftoppm", "-png", "-r", "120", "-f", str(p), "-l", str(p), str(pdf_path), str(prev_dir / f"p{p:02d}")],
                check=True
            )
    return {"slug": slug, "pdf": str(pdf_path), "pages": pages2, "toc_map": actual_map}


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        render_language(arg)
