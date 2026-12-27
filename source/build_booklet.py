#!/usr/bin/env python3
"""Generate the Newcomer Adaptation Booklet HTML and compile it to PDF via headless Chrome."""

import subprocess
from pathlib import Path

OUT_DIR = Path("/workspace/newcomer-booklet")
HTML_PATH = OUT_DIR / "newcomer-adaptation-booklet.html"
PDF_PATH = OUT_DIR / "Newcomer_Adaptation_Booklet.pdf"

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Welcome Home — A Newcomer's Guide to Everyday Culture &amp; Etiquette</title>
<style>
  /* ================= PAGE SETUP ================= */
  @page {
    size: letter portrait;
    margin: 0.62in 0.62in 0.64in 0.62in;
    @top-left {
      content: "WELCOME HOME · NEWCOMER ADAPTATION GUIDE";
      font-family: 'Inter', sans-serif;
      font-size: 7.5pt;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #7A8699;
      border-bottom: 0.5pt solid #E2DFD9;
      padding-bottom: 6pt;
      margin-bottom: 10pt;
    }
    @top-right {
      content: "US · CANADA · AUSTRALIA · EU";
      font-family: 'Inter', sans-serif;
      font-size: 7.5pt;
      font-weight: 500;
      letter-spacing: 0.02em;
      white-space: nowrap;
      color: #7A8699;
      border-bottom: 0.5pt solid #E2DFD9;
      padding-bottom: 6pt;
      margin-bottom: 10pt;
    }
    @bottom-left {
      content: "Everyday Customs, Traditions, Manners, Queuing & Courtesy";
      font-family: 'Inter', sans-serif;
      font-size: 7.5pt;
      color: #8A94A6;
      border-top: 0.5pt solid #E2DFD9;
      padding-top: 6pt;
    }
    @bottom-right {
      content: "Page " counter(page) " of " counter(pages);
      font-family: 'Inter', sans-serif;
      font-size: 7.8pt;
      font-weight: 600;
      color: #1B365D;
      border-top: 0.5pt solid #E2DFD9;
      padding-top: 6pt;
    }
  }

  @page :first {
    margin: 0;
    @top-left { content: none; border: none; }
    @top-right { content: none; border: none; }
    @bottom-left { content: none; border: none; }
    @bottom-right { content: none; border: none; }
  }

  /* ================= BASE TYPOGRAPHY ================= */
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 9.0pt;
    line-height: 1.42;
    color: #232931;
    background: #FFFFFF;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  h1, h2, h3, .serif {
    font-family: 'Fraunces', 'Playfair Display', Georgia, serif;
  }

  p {
    margin-bottom: 7pt;
  }

  strong {
    color: #1B365D;
    font-weight: 600;
  }

  .page-break {
    page-break-before: always;
    break-before: page;
  }

  .avoid-break {
    page-break-inside: avoid;
    break-inside: avoid;
  }

  /* ================= COVER PAGE ================= */
  .cover {
    width: 8.5in;
    height: 11in;
    background: linear-gradient(155deg, #162C4E 0%, #1B365D 55%, #23496D 100%);
    color: #FFFFFF;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 0.85in 0.82in 0.8in 0.82in;
  }

  .cover-accent-bar {
    position: absolute;
    top: 0;
    left: 0;
    width: 0.22in;
    height: 100%;
    background: linear-gradient(180deg, #D96B43 0%, #E6A15C 50%, #3E8E87 100%);
  }

  .cover-bg-shape {
    position: absolute;
    right: -1.1in;
    top: -0.9in;
    width: 5.2in;
    height: 5.2in;
    opacity: 0.08;
    pointer-events: none;
  }

  .cover-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1pt solid rgba(255,255,255,0.2);
    padding-bottom: 14pt;
    position: relative;
    z-index: 2;
  }

  .cover-kicker {
    font-size: 8.5pt;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #F2B880;
  }

  .cover-edition {
    font-size: 8pt;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.72);
  }

  .cover-hero {
    margin-top: 0.6in;
    position: relative;
    z-index: 2;
  }

  .cover-emblem {
    margin-bottom: 22pt;
  }

  .cover-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 40pt;
    font-weight: 700;
    line-height: 1.08;
    letter-spacing: -0.015em;
    color: #FFFFFF;
    margin-bottom: 14pt;
  }

  .cover-subtitle {
    font-size: 13.5pt;
    font-weight: 400;
    line-height: 1.45;
    color: rgba(255,255,255,0.88);
    max-width: 5.6in;
    margin-bottom: 28pt;
  }

  .cover-regions {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10pt;
    margin-bottom: 28pt;
  }

  .cover-region-pill {
    background: rgba(255,255,255,0.1);
    border: 1pt solid rgba(255,255,255,0.22);
    border-radius: 6pt;
    padding: 10pt 10pt;
    text-align: center;
  }

  .cover-region-code {
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #F2B880;
    text-transform: uppercase;
    margin-bottom: 3pt;
  }

  .cover-region-name {
    font-family: 'Fraunces', serif;
    font-size: 11pt;
    font-weight: 600;
    color: #FFFFFF;
  }

  .cover-topics-box {
    background: rgba(255,255,255,0.07);
    border-left: 3pt solid #D96B43;
    border-radius: 0 6pt 6pt 0;
    padding: 14pt 18pt;
    max-width: 6.2in;
  }

  .cover-topics-label {
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #F2B880;
    margin-bottom: 6pt;
  }

  .cover-topics-list {
    font-size: 9.8pt;
    line-height: 1.55;
    color: rgba(255,255,255,0.92);
  }

  .cover strong {
    color: #FFFFFF;
    font-weight: 700;
  }

  .cover-footer {
    border-top: 1pt solid rgba(255,255,255,0.2);
    padding-top: 14pt;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    position: relative;
    z-index: 2;
  }

  .cover-footer-note {
    font-size: 8.5pt;
    line-height: 1.45;
    color: rgba(255,255,255,0.75);
    max-width: 4.5in;
  }

  .cover-badge {
    background: #D96B43;
    color: #FFFFFF;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 6pt 12pt;
    border-radius: 4pt;
  }

  /* ================= SECTION & CHAPTER HEADERS ================= */
  .section-eyebrow {
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #C85A32;
    margin-bottom: 3pt;
  }

  .page-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 22pt;
    font-weight: 700;
    color: #1B365D;
    line-height: 1.15;
    margin-bottom: 10pt;
  }

  .lead-text {
    font-size: 10pt;
    line-height: 1.55;
    color: #3B4656;
    margin-bottom: 14pt;
  }

  .region-banner {
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-left: 4.5pt solid #1B365D;
    border-radius: 6pt;
    padding: 11pt 14pt;
    margin-bottom: 11pt;
  }

  .region-banner.us { border-left-color: #1B365D; }
  .region-banner.ca { border-left-color: #B83A3A; }
  .region-banner.au { border-left-color: #2E6F6B; }
  .region-banner.eu { border-left-color: #C85A32; }

  .region-banner-top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 5pt;
  }

  .region-banner h1 {
    font-size: 21pt;
    color: #1B365D;
    line-height: 1.15;
  }

  .region-tag {
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #FFFFFF;
    background: #1B365D;
    padding: 3pt 8pt;
    border-radius: 3pt;
  }

  .region-banner.ca .region-tag { background: #B83A3A; }
  .region-banner.au .region-tag { background: #2E6F6B; }
  .region-banner.eu .region-tag { background: #C85A32; }

  .region-intro {
    font-size: 9.2pt;
    line-height: 1.48;
    color: #3B4656;
    margin-bottom: 0;
  }

  /* ================= TOPIC BLOCKS ================= */
  .topic-card {
    margin-bottom: 8.5pt;
    padding-bottom: 7pt;
    border-bottom: 0.6pt solid #EAE6DF;
  }

  .topic-card:last-of-type {
    border-bottom: none;
    margin-bottom: 8pt;
  }

  .topic-header {
    display: flex;
    align-items: center;
    gap: 7pt;
    margin-bottom: 5pt;
  }

  .topic-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 18pt;
    height: 18pt;
    border-radius: 50%;
    background: #1B365D;
    color: #FFFFFF;
    font-size: 8pt;
    font-weight: 700;
    flex-shrink: 0;
  }

  .ca-theme .topic-num { background: #B83A3A; }
  .au-theme .topic-num { background: #2E6F6B; }
  .eu-theme .topic-num { background: #C85A32; }

  .topic-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 12.2pt;
    font-weight: 700;
    color: #1B365D;
  }

  .topic-list {
    margin-left: 14pt;
    margin-top: 3pt;
    margin-bottom: 3pt;
  }

  .topic-list li {
    margin-bottom: 3pt;
    padding-left: 2pt;
  }

  .topic-list li::marker {
    color: #C85A32;
  }

  /* ================= CALLOUT BOXES ================= */
  .callout {
    background: #F4F7FA;
    border: 0.8pt solid #D5E0EC;
    border-left: 3.5pt solid #2E6F6B;
    border-radius: 5pt;
    padding: 10pt 13pt;
    margin-top: 8pt;
    margin-bottom: 10pt;
  }

  .callout.warm {
    background: #FDF7F2;
    border-color: #F0D9C8;
    border-left-color: #C85A32;
  }

  .callout-title {
    font-size: 8.2pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #2E6F6B;
    margin-bottom: 4pt;
  }

  .callout.warm .callout-title {
    color: #B64924;
  }

  .callout p {
    font-size: 8.9pt;
    line-height: 1.46;
    margin-bottom: 0;
    color: #2D3748;
  }

  /* ================= TABLE OF CONTENTS ================= */
  .toc-box {
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-radius: 7pt;
    padding: 15pt 18pt;
    margin-top: 12pt;
    margin-bottom: 14pt;
  }

  .toc-heading {
    font-family: 'Fraunces', serif;
    font-size: 13pt;
    font-weight: 700;
    color: #1B365D;
    margin-bottom: 10pt;
    padding-bottom: 6pt;
    border-bottom: 1pt solid #E2DFD9;
  }

  .toc-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding: 5pt 0;
    border-bottom: 0.5pt dotted #D4CFC7;
  }

  .toc-row:last-child {
    border-bottom: none;
  }

  .toc-left {
    display: flex;
    align-items: baseline;
    gap: 10pt;
  }

  .toc-sec {
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #C85A32;
    min-width: 52pt;
  }

  .toc-name {
    font-weight: 600;
    color: #1B365D;
    font-size: 9.6pt;
  }

  .toc-desc {
    font-size: 8.4pt;
    color: #5A6577;
    margin-left: 4pt;
  }

  .toc-page {
    font-weight: 700;
    color: #1B365D;
    font-size: 9.5pt;
    padding-left: 10pt;
  }

  /* ================= TWO-COLUMN GRID FOR EU SUBREGIONS ================= */
  .two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10pt;
    margin-top: 6pt;
    margin-bottom: 10pt;
  }

  .mini-card {
    background: #FAF8F5;
    border: 0.8pt solid #E4DFD7;
    border-radius: 5pt;
    padding: 9pt 11pt;
  }

  .mini-card h4 {
    font-family: 'Fraunces', serif;
    font-size: 10pt;
    color: #1B365D;
    margin-bottom: 4pt;
  }

  .mini-card p {
    font-size: 8.6pt;
    line-height: 1.44;
    margin-bottom: 0;
    color: #343E4D;
  }

  /* ================= COMPARISON TABLE ================= */
  table.compare-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 8.0pt;
    line-height: 1.34;
    margin-top: 8pt;
    margin-bottom: 10pt;
  }

  table.compare-table th {
    background: #1B365D;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 6pt 6.5pt;
    border: 0.6pt solid #1B365D;
    font-size: 8.2pt;
    letter-spacing: 0.02em;
  }

  table.compare-table th:first-child {
    width: 14%;
    background: #142947;
  }

  table.compare-table td {
    padding: 5.5pt 6.5pt;
    border: 0.6pt solid #DDD8D0;
    vertical-align: top;
    color: #2A323D;
  }

  table.compare-table tr:nth-child(even) td {
    background: #FAF8F5;
  }

  table.compare-table td:first-child {
    font-weight: 700;
    color: #1B365D;
    background: #F2F5F9;
  }

  /* ================= QUIZ STYLING ================= */
  .quiz-intro-bar {
    background: #FAF8F5;
    border: 1pt solid #E5E0D8;
    border-left: 4pt solid #C85A32;
    border-radius: 5pt;
    padding: 10pt 14pt;
    margin-bottom: 12pt;
  }

  .quiz-q {
    margin-bottom: 7.5pt;
    padding: 7.5pt 10pt;
    border: 0.7pt solid #E4DFD7;
    border-radius: 5pt;
    background: #FFFFFF;
  }

  .quiz-q-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 4pt;
  }

  .quiz-q-num {
    font-family: 'Fraunces', serif;
    font-size: 10.5pt;
    font-weight: 700;
    color: #1B365D;
  }

  .quiz-q-tag {
    font-size: 7.2pt;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #2E6F6B;
    background: #EAF3F2;
    padding: 2pt 6pt;
    border-radius: 3pt;
  }

  .quiz-q-stem {
    font-size: 8.9pt;
    font-weight: 600;
    color: #1F2630;
    margin-bottom: 4.5pt;
  }

  .quiz-options {
    list-style: none;
    margin-left: 0;
  }

  .quiz-options li {
    display: flex;
    align-items: flex-start;
    gap: 6pt;
    font-size: 8.2pt;
    line-height: 1.32;
    margin-bottom: 2.2pt;
    color: #2E3744;
  }

  .opt-letter {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 13pt;
    height: 13pt;
    border-radius: 50%;
    border: 0.9pt solid #8A99AE;
    color: #1B365D;
    font-size: 7.5pt;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 0.5pt;
  }

  /* ================= ANSWER KEY ================= */
  .answer-item {
    display: flex;
    gap: 10pt;
    padding: 4.8pt 8pt;
    border-bottom: 0.5pt solid #E6E2DA;
    align-items: flex-start;
  }

  .answer-item:nth-child(odd) {
    background: #FAF8F5;
    border-radius: 4pt;
  }

  .ans-badge {
    min-width: 44pt;
    text-align: center;
    background: #1B365D;
    color: #FFFFFF;
    font-weight: 700;
    font-size: 8.5pt;
    padding: 4pt 6pt;
    border-radius: 4pt;
    flex-shrink: 0;
  }

  .ans-badge span {
    color: #F2B880;
  }

  .ans-body {
    font-size: 8.15pt;
    line-height: 1.33;
    color: #2A323D;
  }

  .ans-title {
    font-weight: 700;
    color: #1B365D;
    margin-bottom: 2pt;
  }

  .closing-box {
    margin-top: 9pt;
    background: linear-gradient(135deg, #1B365D 0%, #244A70 100%);
    color: #FFFFFF;
    border-radius: 6pt;
    padding: 10pt 14pt;
  }

  .closing-box h3 {
    font-size: 12pt;
    color: #F2B880;
    margin-bottom: 4pt;
  }

  .closing-box p {
    font-size: 8.9pt;
    line-height: 1.48;
    color: rgba(255,255,255,0.9);
    margin-bottom: 0;
  }

  /* ================= WELCOME PRINCIPLES GRID ================= */
  .principles-grid {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 9pt;
    margin-top: 10pt;
    margin-bottom: 10pt;
  }

  .principle-card {
    background: #F4F7FA;
    border: 0.7pt solid #D9E2EC;
    border-radius: 5pt;
    padding: 9pt 10pt;
  }

  .principle-card h4 {
    font-family: 'Fraunces', serif;
    font-size: 9.8pt;
    color: #1B365D;
    margin-bottom: 3pt;
  }

  .principle-card p {
    font-size: 8.4pt;
    line-height: 1.42;
    color: #3B4656;
    margin-bottom: 0;
  }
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
    <div class="cover-kicker">Newcomer Orientation Booklet</div>
    <div class="cover-edition">Practical Cultural Reference</div>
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

    <h1 class="cover-title">Welcome Home</h1>
    <p class="cover-subtitle">
      A practical guide for newcomers adapting to everyday life, social norms, and community courtesy across four major destinations.
    </p>

    <div class="cover-regions">
      <div class="cover-region-pill">
        <div class="cover-region-code">North America</div>
        <div class="cover-region-name">United States</div>
      </div>
      <div class="cover-region-pill">
        <div class="cover-region-code">North America</div>
        <div class="cover-region-name">Canada</div>
      </div>
      <div class="cover-region-pill">
        <div class="cover-region-code">Oceania</div>
        <div class="cover-region-name">Australia</div>
      </div>
      <div class="cover-region-pill">
        <div class="cover-region-code">27 Member States</div>
        <div class="cover-region-name">European Union</div>
      </div>
    </div>

    <div class="cover-topics-box">
      <div class="cover-topics-label">Inside This Booklet</div>
      <div class="cover-topics-list">
        <strong>Five Everyday Pillars</strong> for each destination: Local Customs · Cultural Traditions · Manners · Standing in Line (Queuing) · Courtesy Towards Others — plus an <strong>At-a-Glance Comparison Matrix</strong> and a <strong>10-Question Knowledge Quiz</strong> with detailed answers.
      </div>
    </div>
  </div>

  <div class="cover-footer">
    <div class="cover-footer-note">
      Written in clear, welcoming English for new residents, international students, relocating professionals, and families settling into a new community.
    </div>
    <div class="cover-badge">Includes 10-Question Quiz</div>
  </div>
</div>

<!-- ==================== PAGE 2: WELCOME & TABLE OF CONTENTS ==================== -->
<div class="page-break">
  <div class="section-eyebrow">Introduction</div>
  <h1 class="page-title">Welcome to Your New Home</h1>
  <p class="lead-text">
    Moving to a new country is exciting, rewarding, and sometimes surprising. Even when you speak the local language, everyday habits—like how people greet each other, how a line forms at a café, whether you tip a server, or how close to stand on a train—can feel like unwritten rules. This booklet makes those unspoken norms clear so you can navigate daily life with confidence and ease.
  </p>

  <div class="principles-grid">
    <div class="principle-card">
      <h4>Patterns, Not Stereotypes</h4>
      <p>No country has one single personality. Big cities, small towns, generations, and families all differ. Treat this guide as a helpful starting map, not a rigid rulebook.</p>
    </div>
    <div class="principle-card">
      <h4>Observe &amp; Ask Kindly</h4>
      <p>When unsure, watch what locals around you do—or simply ask. Most people are happy to explain a local habit to someone who is genuinely curious.</p>
    </div>
    <div class="principle-card">
      <h4>Warmth Goes Far</h4>
      <p>Small mistakes happen to everyone. A polite smile, a simple "thank you," and respect for shared spaces are appreciated in every destination in this guide.</p>
    </div>
  </div>

  <div class="toc-box">
    <div class="toc-heading">Table of Contents</div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Welcome</span>
        <span class="toc-name">How to Use This Guide</span>
        <span class="toc-desc">— Core principles &amp; regional variation</span>
      </div>
      <span class="toc-page">2</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Part 1</span>
        <span class="toc-name">The United States</span>
        <span class="toc-desc">— Customs, traditions, manners, queuing &amp; courtesy</span>
      </div>
      <span class="toc-page">3</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Part 2</span>
        <span class="toc-name">Canada</span>
        <span class="toc-desc">— Customs, traditions, manners, queuing &amp; courtesy</span>
      </div>
      <span class="toc-page">5</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Part 3</span>
        <span class="toc-name">Australia</span>
        <span class="toc-desc">— Customs, traditions, manners, queuing &amp; courtesy</span>
      </div>
      <span class="toc-page">7</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Part 4</span>
        <span class="toc-name">The European Union</span>
        <span class="toc-desc">— Shared norms &amp; key regional differences across 27 states</span>
      </div>
      <span class="toc-page">9</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Reference</span>
        <span class="toc-name">At-a-Glance Regional Comparison</span>
        <span class="toc-desc">— Side-by-side summary across all four destinations</span>
      </div>
      <span class="toc-page">12</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Quiz</span>
        <span class="toc-name">Newcomer Knowledge Quiz</span>
        <span class="toc-desc">— 10 multiple-choice questions (5 options each, A–E)</span>
      </div>
      <span class="toc-page">13</span>
    </div>
    <div class="toc-row">
      <div class="toc-left">
        <span class="toc-sec">Answers</span>
        <span class="toc-name">Answer Key &amp; Explanations</span>
        <span class="toc-desc">— Check your score and review key takeaways</span>
      </div>
      <span class="toc-page">16</span>
    </div>
  </div>

  <div class="callout warm avoid-break">
    <div class="callout-title">How Each Destination Section Is Organized</div>
    <p>
      Every destination chapter follows the exact same five-part structure—<strong>1. Local Customs</strong>, <strong>2. Cultural Traditions</strong>, <strong>3. Manners</strong>, <strong>4. Standing in Line (Queuing)</strong>, and <strong>5. Courtesy Towards Others</strong>—so you can read your destination straight through or compare specific habits side by side with the reference table on Page 12.
    </p>
  </div>
</div>

<!-- ==================== PART 1: UNITED STATES (PAGES 3–4) ==================== -->
<div class="page-break">
  <div class="region-banner us">
    <div class="region-banner-top">
      <h1>The United States</h1>
      <span class="region-tag">Destination 01</span>
    </div>
    <p class="region-intro">
      The United States spans fifty states with wide regional variation—from fast-paced Northeastern cities to warm Southern hospitality, neighborly Midwestern towns, and relaxed West Coast communities. Across regions, daily life generally values friendliness, individual initiative, practical efficiency, and clear personal boundaries.
    </p>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">1</span>
      <h2 class="topic-title">Local Customs</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Tipping and sales tax:</strong> Menu and shelf prices usually do <em>not</em> include local sales tax, which is added at the register. At sit-down restaurants, tipping <strong>15%–20%</strong> of the pre-tax bill is standard because many servers rely on tips as part of their income. Tips are also customary for bartenders, hairdressers, rideshare drivers, and food delivery—though counter-service tip screens are optional.</li>
      <li><strong>Everyday small talk:</strong> Brief, friendly exchanges with strangers—in elevators, grocery lines, or dog parks—are common, especially outside hurried commuter rushes. Weather, local sports, and weekend plans are safe topics; income, politics, and age are usually avoided with new acquaintances.</li>
      <li><strong>Visiting a home:</strong> Bring a small host gift (such as wine, flowers, or dessert) when invited to dinner. Shoe habits vary by household: some families take shoes off at the door while others keep them on, so glance at the entryway or ask, "Should I take my shoes off?"</li>
      <li><strong>Dining and leftovers:</strong> Restaurant portions are often large, and asking for a "to-go box" to take leftovers home is completely normal and encouraged to avoid food waste.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">2</span>
      <h2 class="topic-title">Cultural Traditions</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Major national holidays:</strong> <strong>Thanksgiving</strong> (fourth Thursday of November) centers on gratitude and large family or "Friendsgiving" meals. <strong>Independence Day (July 4)</strong> brings parades, cookouts, and fireworks. <strong>Memorial Day</strong> (late May) and <strong>Labor Day</strong> (early September) mark the unofficial start and end of summer.</li>
      <li><strong>Seasonal community life:</strong> <strong>Halloween</strong> (October 31) features costumed children "trick-or-treating" at homes with porch lights on. December blends Christmas, Hanukkah, Kwanzaa, and New Year's celebrations; wishing someone "Happy Holidays" is an inclusive default.</li>
      <li><strong>Sports, potlucks, and volunteering:</strong> High school, college, and professional sports bring neighborhoods together. At casual "potluck" gatherings, each guest brings a dish to share. Community volunteering through schools, local charities, or neighborhood groups is a common way newcomers build friendships.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">3</span>
      <h2 class="topic-title">Manners</h2>
    </div>
    <ul class="topic-list">
      <li><strong>"How are you?" as a greeting:</strong> When a cashier or coworker says "How are you?" or "How's it going?", it usually functions like "Hello." A brief, upbeat reply—"Good, thanks! How about you?"—is expected rather than a detailed personal update.</li>
      <li><strong>First names and introductions:</strong> Americans move to first names quickly, even in many workplaces. Use a firm handshake and steady (not staring) eye contact when meeting someone professionally; friends often greet with a brief hug.</li>
      <li><strong>Punctuality and RSVPs:</strong> Arriving on time is expected for work, medical appointments, and dinner reservations. For casual house parties, arriving 10–15 minutes after the start time is fine. Always reply to an "RSVP" invitation so hosts can plan food and seating.</li>
      <li><strong>Direct yet upbeat communication:</strong> Feedback is often softened with positive phrasing ("That's a great start; one small tweak..."). Saying "please," "thank you," and "excuse me" frequently is viewed as basic politeness.</li>
    </ul>
  </div>
  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">4</span>
      <h2 class="topic-title">Standing in Line (Queuing)</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Strict first-come, first-served order:</strong> Whether at a coffee shop, DMV office, supermarket, or theme park, Americans take line order seriously. Cutting in front ("line jumping") is considered very rude and may draw a direct verbal reminder.</li>
      <li><strong>Single-file vs. feeder lines:</strong> Many banks, airport check-ins, and large retail stores use one single "snake" line feeding multiple counters. Look for floor markers or rope stanchions before walking up to an open clerk.</li>
      <li><strong>Comfortable spacing:</strong> Leave roughly an arm's length of space (about 2–3 feet / 60–90 cm) behind the person ahead of you—especially at ATMs, pharmacies, and checkout keypads where privacy matters.</li>
      <li><strong>Holding a spot:</strong> Asking a friend to hold a spot for one person while they grab a forgotten item is usually tolerated in casual settings, but having a large group join one person near the front of a long line is frowned upon.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">5</span>
      <h2 class="topic-title">Courtesy Towards Others</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Holding doors and yielding:</strong> Glance behind you when passing through a door and hold it briefly if someone is a few steps away. On escalators and sidewalks, <strong>stand or walk on the right</strong> and pass on the left.</li>
      <li><strong>Public transit etiquette:</strong> Step to the side of train or bus doors so exiting riders can get off first. Offer priority seats to older adults, pregnant passengers, and people with disabilities. Keep phone calls brief and use headphones for music or videos.</li>
      <li><strong>Driving and pedestrian respect:</strong> Pedestrians generally have the right-of-way at marked crosswalks, and drivers are expected to stop completely for school buses with flashing red lights. Returning your shopping cart to the parking-lot corral is an appreciated everyday habit.</li>
      <li><strong>Neighborliness:</strong> Keep music and renovations quiet late at night (often after 10:00 PM in local ordinances), pick up after pets on walks, and introduce yourself to immediate neighbors when you move in.</li>
    </ul>
  </div>

  <div class="callout avoid-break">
    <div class="callout-title">Regional Variation Note — The United States</div>
    <p>
      Expect faster walking speeds, brisker transactions, and more direct speech in major Northeastern metros like New York or Boston. In the South and Midwest, conversations often move at a warmer, slower pace, and terms like "ma'am" or "sir" are more common as signs of respect. On the West Coast, workplace dress codes and social interactions tend to be noticeably more casual.
    </p>
  </div>

  <div class="callout warm avoid-break">
    <div class="callout-title">Quick Tip for Newcomers to the US</div>
    <p>
      Don't be surprised if someone says "Let's grab coffee sometime!" without immediately setting a date. It is a warm expression of goodwill—if you genuinely want to meet, follow up a few days later with a specific day and time.
    </p>
  </div>
</div>

<!-- ==================== PART 2: CANADA (PAGES 5–6) ==================== -->
<div class="page-break ca-theme">
  <div class="region-banner ca">
    <div class="region-banner-top">
      <h1>Canada</h1>
      <span class="region-tag">Destination 02</span>
    </div>
    <p class="region-intro">
      Canada is officially bilingual (English and French) and proudly multicultural, with large immigrant communities across cities like Toronto, Vancouver, Montreal, and Calgary. Everyday Canadian culture emphasizes politeness, consensus, quiet consideration for others, and pride in shared public spaces.
    </p>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">1</span>
      <h2 class="topic-title">Local Customs</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Shoes off indoors:</strong> Taking your shoes off immediately inside the entryway of a private home is almost universal across Canada—partly due to rain, snow, and winter salt, and partly out of respect for the host's floors. Many hosts offer clean indoor slippers or socks.</li>
      <li><strong>Tipping and tax:</strong> Like the US, provincial and federal sales taxes (GST/HST/PST) are added at checkout rather than included on price tags. Tipping <strong>15%–20%</strong> at sit-down restaurants, bars, salons, and for delivery services is standard practice.</li>
      <li><strong>Bilingual awareness (Quebec and beyond):</strong> In Quebec—and in parts of New Brunswick, Ottawa, and Manitoba—French is central to daily life. Beginning an interaction in Montreal or Quebec City with a friendly <em>"Bonjour"</em> before switching to English (if needed) is warmly appreciated.</li>
      <li><strong>Seasonal readiness:</strong> Canadians talk about the weather frequently—not just as small talk, but as practical bonding. Dressing in warm winter layers and clearing snow from your own sidewalk or driveway are important community customs.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">2</span>
      <h2 class="topic-title">Cultural Traditions</h2>
    </div>
    <ul class="topic-list">
      <li><strong>National and civic holidays:</strong> <strong>Canada Day (July 1)</strong> celebrates confederation with concerts, community picnics, and fireworks. <strong>Canadian Thanksgiving</strong> falls earlier than the US holiday—on the <em>second Monday of October</em>. <strong>Victoria Day</strong> (late May) kicks off cottage and camping season, and <strong>Remembrance Day (November 11)</strong> honors veterans, with many people wearing red poppies.</li>
      <li><strong>Indigenous recognition:</strong> Public events, schools, and workplaces often begin with a <strong>Land Acknowledgment</strong> recognizing the traditional territories of First Nations, Inuit, and Métis peoples. <strong>National Day for Truth and Reconciliation (September 30)</strong>—also known as Orange Shirt Day—is a solemn day of learning and reflection.</li>
      <li><strong>Multicultural festivals &amp; winter sports:</strong> Major cities celebrate Lunar New Year, Diwali, Eid, Caribana, and St-Jean-Baptiste Day (June 24 in Quebec) openly in public squares. Hockey, skating, and outdoor winter festivals are beloved community traditions.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">3</span>
      <h2 class="topic-title">Manners</h2>
    </div>
    <ul class="topic-list">
      <li><strong>The Canadian "Sorry":</strong> Canadians say "sorry" frequently—not only to admit fault, but to soften a request ("Sorry, could I squeeze past?"), show empathy, or keep a crowded sidewalk harmonious. Saying it back with a smile is the natural response.</li>
      <li><strong>Modesty and understatement:</strong> Boasting loudly about wealth, status, or achievements is generally discouraged. Quiet confidence and giving credit to teammates are valued in both social and workplace settings.</li>
      <li><strong>Greetings:</strong> A friendly handshake and first-name basis are common across English-speaking Canada. In Quebec and French-speaking circles, friends and family often greet with <em>la bise</em> (a light kiss near each cheek), while business contacts use a handshake and polite <em>vous</em> until invited to use <em>tu</em>.</li>
      <li><strong>Punctuality and polite indirectness:</strong> Being on time for appointments and work is important. Feedback is often phrased diplomatically; "That might be tricky" can mean "No, that won't work."</li>
    </ul>
  </div>
  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">4</span>
      <h2 class="topic-title">Standing in Line (Queuing)</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Orderly, patient lines:</strong> Canadians generally form neat, single-file queues at bus stops, coffee shops (such as Tim Hortons), grocery stores, and transit stations—even when there are no ropes or barriers marking the line.</li>
      <li><strong>Bus stop etiquette:</strong> At busy commuter stops, passengers typically line up along the sidewalk in the order they arrived rather than crowding the curb when the bus pulls up.</li>
      <li><strong>Respecting personal space:</strong> Keep roughly an arm's length behind the person in front of you. If you accidentally step too close or bump someone's backpack, a quick "Excuse me" or "Sorry about that" smooths things over immediately.</li>
      <li><strong>Self-checkout and checkout lanes:</strong> Wait until the customer ahead has finished paying and gathered their bags before stepping up to the card terminal.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">5</span>
      <h2 class="topic-title">Courtesy Towards Others</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Thanking transit drivers:</strong> Calling out a cheerful "Thank you!" to the bus driver as you exit—even from the rear doors—is a cherished habit in many Canadian cities, including Vancouver, Ottawa, and Halifax.</li>
      <li><strong>Door-holding and shared pathways:</strong> Holding the door for the person behind you is almost automatic—sometimes even when they are several paces back! On escalators, <strong>stand on the right and walk on the left</strong>. On snowy sidewalks, single-file walking helps oncoming pedestrians pass safely.</li>
      <li><strong>Quiet public spaces:</strong> Keep voices moderate on trains, buses, and in apartment hallways. Take off large backpacks on crowded subways or buses so you do not bump seated passengers.</li>
      <li><strong>Environmental care:</strong> Most municipalities have detailed recycling, compost ("green bin"), and trash sorting rules. Following your building's sorting bins and keeping parks spotless is seen as basic civic courtesy.</li>
    </ul>
  </div>

  <div class="callout avoid-break">
    <div class="callout-title">Regional Variation Note — Canada</div>
    <p>
      Canada's regions have distinct flavors: Atlantic provinces (Nova Scotia, Newfoundland, New Brunswick, PEI) are known for extra-warm, chatty neighborliness; Quebec blends North American life with vibrant Francophone European-influenced café and civic culture; Ontario and Alberta have brisk business hubs; and British Columbia leans outdoorsy and casual.
    </p>
  </div>

  <div class="callout warm avoid-break">
    <div class="callout-title">Quick Tip for Newcomers to Canada</div>
    <p>
      Do not mistake Canadian politeness for instant closeness—new friendships can take a little time to deepen. Joining a local community center class, recreational sports league, or library group is one of the easiest ways to turn friendly acquaintances into close friends.
    </p>
  </div>
</div>

<!-- ==================== PART 3: AUSTRALIA (PAGES 7–8) ==================== -->
<div class="page-break au-theme">
  <div class="region-banner au">
    <div class="region-banner-top">
      <h1>Australia</h1>
      <span class="region-tag">Destination 03</span>
    </div>
    <p class="region-intro">
      Australia is known for its sunny outdoor lifestyle, strong café culture, multicultural cities (like Sydney, Melbourne, Brisbane, and Perth), and deeply held egalitarian spirit—the belief that everyone deserves a "fair go" regardless of title or background.
    </p>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">1</span>
      <h2 class="topic-title">Local Customs</h2>
    </div>
    <ul class="topic-list">
      <li><strong>No mandatory tipping &amp; tax-included prices:</strong> Displayed prices already include GST (Goods and Services Tax), so the price on the tag is what you pay. Because hospitality staff earn regulated minimum wages, <strong>tipping is not expected</strong>—though rounding up or leaving 10% for exceptional sit-down service is always appreciated. Note that some restaurants add a 10%–15% surcharge on Sundays or public holidays.</li>
      <li><strong>"BYO" and barbecues:</strong> Invitations to a backyard barbecue ("barbie") or casual restaurant often say <strong>BYO</strong> ("Bring Your Own"), meaning bring your own drinks (and sometimes meat or a salad to share). It is polite to leave any leftover drinks with the host.</li>
      <li><strong>Café and pub culture:</strong> Australia has a passionate specialty coffee culture (try a "flat white" or "long black"); cafés often open early (6:30–7:00 AM) and close by mid-afternoon. At pubs, friends often take turns buying a round of drinks ("shouting a round")—if someone buys you a drink, offer to get the next one.</li>
      <li><strong>Sun safety and outdoor habits:</strong> Wearing sunscreen, sunglasses, and a hat is everyday common sense due to high UV levels. At patrolled beaches, always swim <strong>between the red and yellow flags</strong>.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">2</span>
      <h2 class="topic-title">Cultural Traditions</h2>
    </div>
    <ul class="topic-list">
      <li><strong>ANZAC Day (April 25):</strong> A deeply respected day honoring Australian and New Zealand service members, marked by solemn Dawn Services, marches, and community gatherings.</li>
      <li><strong>First Nations respect:</strong> Formal events, meetings, and schools frequently open with an <strong>Acknowledgement of Country</strong> (or a <strong>Welcome to Country</strong> delivered by a Traditional Custodian) honoring Aboriginal and Torres Strait Islander peoples' continuing connection to land and waters.</li>
      <li><strong>Summer holidays &amp; sports:</strong> Because seasons are reversed in the Southern Hemisphere, Christmas and New Year's fall in warm summer weather—often celebrated with seafood, backyard barbecues, or beach picnics. Sports like Australian Rules Football (AFL), cricket, rugby, soccer, and tennis unite communities year-round.</li>
      <li><strong>Australia Day (January 26):</strong> Celebrated by many with citizenship ceremonies and summer gatherings, while also recognized sensitively by others as a day of mourning for First Nations peoples—a reminder of ongoing national conversation.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">3</span>
      <h2 class="topic-title">Manners</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Egalitarianism and "mateship":</strong> Australians value treating CEOs, bus drivers, and servers with the same relaxed respect. Showing off wealth or pulling rank ("tall poppy" behavior) is frowned upon; humility and self-deprecating humor are widely admired.</li>
      <li><strong>Casual language and friendly teasing:</strong> First names are used almost everywhere right away. Words like "mate," "no worries," "cheers," and shortened words ("arvo" for afternoon, "brekkie" for breakfast) are warm and normal. Light, good-natured teasing ("banter") among friends is usually a sign that people like and accept you.</li>
      <li><strong>Greetings:</strong> A relaxed handshake, a smile, and "G'day" or "How are you going?" work in most situations. Just like in the US, "How are you going?" is a casual greeting rather than a request for a long life update.</li>
      <li><strong>Punctuality:</strong> Be on time for work, appointments, and restaurant bookings; arriving 10–15 minutes late to a relaxed backyard barbecue is completely normal.</li>
    </ul>
  </div>
  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">4</span>
      <h2 class="topic-title">Standing in Line (Queuing)</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Keep left on escalators and walkways:</strong> Because Australia drives on the <strong>left side of the road</strong>, pedestrian flow mirrors it: on escalators, <strong>stand on the left and walk past on the right</strong>. Keep to the left on busy sidewalks and shared bike paths too.</li>
      <li><strong>Fair, orderly queues:</strong> Queuing fairly ("waiting your turn") ties directly into the Australian ideal of a "fair go." Pushing in is strongly disliked.</li>
      <li><strong>Pub and café counters:</strong> At a busy pub bar, people often stand side by side along the counter rather than in a deep single line, and bartenders keep track of who arrived next. Make calm eye contact—waving money or snapping fingers at staff is considered rude.</li>
      <li><strong>Transit boarding:</strong> Wait neatly to the sides of train or tram doors so passengers can exit first. Tap your transit card (such as Opal in Sydney or Myki in Melbourne) promptly so you do not hold up the gate line.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">5</span>
      <h2 class="topic-title">Courtesy Towards Others</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Sitting in the front of a taxi:</strong> If you are riding alone in a taxi or rideshare, sitting in the front passenger seat is common and friendly in Australia (though sitting in the back is also completely fine—do whichever feels most comfortable).</li>
      <li><strong>Thanking service staff:</strong> Saying "Cheers, thanks!" to bus drivers, baristas, and retail workers is everyday etiquette. Treating hospitality workers as equals matters deeply.</li>
      <li><strong>Beach, park, and wildlife care:</strong> Take all litter with you from beaches and national parks, clean public electric barbecues after using them so they are ready for the next family, and never feed native wildlife.</li>
      <li><strong>Respecting quiet hours and neighbors:</strong> A quick wave to neighbors on your street is customary. Keep noise considerate at night, and be mindful of local fire bans during hot, dry summer months.</li>
    </ul>
  </div>

  <div class="callout avoid-break">
    <div class="callout-title">Regional Variation Note — Australia</div>
    <p>
      Sydney is fast-paced and harbor-focused; Melbourne is famed for arts, laneway cafés, and AFL football; Brisbane, Perth, and Adelaide feel slightly more laid-back; and regional or rural towns ("country Australia") are especially warm and community-oriented—drivers on quiet country roads may even raise a finger off the steering wheel in a friendly wave as they pass.
    </p>
  </div>

  <div class="callout warm avoid-break">
    <div class="callout-title">Quick Tip for Newcomers to Australia</div>
    <p>
      If an Australian coworker teases you gently or uses a shortened version of your name, it is usually a warm sign of inclusion rather than disrespect. A relaxed smile or friendly joke back builds instant rapport.
    </p>
  </div>
</div>

<!-- ==================== PART 4: EUROPEAN UNION (PAGES 9–11) ==================== -->
<div class="page-break eu-theme">
  <div class="region-banner eu">
    <div class="region-banner-top">
      <h1>The European Union</h1>
      <span class="region-tag">Destination 04</span>
    </div>
    <p class="region-intro">
      The European Union is a union of <strong>27 distinct member states</strong>—each with its own language, history, and local rhythm, from Sweden and Germany to France, Italy, Spain, Poland, and Ireland. While there is no single "European culture," newcomers will notice strong shared values around work-life balance, public transit, sustainability, and civic space—alongside meaningful regional differences highlighted below.
    </p>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">1</span>
      <h2 class="topic-title">Local Customs</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Tax-included prices &amp; modest tipping:</strong> Displayed prices across the EU already include VAT (Value-Added Tax). Service staff receive regular salaries, so <strong>large American-style tips are not expected</strong>. Rounding up the bill or leaving <strong>5%–10%</strong> for good sit-down table service is common in Germany, Austria, France, and the Netherlands; in Italy, a small per-person cover charge (<em>coperto</em>) may appear on the receipt instead.</li>
      <li><strong>Dining pace and asking for the bill:</strong> Meals—especially dinners—are meant to be savored. Servers rarely bring the bill until you ask for it, because rushing diners is considered impolite. Catch the server's eye and politely request the check.</li>
      <li><strong>Shopping hours and Sunday closures:</strong> In countries like <strong>Germany and Austria</strong>, most supermarkets and retail shops are closed on Sundays (<em>Sonntagsruhe</em>) to protect rest and family time. In parts of <strong>Northern, Eastern, and Southern Europe</strong> (such as Sweden, Ireland, or major tourist districts in Spain and Italy), Sunday hours are more flexible. Always bring reusable shopping bags—stores charge for bags.</li>
      <li><strong>Shoes indoors:</strong> Removing shoes at the front door is strongly expected in <strong>Northern, Central, and Eastern Europe</strong> (Germany, Sweden, Finland, Poland, Czechia), while in parts of <strong>Southern Europe and Ireland</strong> households vary more—watch the entryway or ask your host.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">2</span>
      <h2 class="topic-title">Cultural Traditions</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Protected vacation &amp; seasonal rhythm:</strong> Paid annual leave (often 4–6 weeks) is widely respected. In <strong>August</strong>, many smaller businesses and offices in France, Italy, and Spain slow down or close for summer holidays.</li>
      <li><strong>Local markets, cafés &amp; plazas:</strong> Weekly open-air farmers' markets, neighborhood bakeries, and evening strolls (like Italy's <em>passeggiata</em> or Spain's <em>paseo</em>) are pillars of daily social life.</li>
      <li><strong>Rich calendar of national &amp; religious holidays:</strong> While Christmas markets, Easter, and New Year's are celebrated widely, each country has signature traditions—such as <strong>Midsummer</strong> in Sweden and Finland, <strong>Bastille Day (July 14)</strong> in France, <strong>St. Patrick's Day (March 17)</strong> in Ireland, <strong>Carnival</strong> in Germany, Italy, and Spain, and <strong>All Saints' Day (November 1)</strong> across Catholic regions.</li>
      <li><strong>Greeting shopkeepers:</strong> Entering a small bakery, pharmacy, or boutique in France, Italy, Germany, or Spain without saying "Hello" (<em>Bonjour</em>, <em>Buongiorno</em>, <em>Guten Tag</em>, <em>Hola</em>) is often seen as cold—always greet staff upon walking in and say goodbye when leaving.</li>
    </ul>
  </div>
  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">3</span>
      <h2 class="topic-title">Manners</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Formal vs. informal "you":</strong> Most continental European languages distinguish between formal and informal "you" (French <em>vous/tu</em>, German <em>Sie/du</em>, Spanish <em>usted/tú</em>, Italian <em>Lei/tu</em>, Polish <em>Pan/Pani</em>). Start with the formal form and titles/last names with older people, officials, and new business contacts until invited to switch. (Sweden and Denmark are notable exceptions, where first names and informal <em>du</em> are used almost everywhere.)</li>
      <li><strong>Greetings — handshakes vs. cheek kisses:</strong> In professional settings, a brief handshake is universal. Among social friends, light cheek kisses are common in France (<em>la bise</em>, usually 2 cheeks, varying by region), Spain, Italy, and Belgium (often 2 or 3)—whereas in Germany, Nordic countries, and Ireland, a handshake or brief hug is more typical. Let the local person lead.</li>
      <li><strong>Punctuality varies by region:</strong> In <strong>Northern and Central Europe</strong> (Germany, Netherlands, Austria, Denmark, Sweden), arriving right on time—or 5 minutes early—is essential for both work and social dinners. In <strong>Southern Europe</strong> (Spain, Italy, Greece, Portugal), business meetings still value timeliness, while social gatherings are often more relaxed by 10–20 minutes.</li>
      <li><strong>Directness and dining etiquette:</strong> Dutch, German, and Nordic communication can sound very direct to newcomers—it reflects honesty and clarity, not anger. At the table, keep both wrists resting lightly near the table edge (rather than one hand hidden in your lap), and wait for the host's toast ("<em>Prost!</em>", "<em>Santé!</em>", "<em>¡Salud!</em>") before taking the first sip.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">4</span>
      <h2 class="topic-title">Standing in Line (Queuing)</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Ireland (and neighboring UK norms) vs. Continental Europe:</strong> In <strong>Ireland</strong>—an English-speaking EU member whose queuing culture closely resembles that of the neighboring UK (outside the EU)—orderly, polite single-file queues are strictly observed at bus stops, cafés, and shops.</li>
      <li><strong>Ticket-number systems:</strong> Across much of <strong>Continental Europe</strong> (especially at bakeries, deli counters, pharmacies, post offices, and government offices in Italy, Spain, France, Sweden, and Germany), look immediately for a <strong>paper number dispenser</strong> by the entrance. Taking a ticket guarantees your turn even if people stand scattered around the room.</li>
      <li><strong>"Who is last?" in informal lines:</strong> In parts of Southern and Eastern Europe, queues at small shops or markets may look like a loose cluster rather than a straight line. Asking politely <em>"¿Quién es el último?"</em> (Spain) or <em>"Chi è l'ultimo?"</em> (Italy)—"Who is last?"—lets you claim your spot respectfully without pushing.</li>
      <li><strong>Escalators:</strong> On continental European escalators (and in Ireland/UK), <strong>stand on the right and walk on the left</strong>.</li>
    </ul>
  </div>

  <div class="topic-card avoid-break">
    <div class="topic-header">
      <span class="topic-num">5</span>
      <h2 class="topic-title">Courtesy Towards Others</h2>
    </div>
    <ul class="topic-list">
      <li><strong>Personal space &amp; voice volume:</strong> Personal space bubbles tend to be wider—and public conversations quieter—in <strong>Nordic and Central Europe</strong> (Finland, Sweden, Germany, Austria) than in lively <strong>Mediterranean plazas and cafés</strong> (Spain, Italy, Greece), where animated conversation and closer proximity signal warmth.</li>
      <li><strong>Public transit &amp; cycling lanes:</strong> Always let exiting passengers leave trains, trams, and buses first, and yield priority seats. In cycling capitals like the Netherlands, Denmark, and Germany, <strong>never walk or stand in marked bike lanes</strong>—cyclists move quickly and have the right-of-way.</li>
      <li><strong>Quiet hours &amp; recycling:</strong> Many European apartment buildings observe strict quiet hours (such as Germany's <em>Ruhezeit</em> on weeknights and all day Sunday—avoid vacuuming or drilling on Sundays). Recycling and bottle-deposit return machines (<em>Pfand</em> / <em>Pant</em>) are taken seriously across the EU.</li>
    </ul>
  </div>
</div>

<div class="page-break eu-theme">
  <div class="section-eyebrow">European Union · Regional Nuances</div>
  <h2 class="page-title" style="font-size: 17pt; margin-bottom: 8pt;">Navigating Key Differences Across Europe</h2>
  <p class="lead-text" style="font-size: 9.3pt; margin-bottom: 10pt;">
    Because the EU brings together 27 sovereign nations, habits that feel completely normal in one country can surprise someone moving from another. Here is a quick map of the most noticeable everyday contrasts:
  </p>

  <div class="two-col">
    <div class="mini-card">
      <h4>Northern &amp; Central Europe</h4>
      <p>
        <em>Examples: Germany, Netherlands, Sweden, Finland, Denmark, Austria.</em><br><br>
        <strong>Punctuality:</strong> Strictly on time for work and social plans.<br>
        <strong>Dining:</strong> Earlier dinners (often 6:00–7:30 PM).<br>
        <strong>Space &amp; Volume:</strong> Wider personal space, quieter trains, direct and concise speech.<br>
        <strong>Home &amp; Sundays:</strong> Shoes off indoors; quiet Sundays (strict shop closures in Germany/Austria).
      </p>
    </div>
    <div class="mini-card">
      <h4>Southern &amp; Mediterranean Europe</h4>
      <p>
        <em>Examples: Spain, Italy, Greece, Portugal.</em><br><br>
        <strong>Punctuality:</strong> Timely for business, more flexible for social meetups.<br>
        <strong>Dining:</strong> Later dinners (8:00–10:00 PM, especially in Spain).<br>
        <strong>Space &amp; Volume:</strong> Closer conversational distance, warm gestures, lively cafés and plazas.<br>
        <strong>Social Life:</strong> Multi-generational evening strolls and long shared meals.
      </p>
    </div>
    <div class="mini-card">
      <h4>Ireland (and Neighboring UK Context)</h4>
      <p>
        <em>EU Member: Ireland. (Note: the UK is outside the EU but shares many everyday social norms.)</em><br><br>
        <strong>Queuing:</strong> Highly orderly single-file lines; cutting is a major faux pas.<br>
        <strong>Communication:</strong> Warm, indirect, humorous, and rich in small talk.<br>
        <strong>Pubs &amp; Rounds:</strong> Taking turns buying rounds for your group is customary; "please" and "thank you" are used constantly.
      </p>
    </div>
    <div class="mini-card">
      <h4>Western &amp; Central-Eastern Europe</h4>
      <p>
        <em>Examples: France, Belgium, Poland, Czechia, Hungary, Baltic States.</em><br><br>
        <strong>Formality:</strong> Polite greetings (<em>Bonjour</em>, <em>Dzień dobry</em>) and formal titles matter on first meeting.<br>
        <strong>Hospitality:</strong> Generous home hosting; bringing flowers (often an odd number in Central/Eastern Europe) or sweets is warmly welcomed.<br>
        <strong>Public Life:</strong> Strong café, bakery, and neighborhood market traditions.
      </p>
    </div>
  </div>

  <div class="callout warm" style="margin-top: 12pt;">
    <div class="callout-title">Quick Tip for Newcomers to the EU</div>
    <p>
      Learn five polite words in your host country's local language right away: <strong>Hello, Please, Thank you, Excuse me, and Goodbye.</strong> Even in cities where English is widely spoken, opening with a local greeting shows respect and immediately warms up everyday interactions.
    </p>
  </div>

  <div class="callout" style="margin-top: 10pt;">
    <div class="callout-title">Remember: Cities vs. Small Towns Everywhere</div>
    <p>
      Across all four destinations in this booklet—the US, Canada, Australia, and the EU—life in a global capital (New York, Toronto, Sydney, Paris, Berlin) often has more in common with other major cities than with rural towns in the same country. Stay observant, stay curious, and give yourself time to settle into your local neighborhood's rhythm.
    </p>
  </div>
</div>

<!-- ==================== PAGE 12: AT-A-GLANCE COMPARISON TABLE ==================== -->
<div class="page-break">
  <div class="section-eyebrow">Quick Reference</div>
  <h1 class="page-title">At-a-Glance Regional Comparison</h1>
  <p class="lead-text" style="font-size: 9.2pt; margin-bottom: 10pt;">
    Use this summary table to compare everyday habits across the United States, Canada, Australia, and the European Union. Keep in mind that local customs vary by city, region, and household.
  </p>

  <table class="compare-table">
    <thead>
      <tr>
        <th>Everyday Topic</th>
        <th>United States</th>
        <th>Canada</th>
        <th>Australia</th>
        <th>European Union (27 States)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Tax &amp; Tipping</td>
        <td>Sales tax added at checkout. Tip <strong>15%–20%</strong> at sit-down restaurants and for personal services.</td>
        <td>Sales tax added at checkout. Tip <strong>15%–20%</strong> at sit-down restaurants, bars, and salons.</td>
        <td>GST included in price. <strong>Tipping not expected</strong> (optional 10% for standout service); watch for Sunday surcharges.</td>
        <td>VAT included in price. <strong>Modest tipping</strong>: round up or leave 5%–10% for good table service; check for <em>coperto</em> in Italy.</td>
      </tr>
      <tr>
        <td>Greetings &amp; Names</td>
        <td>First names quickly; firm handshake; "How are you?" is a casual greeting.</td>
        <td>First names common; handshake; cheek kisses (<em>la bise</em>) among friends in Quebec.</td>
        <td>Very casual; first names immediately; "G'day" / "How are you going?" and friendly banter.</td>
        <td>Start formal (<em>vous/Sie/usted</em>) in most continental states; handshakes for business; cheek kisses vary by country.</td>
      </tr>
      <tr>
        <td>Shoes Indoors</td>
        <td>Varies by household—glance at the entryway or ask the host.</td>
        <td><strong>Shoes off</strong> at the front door is nearly universal.</td>
        <td>Casual; often shoes off on carpets or inside, varies by home.</td>
        <td><strong>Shoes off</strong> in Northern/Central/Eastern Europe; varies more in Southern Europe &amp; Ireland.</td>
      </tr>
      <tr>
        <td>Punctuality</td>
        <td>On time for work &amp; bookings; 10–15 min buffer okay for casual parties.</td>
        <td>On time for work, appointments, and dinner invitations.</td>
        <td>On time for work &amp; bookings; relaxed for backyard barbecues.</td>
        <td><strong>Strict</strong> in Northern/Central Europe; more flexible socially in Southern Europe.</td>
      </tr>
      <tr>
        <td>Standing in Line</td>
        <td>Strict first-come, first-served; arm's-length spacing; watch for single feeder lines.</td>
        <td>Neat, patient single-file queues—even at unmarked bus stops.</td>
        <td>Fair, orderly lines; stand side-by-side at pub bars; <strong>stand LEFT on escalators</strong>.</td>
        <td>Strict queues in Ireland; look for <strong>number tickets</strong> or ask "Who is last?" in parts of Continental Europe.</td>
      </tr>
      <tr>
        <td>Escalators &amp; Walkways</td>
        <td>Stand <strong>right</strong>, pass left.</td>
        <td>Stand <strong>right</strong>, pass left.</td>
        <td>Stand <strong>left</strong>, pass right (mirrors left-hand driving).</td>
        <td>Stand <strong>right</strong>, pass left (Continental Europe &amp; Ireland).</td>
      </tr>
      <tr>
        <td>Personal Space &amp; Courtesy</td>
        <td>Arm's-length space; friendly small talk; hold doors; return shopping carts.</td>
        <td>Frequent polite "sorry"; thank bus drivers; quiet transit; careful recycling.</td>
        <td>Egalitarian ("fair go"); thank staff ("cheers"); clean public BBQs; swim between flags.</td>
        <td>Quieter/wider space in North; livelier/closer in South; stay out of bike lanes; respect Sunday quiet hours.</td>
      </tr>
      <tr>
        <td>Signature Traditions</td>
        <td>Thanksgiving (Nov), July 4, Halloween, potlucks, local sports.</td>
        <td>Canada Day (July 1), Thanksgiving (Oct), Land Acknowledgments, winter sports.</td>
        <td>ANZAC Day (Apr 25), Acknowledgement of Country, summer Christmas, BYO barbies.</td>
        <td>Protected August vacations, weekly markets, Midsummer, Bastille Day, St. Patrick's Day, Carnival.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-top: 10pt;">
    <div class="callout-title">Universal Courtesy Across All Four Destinations</div>
    <p>
      No matter where you settle, five habits are welcomed everywhere: <strong>1)</strong> let exiting passengers leave trains, buses, and elevators before boarding; <strong>2)</strong> offer priority seats to those who need them; <strong>3)</strong> use headphones in public; <strong>4)</strong> respect local recycling and litter rules; and <strong>5)</strong> greet service workers with warmth and patience.
    </p>
  </div>
