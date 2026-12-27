# batonr — Welcome Home: A Newcomer's Guide

A static website version of the *Welcome Home — A Newcomer's Guide to Everyday Culture & Etiquette* booklet, for newcomers to the **United States**, **Canada**, **Australia** and the **European Union**.

The site is plain HTML, CSS and JavaScript. It needs no server or build step: open `index.html` directly in a browser, or publish the folder with GitHub Pages.

## What the page shows

- **Language dropdown** (top right, or top left in right-to-left languages). It switches the whole page between **English, हिन्दी Hindi, বাংলা Bengali, తెలుగు Telugu, دری Dari, العربية Arabic and اردو Urdu**. The choice is kept in the URL (`?lang=hi`, `?lang=ur`, …), so a link can open a specific language.
- **Columns**, in reading order:
  1. United States
  2. **Questions**
  3. Canada
  4. Australia
  5. European Union

  Each country column has that chapter's introduction and its five sections: Local Customs, Cultural Traditions, Manners, Standing in Line (Queuing), and Courtesy Towards Others, followed by the regional-variation note and quick tip. The EU column also includes the "Navigating Key Differences Across Europe" regional notes (Northern & Central Europe, Southern & Mediterranean Europe, Ireland and neighboring UK context, Western & Central-Eastern Europe).
- **Questions column**: the 10 multiple-choice quiz questions, each with five options (A–E). Readers can pick answers and press "Check my answers" to see their score, and can open the answer key with explanations.
- Below the columns: the at-a-glance comparison table, PDF download links for every booklet, and the closing message.
- **Dari, Arabic and Urdu** are laid out right-to-left.
- Quoted English phrases that the translations intentionally kept in English (for example "How are you?", "sorry", "BYO") are unchanged.

On screens narrower than about 1500 px the columns wrap onto more rows; on phones they stack.

## Files

| Path | Contents |
| --- | --- |
| `index.html` | The page |
| `css/styles.css` | Layout and styling |
| `css/fonts.css` | `@font-face` rules for the bundled fonts |
| `js/app.js` | Builds the columns and quiz, and handles the language dropdown and quiz checking |
| `data/content.js` | Booklet text for all 7 languages, extracted from the booklet sources |
| `data/ui.js` | Website interface labels (buttons, menus, download names) in all 7 languages |
| `fonts/` | Noto fonts subset to the characters used here: Noto Sans/Serif, Devanagari, Bengali, Telugu, Naskh Arabic, Sans Arabic, Nastaliq Urdu. License: `fonts/OFL.txt` (SIL Open Font License 1.1) |
| `files/` | Booklet PDFs: English, Hindi, Bengali, Telugu, Dari, Arabic, Urdu, and all 6 translations combined |
| `source/` | Original booklet sources: English HTML and generator, plus `source/translations/` with the translated HTML, the language data modules (`lang_*.py`) and `render_booklet.py` |
| `tools/extract_content.py` | Regenerates `data/content.js` from `/workspace/newcomer-booklet` sources |
| `tools/verify.mjs` | Headless-Chrome checks used to verify the page |
| `screenshots/` | Screenshots from verification |

## Publishing with GitHub Pages

Push the contents of this folder to the repository, then turn on Pages for the branch root. `index.html` is served automatically.
