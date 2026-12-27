/* Renders the booklet columns and quiz, and switches language via the dropdown.
   Works from GitHub Pages and from a local file:// URL (no fetch, no server). */
(function () {
  "use strict";

  var BOOKLET = window.BOOKLET;
  var UI = window.UI;
  var LANGS = ["en", "hi", "bn", "te", "prs", "ar", "ur"];
  var RTL = { prs: true, ar: true, ur: true };
  var HTML_LANG = { en: "en", hi: "hi", bn: "bn", te: "te", prs: "fa-AF", ar: "ar", ur: "ur" };
  var PDFS = [
    ["en", "files/Newcomer_Adaptation_Booklet.pdf"],
    ["hi", "files/Newcomer_Adaptation_Booklet_Hindi.pdf"],
    ["bn", "files/Newcomer_Adaptation_Booklet_Bengali.pdf"],
    ["te", "files/Newcomer_Adaptation_Booklet_Telugu.pdf"],
    ["prs", "files/Newcomer_Adaptation_Booklet_Dari.pdf"],
    ["ar", "files/Newcomer_Adaptation_Booklet_Arabic.pdf"],
    ["ur", "files/Newcomer_Adaptation_Booklet_Urdu.pdf"],
    ["all", "files/Newcomer_Adaptation_Booklet_All_6_Languages.pdf"]
  ];

  var current = "en";
  var picks = {};      // question index -> chosen letter
  var checked = false; // whether answers have been checked
  var keyOpen = false;

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  // Booklet strings only contain <strong>, <em>, <br>; insert as-is.
  function rich(s) { return s == null ? "" : String(s); }
  function fmt(tpl, vars) {
    return String(tpl).replace(/\{(\w+)\}/g, function (_, k) { return vars[k]; });
  }

  function readLang() {
    var m = /(?:^|[?#&])lang=([a-z-]+)/i.exec(location.search + location.hash);
    if (m && LANGS.indexOf(m[1].toLowerCase()) >= 0) return m[1].toLowerCase();
    try {
      var saved = localStorage.getItem("batonr-lang");
      if (saved && LANGS.indexOf(saved) >= 0) return saved;
    } catch (e) { /* storage may be unavailable for local files */ }
    return "en";
  }

  function callout(c) {
    return '<div class="callout' + (c.warm ? " warm" : "") + '"><div class="callout-title">' + rich(c.title) +
      "</div><p>" + rich(c.html) + "</p></div>";
  }

  function countryColumn(d, dest, index) {
    var h = [];
    h.push('<article class="col country-col theme-' + dest.theme + '" data-country="' + dest.theme + '" aria-labelledby="col-' + dest.theme + '">');
    h.push('<header class="col-head"><span class="col-tag">' + rich(dest.tag) + "</span><h3 id=\"col-" + dest.theme + '\">' + rich(dest.title) + "</h3></header>");
    h.push('<div class="col-body">');
    h.push('<p class="col-intro">' + rich(dest.intro_html) + "</p>");
    dest.topics.forEach(function (t) {
      h.push('<section class="topic"><h4 class="topic-title"><span class="topic-num">' + rich(t.num) + "</span><span>" + rich(t.title) + "</span></h4><ul>");
      t.items.forEach(function (it) { h.push("<li>" + rich(it) + "</li>"); });
      h.push("</ul></section>");
    });
    if (dest.mini_cards && dest.mini_cards.length) {
      h.push('<section class="nuances"><div class="section-eyebrow">' + rich(dest.nuances_eyebrow) + "</div>");
      h.push("<h4 class=\"nuances-title\">" + rich(dest.nuances_title) + "</h4>");
      h.push('<p class="nuances-lead">' + rich(dest.nuances_lead) + "</p>");
      dest.mini_cards.forEach(function (m) {
        h.push('<div class="mini-card"><h5>' + rich(m.title) + "</h5><p>" + rich(m.html) + "</p></div>");
      });
      h.push("</section>");
    }
    dest.callouts.forEach(function (c) { h.push(callout(c)); });
    h.push("</div></article>");
    return h.join("");
  }

  function questionsColumn(d, ui) {
    var h = [];
    h.push('<article class="col questions-col" id="questions" aria-labelledby="col-questions">');
    h.push('<header class="col-head"><span class="col-tag">' + rich(d.quiz_eyebrow) + '</span><h3 id="col-questions">' + esc(ui.questions) + "</h3>");
    h.push('<div class="col-head-sub">' + rich(d.quiz_title) + "</div></header>");
    h.push('<div class="col-body">');
    h.push('<p class="quiz-intro">' + rich(d.quiz_intro_html) + "</p>");
    d.quiz_questions.forEach(function (q, qi) {
      var ans = d.answers[qi];
      h.push('<section class="quiz-q" data-q="' + qi + '">');
      h.push('<div class="quiz-q-head"><span class="quiz-q-num">' + rich(q.num_label) + '</span><span class="quiz-q-tag">' + rich(q.tag) + "</span></div>");
      h.push('<div class="quiz-q-stem" id="stem-' + qi + '">' + rich(q.stem) + "</div>");
      h.push('<div class="quiz-options" role="radiogroup" aria-labelledby="stem-' + qi + '">');
      q.options.forEach(function (opt) {
        var letter = opt[0];
        var id = "q" + qi + "-" + letter;
        var cls = "quiz-opt";
        if (picks[qi] === letter) cls += " picked";
        if (checked) {
          if (letter === ans.letter) cls += " is-correct";
          else if (picks[qi] === letter) cls += " is-wrong";
        }
        h.push('<label class="' + cls + '" for="' + id + '"><input type="radio" name="q' + qi + '" id="' + id + '" value="' + esc(letter) + '"' +
          (picks[qi] === letter ? " checked" : "") + '><span class="opt-letter">' + esc(letter) + '</span><span class="opt-text">' + rich(opt[1]) + "</span></label>");
      });
      h.push("</div>");
      if (checked) {
        var ok = picks[qi] === ans.letter;
        h.push('<div class="quiz-result ' + (ok ? "ok" : "bad") + '">' + esc(picks[qi] ? (ok ? ui.correct : ui.incorrect) : ui.incorrect) +
          " · " + esc(ui.correct_answer) + ": <strong>" + esc(ans.letter) + "</strong></div>");
      }
      h.push("</section>");
    });

    var total = d.quiz_questions.length;
    var answered = Object.keys(picks).length;
    h.push('<div class="quiz-actions">');
    h.push('<button type="button" class="btn primary" id="btn-check">' + esc(ui.check) + "</button>");
    h.push('<button type="button" class="btn" id="btn-reset">' + esc(ui.reset) + "</button>");
    h.push("</div>");
    h.push('<div class="quiz-score" id="quiz-score" role="status">');
    if (checked) {
      var score = 0;
      d.answers.forEach(function (a, i) { if (picks[i] === a.letter) score++; });
      h.push(esc(fmt(ui.score, { n: score, total: total })));
    } else {
      h.push(esc(fmt(ui.unanswered, { n: answered, total: total })));
    }
    h.push("</div>");

    h.push('<details class="answer-key" id="answer-key"' + (keyOpen ? " open" : "") + "><summary>" + esc(keyOpen ? ui.hide_key : ui.show_key) + "</summary>");
    h.push('<div class="answer-key-body"><div class="section-eyebrow">' + rich(d.ans_eyebrow) + "</div><h4>" + rich(d.ans_title) + "</h4>");
    h.push('<p class="ans-lead">' + rich(d.ans_lead) + "</p>");
    d.answers.forEach(function (a) {
      h.push('<div class="answer-item"><div class="ans-badge"><span>' + rich(a.badge) + '</span><strong>' + esc(a.letter) + "</strong></div>");
      h.push('<div class="ans-body"><div class="ans-title">' + rich(a.title) + "</div><p>" + rich(a.html) + "</p></div></div>");
    });
    h.push("</div></details>");
    h.push("</div></article>");
    return h.join("");
  }

  function render() {
    var d = BOOKLET[current];
    var ui = UI[current];
    var html = document.documentElement;
    html.lang = HTML_LANG[current];
    html.dir = RTL[current] ? "rtl" : "ltr";
    document.body.setAttribute("data-lang", current);
    document.title = d.doc_title;

    document.querySelectorAll("[data-ui]").forEach(function (el) {
      el.textContent = ui[el.getAttribute("data-ui")];
    });
    $("lang-select").value = current;

    $("brand-title").textContent = d.cover_title;
    $("brand-sub").textContent = d.cover_kicker;
    $("hero-kicker").textContent = d.cover_kicker + " · " + d.cover_edition;
    $("hero-title").textContent = d.cover_title;
    $("hero-sub").textContent = d.cover_subtitle;
    $("hero-pills").innerHTML = d.cover_regions.map(function (r, i) {
      return '<a class="pill theme-' + ["us", "ca", "au", "eu"][i] + '" href="#col-' + ["us", "ca", "au", "eu"][i] + '"><span class="pill-code">' +
        rich(r.code) + '</span><span class="pill-name">' + rich(r.name) + "</span></a>";
    }).join("");
    $("about-summary").textContent = d.intro_title;
    $("intro-lead").innerHTML = rich(d.intro_lead);
    $("principles").innerHTML = d.principles.map(function (p) {
      return '<div class="principle"><h4>' + rich(p.title) + "</h4><p>" + rich(p.text) + "</p></div>";
    }).join("");
    $("toc-callout").innerHTML = '<div class="callout-title">' + rich(d.toc_callout_title) + "</div><p>" + rich(d.toc_callout_html) + "</p>";

    $("board-title").textContent = ui.board_title;
    $("board-hint").textContent = ui.board_hint;

    // Layout: country column, questions column (2nd column), then the other country columns.
    var dests = d.destinations;
    var cols = [countryColumn(d, dests[0], 0), questionsColumn(d, ui)];
    for (var i = 1; i < dests.length; i++) cols.push(countryColumn(d, dests[i], i));
    $("board").innerHTML = cols.join("");

    $("compare-eyebrow").textContent = d.compare_eyebrow;
    $("compare-title").textContent = d.compare_title;
    $("compare-lead").innerHTML = rich(d.compare_lead);
    var t = "<thead><tr>" + d.compare_headers.map(function (x) { return "<th>" + rich(x) + "</th>"; }).join("") + "</tr></thead><tbody>";
    t += d.compare_rows.map(function (row) {
      return "<tr>" + row.map(function (c, ci) { return ci === 0 ? "<th scope=\"row\">" + rich(c) + "</th>" : "<td>" + rich(c) + "</td>"; }).join("") + "</tr>";
    }).join("");
    $("compare-table").innerHTML = t + "</tbody>";
    $("compare-callout").innerHTML = '<div class="callout-title">' + rich(d.compare_callout_title) + "</div><p>" + rich(d.compare_callout_html) + "</p>";

    $("downloads-title").textContent = ui.downloads_title;
    $("downloads-lead").textContent = ui.downloads_lead;
    $("download-list").innerHTML = PDFS.map(function (p) {
      var label = p[0] === "all" ? ui.pdf_all : ui["pdf_" + p[0]] + " (" + UI[p[0]].native + ")";
      if (p[0] !== "all" && UI[p[0]].native === ui["pdf_" + p[0]]) label = ui["pdf_" + p[0]];
      return '<li><a href="' + p[1] + '" download><span class="dl-icon" aria-hidden="true">PDF</span><span>' + esc(label) + "</span></a></li>";
    }).join("");
    $("source-note").innerHTML = esc(ui.source_note).replace("source/", '<a href="source/newcomer-adaptation-booklet.html">source/</a>');

    $("closing-title").textContent = d.closing_title;
    $("closing-text").innerHTML = rich(d.closing_text);
    $("footer-text").textContent = d.doc_title;

    wireQuiz();
  }

  function wireQuiz() {
    var ui = UI[current];
    document.querySelectorAll(".questions-col input[type=radio]").forEach(function (input) {
      input.addEventListener("change", function () {
        var qi = parseInt(input.name.slice(1), 10);
        picks[qi] = input.value;
        if (checked) { checked = false; }
        refreshQuestions(false);
      });
    });
    $("btn-check").addEventListener("click", function () {
      checked = true;
      keyOpen = true;
      refreshQuestions(true);
    });
    $("btn-reset").addEventListener("click", function () {
      picks = {}; checked = false; keyOpen = false;
      refreshQuestions(true);
    });
    var key = $("answer-key");
    key.addEventListener("toggle", function () {
      keyOpen = key.open;
      key.querySelector("summary").textContent = keyOpen ? ui.hide_key : ui.show_key;
    });
  }

  function refreshQuestions(keepScroll) {
    var board = $("board");
    var old = board.querySelector(".questions-col .col-body");
    var top = old ? old.scrollTop : 0;
    var pageY = window.scrollY;
    var tmp = document.createElement("div");
    tmp.innerHTML = questionsColumn(BOOKLET[current], UI[current]);
    var col = board.querySelector(".questions-col");
    board.replaceChild(tmp.firstChild, col);
    wireQuiz();
    var body = board.querySelector(".questions-col .col-body");
    if (body && keepScroll) body.scrollTop = top;
    window.scrollTo(0, pageY);
  }

  function setLang(lang, updateUrl) {
    if (LANGS.indexOf(lang) < 0) lang = "en";
    current = lang;
    try { localStorage.setItem("batonr-lang", lang); } catch (e) {}
    if (updateUrl && history.replaceState) {
      try { history.replaceState(null, "", location.pathname + "?lang=" + lang); } catch (e) {}
    }
    render();
  }

  document.addEventListener("DOMContentLoaded", function () {
    $("lang-select").addEventListener("change", function (e) { setLang(e.target.value, true); });
    setLang(readLang(), false);
  });

  // Expose for testing.
  window.batonrSetLang = function (l) { setLang(l, false); };
})();