</div>

<!-- ==================== PAGES 13–14: KNOWLEDGE QUIZ (10 QUESTIONS, A–E) ==================== -->
<div class="page-break">
  <div class="section-eyebrow">Check Your Understanding</div>
  <h1 class="page-title">Newcomer Knowledge Quiz</h1>
  <div class="quiz-intro-bar">
    <p style="margin-bottom: 0; font-size: 9pt;">
      <strong>Instructions:</strong> Test what you have learned across all four destinations. Each of the <strong>10 multiple-choice questions</strong> below has <strong>five options (A–E)</strong>. Choose the single best answer for each question, then check your results in the Answer Key on Page 16.
    </p>
  </div>

  <!-- Q1 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 1</span>
      <span class="quiz-q-tag">United States · Local Customs</span>
    </div>
    <div class="quiz-q-stem">At a sit-down restaurant in the United States, the menu prices for your meal total $40. What should you generally expect when paying the bill?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>You will pay exactly $40 because sales tax and service charges are always built into US menu prices.</span></li>
      <li><span class="opt-letter">B</span><span>Local sales tax will be added to the $40, and leaving a tip of roughly 15%–20% of the pre-tax total is standard.</span></li>
      <li><span class="opt-letter">C</span><span>Leaving a tip is considered insulting because servers prefer a polite compliment instead.</span></li>
      <li><span class="opt-letter">D</span><span>You should leave exactly 5% in coins on the table and never tip by credit card.</span></li>
      <li><span class="opt-letter">E</span><span>You must ask the host to remove sales tax if you are a newcomer or visitor.</span></li>
    </ul>
  </div>

  <!-- Q2 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 2</span>
      <span class="quiz-q-tag">United States · Manners</span>
    </div>
    <div class="quiz-q-stem">A new coworker in the United States passes you in the hallway, smiles, and asks, "Hey, how are you doing?" What is the most typical response?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Stop them for five minutes to share a full update on your health and family history.</span></li>
      <li><span class="opt-letter">B</span><span>Ignore the question because it is rude to speak in office hallways.</span></li>
      <li><span class="opt-letter">C</span><span>Give a brief, friendly reply such as "Good, thanks! How about you?" and keep moving.</span></li>
      <li><span class="opt-letter">D</span><span>Bow formally and ask for permission to use their first name before replying.</span></li>
      <li><span class="opt-letter">E</span><span>Answer only with "Yes" or "No" so you do not overshare.</span></li>
    </ul>
  </div>

  <!-- Q3 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 3</span>
      <span class="quiz-q-tag">Canada · Local Customs</span>
    </div>
    <div class="quiz-q-stem">You are invited to a friend's house for dinner in Canada on a rainy autumn evening. What is the most widely expected custom as soon as you step inside the front door?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Keep your outdoor shoes on so your host does not think you are making yourself too comfortable.</span></li>
      <li><span class="opt-letter">B</span><span>Wait outside on the porch until dinner is served on the table.</span></li>
      <li><span class="opt-letter">C</span><span>Walk straight into the kitchen to inspect what the host is cooking.</span></li>
      <li><span class="opt-letter">D</span><span>Remove your outdoor shoes at the entryway before walking further into the home.</span></li>
      <li><span class="opt-letter">E</span><span>Hand the host cash to help cover the cost of groceries.</span></li>
    </ul>
  </div>

  <!-- Q4 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 4</span>
      <span class="quiz-q-tag">Canada · Manners &amp; Courtesy</span>
    </div>
    <div class="quiz-q-stem">While walking through a busy Canadian train station, someone accidentally brushes past your coat and immediately says "Sorry," and later a stranger says "Sorry" when asking to reach a brochure behind you. What does this habit usually mean?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>They are making a formal admission of serious personal fault and expect an argument.</span></li>
      <li><span class="opt-letter">B</span><span>They are using "sorry" as a polite social cushion to keep shared spaces friendly and harmonious.</span></li>
      <li><span class="opt-letter">C</span><span>They are annoyed that you are standing in the station and want you to leave.</span></li>
      <li><span class="opt-letter">D</span><span>They assume you do not speak English or French.</span></li>
      <li><span class="opt-letter">E</span><span>They are signaling that you owe them a tip or favor.</span></li>
    </ul>
  </div>

  <!-- Q5 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 5</span>
      <span class="quiz-q-tag">Australia · Customs &amp; Traditions</span>
    </div>
    <div class="quiz-q-stem">A neighbor in Australia invites you to a Saturday afternoon backyard barbecue ("barbie") and writes "BYO" on the message. What does this mean?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>"Be Youthful Only" — the event is exclusively for teenagers and students.</span></li>
      <li><span class="opt-letter">B</span><span>"Book Your Order" — you must pay the host in advance for a set three-course menu.</span></li>
      <li><span class="opt-letter">C</span><span>"Bring Your Own" — bring your own drinks (and sometimes meat or a side dish to share) in a relaxed, casual setting.</span></li>
      <li><span class="opt-letter">D</span><span>"Black-Tie Year-Round Occasion" — formal evening wear is required.</span></li>
      <li><span class="opt-letter">E</span><span>"Bring Your Official ID" — the host will check passports at the gate.</span></li>
    </ul>
  </div>

  <!-- Q6 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 6</span>
      <span class="quiz-q-tag">Australia · Standing in Line</span>
    </div>
    <div class="quiz-q-stem">You are riding an escalator at a busy commuter rail station in Sydney or Melbourne, Australia. Which side should you stand on so people in a hurry can walk past?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Stand on the left side and leave the right side open for people walking past.</span></li>
      <li><span class="opt-letter">B</span><span>Stand on the right side and leave the left side open, just like in the US and Canada.</span></li>
      <li><span class="opt-letter">C</span><span>Stand directly in the middle so nobody walks on moving stairs.</span></li>
      <li><span class="opt-letter">D</span><span>Walk backward on the right side while holding your bag on the left.</span></li>
      <li><span class="opt-letter">E</span><span>Alternate sides on every second step depending on the time of day.</span></li>
    </ul>
  </div>

  <!-- Q7 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 7</span>
      <span class="quiz-q-tag">European Union · Regional Differences</span>
    </div>
    <div class="quiz-q-stem">You are relocating within the European Union from Germany to Spain. Which everyday lifestyle shift are you most likely to notice?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Dinner in Spain is typically served much earlier (around 5:00 PM) than in Germany.</span></li>
      <li><span class="opt-letter">B</span><span>Spain enforces stricter nationwide Sunday supermarket closures than Germany.</span></li>
      <li><span class="opt-letter">C</span><span>Dinner hours and social evenings in Spain tend to start noticeably later, with livelier plaza and café culture compared to Germany's earlier dinners and quiet Sundays.</span></li>
      <li><span class="opt-letter">D</span><span>Tipping 25% is legally required on every restaurant receipt in Spain, unlike Germany.</span></li>
      <li><span class="opt-letter">E</span><span>There are no noticeable everyday differences because all 27 EU countries share identical schedules and customs.</span></li>
    </ul>
  </div>

  <!-- Q8 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 8</span>
      <span class="quiz-q-tag">European Union · Manners</span>
    </div>
    <div class="quiz-q-stem">You are meeting an older neighbor or a new supervisor for the first time in France or Germany. What is the most respectful way to address them at first?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Immediately use their first name and the informal "you" (<em>tu</em> / <em>du</em>) to show friendliness.</span></li>
      <li><span class="opt-letter">B</span><span>Use the formal "you" (<em>vous</em> / <em>Sie</em>) along with a polite title and last name until they invite you to switch.</span></li>
      <li><span class="opt-letter">C</span><span>Greet them with three cheek kisses right away in a business office.</span></li>
      <li><span class="opt-letter">D</span><span>Avoid saying "Hello" until they have spoken to you at least twice.</span></li>
      <li><span class="opt-letter">E</span><span>Call them "mate" in English because formal forms of address are no longer used anywhere in Europe.</span></li>
    </ul>
  </div>

  <!-- Q9 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 9</span>
      <span class="quiz-q-tag">European Union · Standing in Line</span>
    </div>
    <div class="quiz-q-stem">How does standing in line in Ireland (and neighboring UK norms) often compare with small shops or service counters in parts of continental Europe?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Neither Ireland nor continental Europe uses any form of queuing or turn-taking.</span></li>
      <li><span class="opt-letter">B</span><span>Ireland uses paper ticket machines at every bus stop, while continental Europe never uses ticket dispensers.</span></li>
      <li><span class="opt-letter">C</span><span>In Ireland, orderly single-file queues are strictly expected, whereas in parts of continental Europe you should often look for a paper number dispenser or politely ask "Who is last?" in looser clusters.</span></li>
      <li><span class="opt-letter">D</span><span>In Ireland, cutting to the front of a line is encouraged as a sign of confidence.</span></li>
      <li><span class="opt-letter">E</span><span>In continental Europe, customers are served alphabetically by last name rather than by arrival order.</span></li>
    </ul>
  </div>

  <!-- Q10 -->
  <div class="quiz-q avoid-break">
    <div class="quiz-q-header">
      <span class="quiz-q-num">Question 10</span>
      <span class="quiz-q-tag">All Four Destinations · Courtesy</span>
    </div>
    <div class="quiz-q-stem">Whether you are commuting in New York, Toronto, Sydney, or Berlin, you are waiting on the platform when a crowded train pulls in and the doors open. What is the universally courteous thing to do?</div>
    <ul class="quiz-options">
      <li><span class="opt-letter">A</span><span>Stand directly in front of the center of the doors and push inside immediately so you get a seat.</span></li>
      <li><span class="opt-letter">B</span><span>Hold the doors open with your arm while finishing a loud phone call on speakerphone.</span></li>
      <li><span class="opt-letter">C</span><span>Step neatly to the sides of the doors and let all exiting passengers get off completely before boarding.</span></li>
      <li><span class="opt-letter">D</span><span>Wait for two full trains to pass before stepping onto the platform.</span></li>
      <li><span class="opt-letter">E</span><span>Ask the driver for permission before stepping through the rear doors.</span></li>
    </ul>
  </div>
</div>

<!-- ==================== PAGES 15–16: ANSWER KEY & EXPLANATIONS ==================== -->
<div class="page-break">
  <div class="section-eyebrow">Quiz Review</div>
  <h1 class="page-title">Answer Key &amp; Explanations</h1>
  <p class="lead-text" style="font-size: 9.2pt; margin-bottom: 10pt;">
    Check your answers below. Each explanation highlights the everyday cultural principle behind the right choice.
  </p>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q1 · <span>B</span></div>
    <div class="ans-body">
      <div class="ans-title">Sales tax and 15%–20% tipping in the United States</div>
      In the US, menu prices exclude local sales tax, which is added on the bill. Tipping 15%–20% of the pre-tax total at sit-down restaurants is standard because servers rely heavily on tips as part of their earnings.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q2 · <span>C</span></div>
    <div class="ans-body">
      <div class="ans-title">"How are you?" as a friendly greeting</div>
      In passing interactions in the US (and similarly in Canada and Australia), "How are you doing?" works like a warm "Hello." A brief, upbeat reply ("Good, thanks! How about you?") matches the casual rhythm of the moment.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q3 · <span>D</span></div>
    <div class="ans-body">
      <div class="ans-title">Removing shoes indoors in Canada</div>
      Taking off outdoor shoes at the entryway is nearly universal in Canadian homes to keep floors clean from rain, snow, and winter salt and to show respect for your host.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q4 · <span>B</span></div>
    <div class="ans-body">
      <div class="ans-title">The polite Canadian "Sorry"</div>
      In Canada, "sorry" is frequently used as a courteous social lubricant—to soften a small request, ease a crowded moment, or express empathy—rather than an admission of serious wrongdoing.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q5 · <span>C</span></div>
    <div class="ans-body">
      <div class="ans-title">"BYO" at an Australian barbecue</div>
      "BYO" stands for "Bring Your Own." At casual Australian barbecues (and some restaurants), guests bring their own beverages—and sometimes meat or a salad to share—reflecting Australia's relaxed, egalitarian hosting style.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q6 · <span>A</span></div>
    <div class="ans-body">
      <div class="ans-title">Standing on the left on Australian escalators</div>
      Because Australia drives on the left side of the road, pedestrian flow follows the same side: stand on the left on escalators and leave the right side clear for walkers—the opposite of the US, Canada, and Europe.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q7 · <span>C</span></div>
    <div class="ans-body">
      <div class="ans-title">Northern/Central vs. Southern European rhythms</div>
      The EU's 27 member states have distinct daily schedules. Moving from Germany to Spain typically brings later dinner hours (often 8:30–10:00 PM) and lively evening plazas, compared with Germany's earlier dinners and strict Sunday quiet hours and shop closures.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q8 · <span>B</span></div>
    <div class="ans-body">
      <div class="ans-title">Formal "you" on first meeting in France and Germany</div>
      In France, Germany, and many other continental European countries, beginning with the formal "you" (<em>vous</em> / <em>Sie</em>) and polite titles shows respect. Wait for the older person or senior colleague to suggest switching to first names.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q9 · <span>C</span></div>
    <div class="ans-body">
      <div class="ans-title">Queuing in Ireland vs. Continental Europe</div>
      Ireland (like neighboring UK) follows strict, orderly single-file queuing. Across much of continental Europe, busy bakeries, pharmacies, and offices frequently use paper number dispensers, or in looser clusters you can politely ask "Who is last?" to hold your turn.
    </div>
  </div>

  <div class="answer-item avoid-break">
    <div class="ans-badge">Q10 · <span>C</span></div>
    <div class="ans-body">
      <div class="ans-title">Universal public transit courtesy</div>
      Across the US, Canada, Australia, and the EU alike, stepping aside so exiting riders can leave the train or bus completely before you board keeps transit safe, smooth, and respectful for everyone.
    </div>
  </div>

  <div class="closing-box avoid-break">
    <h3>Wishing You a Warm &amp; Confident New Chapter</h3>
    <p>
      Adapting to a new country takes patience—not perfection. Every local custom you learn is another bridge to feeling at home. Stay curious, smile often, ask questions when you are unsure, and remember that your own background and traditions also enrich the community you are joining. Welcome home!
    </p>
  </div>
</div>

</body>
</html>
"""

HTML_PATH.write_text(HTML_CONTENT, encoding="utf-8")
print(f"Wrote HTML: {HTML_PATH} ({len(HTML_CONTENT)} bytes)")

cmd = [
    "google-chrome",
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--print-to-pdf-no-header",
    f"--print-to-pdf={PDF_PATH}",
    HTML_PATH.as_uri(),
]
res = subprocess.run(cmd, capture_output=True, text=True)
print("Chrome exit code:", res.returncode)
if res.stderr:
    print("Chrome stderr:", res.stderr[:500])
print(f"PDF exists: {PDF_PATH.exists()}, size: {PDF_PATH.stat().st_size if PDF_PATH.exists() else 0} bytes")
