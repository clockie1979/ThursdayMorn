import json
from html import escape as html_escape
from pathlib import Path
from typing import Any, Dict

from tv_show_logging import configure_logging, dependency_operation


# This template is the browser app; main() injects validated config.json values
# before writing the standalone HTML file.
HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f1ea">
  <title>__PAGE_TITLE__</title>
  <style>
    :root {
      color-scheme: light;
      font-family: "Segoe UI", Arial, sans-serif;
      background: #f5f1ea;
      color: #28221f;
      font-synthesis: none;
      text-rendering: optimizeLegibility;
    }

    * { box-sizing: border-box; }

    body {
      position: relative;
      isolation: isolate;
      min-width: 0;
      min-height: 100vh;
      margin: 0;
      background:
        radial-gradient(ellipse at 86% 0, #ead7c5 0, transparent 34rem),
        linear-gradient(180deg, #f8f5ef 0%, #f1ece4 100%);
    }

    .bar-backdrop {
      position: fixed;
      inset: 0;
      z-index: -1;
      overflow: hidden;
      opacity: 0.55;
      pointer-events: none;
    }

    .bar-backdrop svg {
      display: block;
      width: 100%;
      height: 100%;
    }

    a { color: inherit; }

    .page {
      width: min(1180px, calc(100% - 48px));
      margin: 0 auto;
    }

    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      min-height: 76px;
      border-bottom: 1px solid #ddd2c5;
      background: rgb(255 253 250 / 92%);
    }

    /* Interactive links and controls keep minimum touch-target dimensions. */
    .brand {
      display: inline-flex;
      min-width: 24px;
      min-height: 44px;
      align-items: center;
      color: #783f27;
      font-size: 0.9rem;
      font-weight: 750;
      letter-spacing: 0.15em;
      text-decoration: none;
      text-transform: uppercase;
    }

    .source {
      color: #655b51;
      font-size: 0.85rem;
    }

    .source a {
      display: inline-flex;
      min-width: 24px;
      min-height: 24px;
      align-items: center;
      text-underline-offset: 3px;
    }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      clip-path: inset(50%);
    }

    main { padding: 42px 0 80px; }

    .intro {
      max-width: none;
      padding: clamp(24px, 5vw, 52px);
      border: 1px solid #e4d8ca;
      border-radius: 22px;
      background: linear-gradient(
        135deg,
        rgb(255 253 250 / 92%) 0%,
        rgb(248 241 231 / 92%) 100%
      );
      box-shadow: 0 16px 42px rgb(75 52 33 / 8%);
    }

    .eyebrow {
      color: #8b512e;
      font-size: 0.75rem;
      font-weight: 750;
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }

    h1 {
      margin: 13px 0 12px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.6rem, 7vw, 4.7rem);
      font-weight: 600;
      letter-spacing: -0.045em;
      line-height: 1.04;
    }

    h1 span { color: #9a512e; }

    .lede {
      max-width: 540px;
      margin: 0;
      color: #5d544b;
      font-size: 1.05rem;
      line-height: 1.65;
    }

    .source-note {
      max-width: 70ch;
      margin: 12px 0 0;
      color: #51483f;
      font-size: 0.88rem;
      line-height: 1.5;
    }

    form {
      display: flex;
      gap: 10px;
      max-width: 700px;
      margin-top: 25px;
    }

    input, button { font: inherit; }

    input {
      min-width: 0;
      flex: 1;
      min-height: 52px;
      padding: 12px 16px;
      border: 1px solid #b6a99b;
      border-radius: 12px;
      outline: none;
      background: #fff;
      color: #28221f;
      box-shadow: inset 0 1px 2px rgb(40 34 31 / 5%);
    }

    /* Keyboard focus and invalid input stay visible against the light form surface. */
    input:focus { border-color: #8b512e; }
    input[aria-invalid="true"] {
      border-color: #a32118;
      background: #fff8f7;
    }

    /* Use the same high-contrast red for form, API, and stored-search failures. */
    .field-error, .inline-error {
      color: #a32118;
      font-weight: 650;
    }

    .field-error { margin: 8px 0 0; }
    .field-error[hidden] { display: none; }
    .inline-error { margin: 6px 0 0; }

    button {
      border: 0;
      border-radius: 12px;
      background: #783f27;
      color: #fff;
      cursor: pointer;
      font-weight: 750;
      transition: background-color 140ms ease, transform 140ms ease;
    }

    .search-button { min-height: 52px; padding: 0 24px; }
    button:hover { background: #5f301d; }
    button:focus-visible, a:focus-visible, input:focus-visible {
      outline: 3px solid #075b82;
      outline-offset: 3px;
    }

    #status {
      min-height: 1.5em;
      margin: 13px 0 0;
      color: #51483f;
      font-size: 0.9rem;
    }

    #status[data-kind="error"] { color: #a32118; }

    .last-search {
      margin: 11px 0 0;
      color: #655b51;
      font-size: 0.84rem;
    }

    .last-search strong { color: #783f27; }

    #last-search-note {
      margin-left: 5px;
      font-size: 0.76rem;
    }

    #last-search-note[data-kind="error"] { color: #a32118; }

    .recent-section {
      margin-top: 22px;
      padding: 20px;
      border: 1px solid #e4dacf;
      border-radius: 16px;
      background: rgb(255 253 250 / 93%);
      box-shadow: 0 8px 24px rgb(75 52 33 / 5%);
    }

    .recent-heading {
      margin: 0 0 10px;
      color: #5f554c;
      font-size: 0.75rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }

    .recent-list {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }

    .recent-button {
      min-height: 44px;
      padding: 9px 14px;
      border: 1px solid #ddd1c4;
      border-radius: 999px;
      background: #f7f2eb;
      color: #342b25;
      font-size: 0.84rem;
      font-weight: 600;
    }

    .recent-button:hover {
      border-color: #9a6748;
      background: #fff;
    }

    .recent-empty {
      margin: 0;
      color: #655b51;
      font-size: 0.84rem;
    }

    #results { margin-top: 28px; }

    .show-card {
      overflow: hidden;
      border: 1px solid #e1d7cc;
      border-radius: 20px;
      background: rgb(255 253 250 / 95%);
      box-shadow: 0 18px 48px rgb(75 52 33 / 9%);
    }

    .show-overview {
      display: grid;
      grid-template-columns: minmax(170px, 250px) minmax(0, 1fr);
      gap: clamp(22px, 4vw, 40px);
      padding: clamp(20px, 3vw, 34px);
    }

    .poster {
      width: 100%;
      aspect-ratio: 2 / 3;
      border-radius: 14px;
      background: #eee5da;
      object-fit: cover;
    }

    .poster-placeholder {
      display: grid;
      min-height: 280px;
      place-items: center;
      border-radius: 10px;
      background: #eee5da;
      color: #8b512e;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 2rem;
    }

    .show-copy { align-self: start; }

    .show-title {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      color: #302720;
      font-size: clamp(2.2rem, 5vw, 3.8rem);
      font-weight: 650;
      letter-spacing: -0.035em;
      line-height: 1.05;
    }

    .show-meta {
      margin: 12px 0 0;
      color: #655b51;
    }

    .facts {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
      margin: 22px 0;
    }

    .fact {
      min-height: 84px;
      padding: 15px;
      border: 1px solid #ebe2d8;
      border-radius: 13px;
      background: #faf7f2;
    }

    .fact-label {
      display: block;
      margin-bottom: 7px;
      color: #685d53;
      font-size: 0.75rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }

    .fact-value {
      color: #302720;
      font-weight: 700;
    }

    .fact-value a {
      display: inline-flex;
      min-width: 24px;
      min-height: 24px;
      align-items: center;
      color: #783f27;
      text-underline-offset: 3px;
    }

    .rating { color: #80530d; }
    .rating-low { color: #a32118; }
    .rating-high { color: #167342; }
    .rating-icon {
      display: inline-block;
      width: 1em;
      height: 1em;
      margin-right: 0.35em;
      vertical-align: -0.15em;
      fill: currentColor;
    }

    .summary {
      max-width: 680px;
      color: #51483f;
      line-height: 1.7;
    }

    .show-link {
      display: inline-flex;
      min-width: 24px;
      min-height: 24px;
      align-items: center;
      margin-top: 8px;
      color: #783f27;
      font-size: 0.92rem;
      text-underline-offset: 4px;
    }

    .cast-section, .suggestions-section {
      padding: 26px 34px 32px;
      border-top: 1px solid #e8dfd5;
    }

    .section-heading {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      margin: 0 0 16px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 1.8rem;
      font-weight: 500;
    }

    .section-note {
      color: #655b51;
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 0.8rem;
    }

    .cast-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
      gap: 16px;
    }

    .cast-card {
      overflow: hidden;
      border: 1px solid #e5dbd1;
      border-radius: 14px;
      background: rgb(255 255 255 / 94%);
      box-shadow: 0 5px 16px rgb(75 52 33 / 5%);
    }

    .cast-photo {
      display: block;
      width: 100%;
      aspect-ratio: 4 / 3;
      background: #eee5da;
      object-fit: cover;
      object-position: center 30%;
    }

    .cast-placeholder {
      display: grid;
      aspect-ratio: 4 / 3;
      place-items: center;
      background: #eee5da;
      color: #8b512e;
      font-size: 2rem;
    }

    .cast-copy { padding: 14px; }

    .cast-person-heading {
      margin: 0;
      font-size: 1rem;
      line-height: 1.35;
    }

    .cast-name {
      display: inline-flex;
      min-width: 24px;
      min-height: 24px;
      align-items: center;
      color: #302720;
      font-weight: 750;
      line-height: 1.35;
      text-decoration-color: #9a6748;
      text-underline-offset: 3px;
    }

    .character {
      margin: 5px 0 0;
      color: #62584f;
      font-size: 0.88rem;
      line-height: 1.4;
    }

    .credits {
      margin-top: 14px;
      padding-top: 11px;
      border-top: 1px solid #e8dfd5;
    }

    .credits-toggle {
      display: inline-flex;
      min-height: 44px;
      align-items: center;
      color: #783f27;
      cursor: pointer;
      font-size: 0.86rem;
      font-weight: 700;
    }

    .credits-note, .credit-message {
      color: #62584f;
      font-size: 0.78rem;
      line-height: 1.45;
    }

    .credits-note { margin: 8px 0 12px; }

    .credit-group { margin-top: 11px; }

    .credit-heading {
      margin: 0 0 5px;
      color: #8b512e;
      font-size: 0.78rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    .credits-list {
      display: grid;
      gap: 8px;
      margin: 0;
      padding: 0;
      list-style: none;
    }

    .credits-list a {
      display: inline-flex;
      min-width: 24px;
      min-height: 24px;
      align-items: center;
      color: #075b82;
      font-size: 0.88rem;
      text-decoration-color: #527b8c;
      text-underline-offset: 2px;
    }

    .credit-meta {
      display: block;
      margin-top: 2px;
      color: #62584f;
      font-size: 0.78rem;
      line-height: 1.4;
    }

    .credit-message { margin: 6px 0 0; }
    .suggestions-note {
      margin: -4px 0 14px;
      color: #62584f;
      font-size: 0.84rem;
    }

    .search-results {
      display: grid;
      gap: 10px;
      max-width: 780px;
    }

    .result-choice {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      min-height: 60px;
      padding: 16px 18px;
      border: 1px solid #e5dbd1;
      border-radius: 13px;
      background: #fffdfa;
      color: #302720;
      text-align: left;
    }

    .result-choice:hover {
      border-color: #9a6748;
      background: #f8f1e7;
    }

    .result-choice span:last-child {
      color: #62584f;
      font-size: 0.85rem;
    }

    @media (max-width: 640px) {
      .page { width: min(100% - 28px, 600px); }
      header {
        align-items: flex-start;
        flex-direction: column;
        justify-content: center;
        gap: 8px;
        padding: 16px 0;
      }
      .source { line-height: 1.5; }
      main { padding: 28px 0 56px; }
      .intro { padding: 24px; border-radius: 18px; }
      form { flex-direction: column; }
      .search-button { width: 100%; }
      .recent-section { padding: 16px; }
      .show-overview { grid-template-columns: 1fr; gap: 20px; padding: 20px; }
      .poster { width: min(100%, 220px); justify-self: center; }
      .cast-section, .suggestions-section { padding: 22px 20px 26px; }
      .cast-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .section-heading { align-items: flex-start; flex-wrap: wrap; font-size: 1.55rem; }
      .result-choice { align-items: flex-start; }
    }

    @media (max-width: 380px) {
      .page { width: calc(100% - 24px); }
      .intro { padding: 20px; }
      .facts, .cast-grid { grid-template-columns: 1fr; }
      .show-overview { padding: 16px; }
      .cast-section, .suggestions-section { padding-right: 16px; padding-left: 16px; }
    }

    @media (prefers-reduced-motion: no-preference) {
      .show-card { animation: rise-in 350ms ease-out both; }
      @keyframes rise-in {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
      }
    }

    @media (prefers-reduced-motion: reduce) {
      button { transition: none; }
    }

    @media print {
      .bar-backdrop { display: none; }
    }
  </style>
</head>
<body>
  <!-- The inline SVG is decorative so the app does not depend on image hosting. -->
  <div class="bar-backdrop" aria-hidden="true">
    <svg viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" focusable="false">
      <defs>
        <linearGradient id="bar-wall" x2="0" y2="1">
          <stop offset="0" stop-color="#6c4935"/>
          <stop offset="1" stop-color="#35251e"/>
        </linearGradient>
        <linearGradient id="bar-counter" x2="0" y2="1">
          <stop offset="0" stop-color="#9a6037"/>
          <stop offset="0.14" stop-color="#57301e"/>
          <stop offset="1" stop-color="#2c1d18"/>
        </linearGradient>
        <radialGradient id="bar-lamp">
          <stop offset="0" stop-color="#ffdf9a" stop-opacity="0.75"/>
          <stop offset="1" stop-color="#ffdf9a" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1600" height="1000" fill="url(#bar-wall)"/>
      <path d="M0 0h1600v110H0z" fill="#2c201b" opacity="0.55"/>
      <g fill="none" stroke="#c49563" stroke-opacity="0.28" stroke-width="8">
        <path d="M70 110v540M1530 110v540M70 640h1460"/>
        <path d="M110 150h1380M110 600h1380"/>
      </g>
      <rect x="190" y="150" width="1220" height="450" rx="18" fill="#281e1a" opacity="0.78" stroke="#bd8957" stroke-width="12"/>
      <rect x="225" y="185" width="1150" height="380" rx="8" fill="#49352a"/>
      <path d="M250 370h1100M250 500h1100" stroke="#d0a16c" stroke-width="18"/>
      <path d="M250 381h1100M250 511h1100" stroke="#241a16" stroke-width="8"/>
      <g fill="#3c2921" stroke="#d0a16c" stroke-width="4">
        <path d="M300 268h40v40l13 17v34h-66v-34l13-17z"/>
        <path d="M380 235h46v48l14 18v58h-74v-58l14-18z"/>
        <path d="M490 278h40v34l12 16v39h-64v-39l12-16z"/>
        <path d="M585 228h48v52l15 19v65h-78v-65l15-19z"/>
        <path d="M695 266h42v40l13 17v41h-68v-41l13-17z"/>
        <path d="M805 236h48v48l15 19v61h-78v-61l15-19z"/>
        <path d="M920 273h40v36l12 16v39h-64v-39l12-16z"/>
        <path d="M1015 230h48v50l15 19v65h-78v-65l15-19z"/>
        <path d="M1130 270h42v38l13 17v39h-68v-39l13-17z"/>
        <path d="M1230 238h48v46l15 19v61h-78v-61l15-19z"/>
      </g>
      <g fill="#c58a4c" opacity="0.78">
        <rect x="290" y="330" width="62" height="16" rx="4"/>
        <rect x="375" y="315" width="76" height="19" rx="4"/>
        <rect x="486" y="330" width="64" height="16" rx="4"/>
        <rect x="580" y="320" width="82" height="18" rx="4"/>
        <rect x="690" y="329" width="68" height="16" rx="4"/>
        <rect x="800" y="316" width="82" height="18" rx="4"/>
        <rect x="915" y="330" width="64" height="16" rx="4"/>
        <rect x="1010" y="318" width="82" height="18" rx="4"/>
        <rect x="1125" y="330" width="68" height="16" rx="4"/>
        <rect x="1225" y="315" width="82" height="18" rx="4"/>
      </g>
      <g fill="url(#bar-lamp)">
        <ellipse cx="330" cy="170" rx="150" ry="210"/>
        <ellipse cx="800" cy="170" rx="190" ry="230"/>
        <ellipse cx="1270" cy="170" rx="150" ry="210"/>
      </g>
      <g stroke="#d7ad76" stroke-width="8" fill="#e1b979">
        <path d="M330 0v92M800 0v72M1270 0v92" fill="none"/>
        <path d="M276 92h108l-18 44h-72zM742 72h116l-20 48h-76zM1216 92h108l-18 44h-72z"/>
      </g>
      <path d="M0 685h1600v315H0z" fill="url(#bar-counter)"/>
      <path d="M0 681h1600v26H0z" fill="#c18a51"/>
      <path d="M0 711h1600v18H0z" fill="#3a241a"/>
      <g fill="none" stroke="#c08a53" stroke-opacity="0.62" stroke-width="10">
        <path d="M85 775h330v180H85zM635 775h330v180H635zM1185 775h330v180h-330z"/>
        <path d="M470 745v255M1130 745v255"/>
      </g>
      <g fill="#2b1d18" opacity="0.8">
        <path d="M235 780h150l-20 28H255zM725 780h150l-20 28H745zM1215 780h150l-20 28h-110z"/>
        <path d="M260 808h18v160h-18zM342 808h18v160h-18zM750 808h18v160h-18zM832 808h18v160h-18zM1240 808h18v160h-18zM1322 808h18v160h-18z"/>
      </g>
    </svg>
  </div>
  <div class="page">
    <header>
      <a class="brand" href="https://www.tvmaze.com/" target="_blank" rel="noopener noreferrer">TV Show Finder</a>
      <div class="source">
        Show data by <a href="https://www.tvmaze.com/" target="_blank" rel="noopener noreferrer">TVmaze</a>
        · UK broadcasters and films by
        <a href="https://www.wikidata.org/" target="_blank" rel="noopener noreferrer">Wikidata</a>
      </div>
    </header>

    <main>
      <section class="intro" aria-labelledby="page-title">
        <div class="eyebrow">Search the TVmaze catalogue</div>
        <h1 id="page-title">A seat at <span>the bar.</span></h1>
        <p class="lede">Look up a show for its original broadcast details, audience rating, and cast profiles.</p>
        <p class="source-note">
          Show details, ratings, schedules, and cast come from TVmaze. UK channels
          and film credits come from Wikidata; ambiguous person matches are not shown.
        </p>
        <form id="search-form" novalidate>
          <label class="sr-only" for="search-input">Search for a TV show</label>
          <input id="search-input" name="query" type="search" value="__DEFAULT_SHOW__"
            autocomplete="off" required aria-describedby="search-error">
          <button class="search-button" type="submit">Search</button>
        </form>
        <p id="search-error" class="field-error" role="alert" hidden></p>
        <p class="last-search">
          Last searched criteria: <strong id="last-search-value">__DEFAULT_SHOW__</strong>
          <span id="last-search-note" role="status" aria-live="polite"></span>
        </p>
        <p id="status" role="status" aria-live="polite">Searching for __DEFAULT_SHOW__…</p>
      </section>

      <section class="recent-section" aria-labelledby="recent-heading">
        <h2 class="recent-heading" id="recent-heading">Recent searches</h2>
        <div class="recent-list" id="recent-searches" aria-live="polite"></div>
      </section>

      <section id="results" aria-live="polite" aria-label="Show details"></section>
    </main>
  </div>

  <script>
    // The generator embeds validated config.json here so this page works as one HTML file.
    const APP_CONFIG = __APP_CONFIG_JSON__;
    const form = document.querySelector("#search-form");
    const input = document.querySelector("#search-input");
    const statusLine = document.querySelector("#status");
    const searchError = document.querySelector("#search-error");
    const resultsArea = document.querySelector("#results");
    const lastSearchValue = document.querySelector("#last-search-value");
    const lastSearchNote = document.querySelector("#last-search-note");
    const recentSearches = document.querySelector("#recent-searches");
    let searchHistory = [];
    let activeRequest;

    function setStatus(message, kind = "") {
      statusLine.textContent = message;
      statusLine.dataset.kind = kind;
    }

    // Keep visual errors, screen-reader announcements, and input validity aligned.
    function setSearchError(message, invalid = false, focus = false) {
      searchError.textContent = message;
      searchError.hidden = !message;
      if (invalid) {
        input.setAttribute("aria-invalid", "true");
      } else {
        input.removeAttribute("aria-invalid");
      }
      if (focus) input.focus();
    }

    function clearSearchError() {
      setSearchError("");
    }

    function createInlineError(field, message, tag = "p") {
      const error = createElement(tag, "inline-error", `${field}: ${message}`);
      error.setAttribute("role", "alert");
      return error;
    }

    function setStorageMessage(message, isError = false) {
      lastSearchNote.textContent = message;
      lastSearchNote.dataset.kind = isError ? "error" : "";
      lastSearchNote.setAttribute("role", isError ? "alert" : "status");
      lastSearchNote.setAttribute("aria-live", isError ? "assertive" : "polite");
    }

    // Restore only valid saved queries; localStorage can be disabled or corrupted.
    function restoreSearchHistory() {
      try {
        const storedHistory = localStorage.getItem(APP_CONFIG.storage.search_history_key);
        if (storedHistory) {
          const parsedHistory = JSON.parse(storedHistory);
          if (!Array.isArray(parsedHistory)) {
            throw new Error("Saved search history is not a list.");
          }
          return parsedHistory
            .filter((query) => typeof query === "string" && query.trim())
            .slice(0, APP_CONFIG.limits.search_history);
        }
        const previousSearch = localStorage.getItem(APP_CONFIG.storage.last_search_key)?.trim();
        return previousSearch ? [previousSearch] : [];
      } catch (error) {
        setStorageMessage(`Recent search history is unavailable: ${error.message}`, true);
        return [];
      }
    }

    function restoreLastSearch() {
      return searchHistory[0] || APP_CONFIG.app.default_show;
    }

    function renderRecentSearches() {
      recentSearches.replaceChildren();
      if (!searchHistory.length) {
        recentSearches.append(createElement("p", "recent-empty", "No previous searches yet."));
        return;
      }

      for (const query of searchHistory) {
        const button = createElement("button", "recent-button", query);
        button.type = "button";
        button.addEventListener("click", () => {
          input.value = query;
          searchShows(query);
        });
        recentSearches.append(button);
      }
    }

    function rememberSearch(query) {
      lastSearchValue.textContent = query;
      setStorageMessage("");
      const normalizedQuery = query.toLocaleLowerCase();
      searchHistory = [
        query,
        ...searchHistory.filter(
          (previousQuery) => previousQuery.toLocaleLowerCase() !== normalizedQuery
        ),
      ].slice(0, APP_CONFIG.limits.search_history);
      renderRecentSearches();
      try {
        localStorage.setItem(APP_CONFIG.storage.search_history_key, JSON.stringify(searchHistory));
        localStorage.setItem(APP_CONFIG.storage.last_search_key, query);
      } catch (error) {
        setStorageMessage(`Recent searches could not be saved: ${error.message}`, true);
      }
    }

    function createElement(tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      if (text !== undefined) element.textContent = text;
      return element;
    }

    // Validate provider URLs before creating links; untrusted API strings stay text otherwise.
    function safeHttpsUrl(value, hostname, allowedPath = "") {
      if (!value) return "";
      try {
        const url = new URL(value);
        if (url.protocol === "https:" && url.hostname === hostname &&
            (!allowedPath || url.pathname.startsWith(allowedPath))) {
          return url.href;
        }
      } catch {
        return "";
      }
      return "";
    }

    function tvmazeUrl(value, allowedPath) {
      return safeHttpsUrl(value, "www.tvmaze.com", allowedPath);
    }

    function imageUrl(value) {
      return safeHttpsUrl(value, "static.tvmaze.com");
    }

    function createExternalLink(url, text, className = "") {
      const link = createElement("a", className, text);
      link.href = url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      return link;
    }

    function plainText(html) {
      if (!html) return "";
      return new DOMParser().parseFromString(html, "text/html").body.textContent.trim();
    }

    function formatTime(time) {
      const match = /^(\d{1,2}):(\d{2})$/.exec(time || "");
      if (!match) return time || "Time not listed";
      const hour = Number(match[1]);
      const minute = match[2];
      return `${hour % 12 || 12}:${minute} ${hour >= 12 ? "PM" : "AM"}`;
    }

    function formatSchedule(show) {
      const days = show.schedule?.days || [];
      const time = show.schedule?.time;
      if (!days.length || !time) return "No regular broadcast time listed";
      const timezone = show.network?.country?.timezone ||
        show.webChannel?.country?.timezone;
      return `${days.join(", ")} at ${formatTime(time)}${timezone ? ` (${timezone})` : ""}`;
    }

    function addFact(container, label, value, extraClass = "") {
      const fact = createElement("div", "fact");
      fact.append(createElement("span", "fact-label", label));
      const valueElement = createElement("span", `fact-value ${extraClass}`.trim(), value);
      fact.append(valueElement);
      container.append(fact);
      return valueElement;
    }

    function createRatingIcon(pathData) {
      const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      icon.setAttribute("class", "rating-icon");
      icon.setAttribute("viewBox", "0 0 24 24");
      icon.setAttribute("aria-hidden", "true");
      icon.setAttribute("focusable", "false");
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", pathData);
      icon.append(path);
      return icon;
    }

    function wikidataUrl(entityId) {
      return /^Q\d+$/.test(entityId || "")
        ? `${APP_CONFIG.apis.wikidata_entity_base}${entityId}`
        : "";
    }

    // Keep HTTP and JSON parsing failures consistent across both data providers.
    async function fetchJson(url, signal, source, headers = {}) {
      const response = await fetch(url, { headers, signal });
      if (!response.ok) throw new Error(`${source} returned HTTP ${response.status}.`);
      return response.json();
    }

    async function runWikidataQuery(query, signal) {
      const queryUrl = new URL(APP_CONFIG.apis.wikidata_query);
      queryUrl.search = new URLSearchParams({ query, format: "json" });
      const data = await fetchJson(
        queryUrl,
        signal,
        "Wikidata",
        { Accept: "application/sparql-results+json" }
      );
      const bindings = data.results?.bindings;
      if (!Array.isArray(bindings)) {
        throw new Error("Wikidata returned an unexpected query result.");
      }
      return bindings;
    }

    // IMDb IDs link TVmaze show records to Wikidata without relying on title guesses.
    async function fetchUkBroadcasters(show, signal) {
      const imdbId = show.externals?.imdb;
      if (!/^tt\d+$/.test(imdbId || "")) return null;

      const query = `
        SELECT DISTINCT ?channel ?channelLabel WHERE {
          ?series wdt:${APP_CONFIG.wikidata.imdb_property} "${imdbId}";
                  p:${APP_CONFIG.wikidata.network_property} ?networkStatement.
          ?networkStatement ps:${APP_CONFIG.wikidata.network_property} ?channel.
          {
            ?channel wdt:${APP_CONFIG.wikidata.country_property} wd:${APP_CONFIG.wikidata.uk_country_id}.
          } UNION {
            ?networkStatement pq:${APP_CONFIG.wikidata.country_property} wd:${APP_CONFIG.wikidata.uk_country_id}.
          }
          SERVICE wikibase:label {
            bd:serviceParam wikibase:language "${APP_CONFIG.wikidata.language}".
          }
        }
        ORDER BY ?channelLabel
        LIMIT ${APP_CONFIG.limits.wikidata_channels}
      `;
      const rows = await runWikidataQuery(query, signal);
      const channels = new Map();
      for (const row of rows) {
        const id = row.channel?.value?.match(/\/(Q\d+)$/)?.[1];
        const name = row.channelLabel?.value;
        if (!id || !name || name === id || channels.has(id)) continue;
        channels.set(id, { id, name });
      }
      return [...channels.values()];
    }

    async function loadUkBroadcasters(show, signal, container) {
      try {
        const channels = await fetchUkBroadcasters(show, signal);
        if (channels === null) {
          container.textContent = "Not checked: no IMDb ID is available for Wikidata lookup.";
          return;
        }
        if (!channels.length) {
          container.textContent = "No UK broadcaster listed in Wikidata";
          return;
        }

        container.replaceChildren();
        channels.forEach((channel, index) => {
          if (index) container.append(document.createTextNode(", "));
          const link = createExternalLink(wikidataUrl(channel.id), channel.name);
          container.append(link);
        });
      } catch (error) {
        if (error.name === "AbortError") return;
        container.replaceChildren(createInlineError(
          "UK TV channel",
          `Wikidata lookup failed: ${error.message}`,
          "span"
        ));
      }
    }

    // Keep an empty result distinct from a failed lookup, and expose failures as alerts.
    function renderCreditGroup(container, title, credits, emptyMessage, isError = false) {
      container.replaceChildren();
      container.append(createElement("h4", "credit-heading", title));
      if (credits === null || credits.length === 0) {
        if (isError) {
          container.append(createInlineError(title, emptyMessage));
        } else {
          container.append(createElement("p", "credit-message", emptyMessage));
        }
        return;
      }

      const list = createElement("ul", "credits-list");
      for (const credit of credits) {
        const item = createElement("li");
        const url = credit.url;
        const titleElement = url
          ? createExternalLink(url, credit.name)
          : createElement("span", "", credit.name);
        item.append(titleElement);
        const metaParts = [credit.year, credit.character];
        let appearanceError = "";
        if (credit.guestAppearances !== undefined) {
          if (credit.guestAppearances === null) {
            if (credit.appearanceCountError) {
              appearanceError = credit.appearanceCountError;
            } else {
              metaParts.push("Guest episode count not listed by TVmaze");
            }
          } else {
            metaParts.push(
              `${credit.guestAppearances} guest episode appearance${credit.guestAppearances === 1 ? "" : "s"}`
            );
          }
        }
        const meta = metaParts.filter(Boolean).join(" · ");
        if (meta) item.append(createElement("span", "credit-meta", meta));
        if (appearanceError) {
          item.append(createInlineError(
            "Guest episode count",
            `TVmaze lookup failed: ${appearanceError}`,
            "span"
          ));
        }
        list.append(item);
      }
      container.append(list);
    }

    // TVmaze regular credits and guest-episode totals come from separate endpoints.
    async function fetchTelevisionCredits(person, currentShowId, signal) {
      const entries = await fetchJson(
        `${APP_CONFIG.apis.tvmaze_root}/people/${person.id}/castcredits?embed=show`,
        signal,
        "TVmaze"
      );
      if (!Array.isArray(entries)) throw new Error("TVmaze returned an unexpected credit list.");

      const uniqueCredits = new Map();
      const today = new Date().toISOString().slice(0, 10);
      for (const entry of entries) {
        const show = entry._embedded?.show;
        if (!show || show.id === currentShowId || show.type === "Movie" ||
            (show.premiered && show.premiered > today) || uniqueCredits.has(show.id)) {
          continue;
        }
        uniqueCredits.set(show.id, {
          showId: show.id,
          name: show.name || "Untitled show",
          year: show.premiered?.slice(0, 4) || "",
          character: entry._links?.character?.name
            ? `as ${entry._links.character.name}`
            : "",
          url: tvmazeUrl(show.url, "/shows/"),
          premiered: show.premiered || "",
        });
      }

      return [...uniqueCredits.values()]
        .sort((left, right) => right.premiered.localeCompare(left.premiered));
    }

    async function fetchGuestEpisodeCounts(person, signal) {
      const entries = await fetchJson(
        `${APP_CONFIG.apis.tvmaze_root}/people/${person.id}/guestcastcredits?embed=episode`,
        signal,
        "TVmaze"
      );
      if (!Array.isArray(entries)) {
        throw new Error("TVmaze returned an unexpected guest credit list.");
      }

      // TVmaze can return duplicate guest-credit rows; count unique episode IDs.
      const episodeIdsByShow = new Map();
      for (const entry of entries) {
        const episode = entry._embedded?.episode;
        const showId = episode?._links?.show?.href?.match(/\/shows\/(\d+)$/)?.[1];
        if (!showId || !Number.isInteger(episode?.id)) continue;

        const numericShowId = Number(showId);
        if (!episodeIdsByShow.has(numericShowId)) {
          episodeIdsByShow.set(numericShowId, new Set());
        }
        episodeIdsByShow.get(numericShowId).add(episode.id);
      }

      return new Map(
        [...episodeIdsByShow].map(([showId, episodeIds]) => [showId, episodeIds.size])
      );
    }

    async function fetchTelevisionCreditsWithAppearances(person, currentShowId, signal) {
      const [creditsResult, countsResult] = await Promise.allSettled([
        fetchTelevisionCredits(person, currentShowId, signal),
        fetchGuestEpisodeCounts(person, signal),
      ]);
      if (creditsResult.status === "rejected") throw creditsResult.reason;
      if (countsResult.status === "rejected" && countsResult.reason?.name === "AbortError") {
        throw countsResult.reason;
      }

      const appearanceCounts = countsResult.status === "fulfilled"
        ? countsResult.value
        : new Map();
      const appearanceCountError = countsResult.status === "rejected"
        ? countsResult.reason?.message || String(countsResult.reason)
        : "";
      return creditsResult.value.map((credit) => ({
        ...credit,
        guestAppearances: appearanceCounts.get(credit.showId) ?? null,
        appearanceCountError,
      }));
    }

    async function fetchShowSuggestions(cast, currentShowId, signal) {
      const people = cast
        .map((entry) => entry.person)
        .filter((person) => person?.id && person.name)
        .slice(0, APP_CONFIG.limits.suggestion_cast);
      const outcomes = await Promise.allSettled(
        people.map((person) => fetchTelevisionCredits(person, currentShowId, signal))
      );
      if (signal.aborted) return null;

      // Aggregate each cast member's credits by show, then rank by overlap.
      const suggestions = new Map();
      outcomes.forEach((outcome, index) => {
        if (outcome.status !== "fulfilled") return;
        const person = people[index];
        for (const credit of outcome.value) {
          if (!credit.showId) continue;
          const suggestion = suggestions.get(credit.showId) || {
            ...credit,
            castMembers: [],
          };
          suggestion.castMembers.push(person.name);
          suggestions.set(credit.showId, suggestion);
        }
      });

      return {
        suggestions: [...suggestions.values()]
          .sort((left, right) =>
            right.castMembers.length - left.castMembers.length ||
            right.premiered.localeCompare(left.premiered)
          )
          .slice(0, APP_CONFIG.limits.suggestions),
        checkedCount: people.length,
        failedCount: outcomes.filter((outcome) => outcome.status === "rejected").length,
      };
    }

    async function loadShowSuggestions(cast, currentShowId, signal, container) {
      try {
        const result = await fetchShowSuggestions(cast, currentShowId, signal);
        if (!result) return;
        const { suggestions, checkedCount, failedCount } = result;
        container.replaceChildren();
        if (failedCount && failedCount < checkedCount) {
          container.append(createInlineError(
            "Show suggestions",
            `Some cast credits could not be loaded (${failedCount} of ${checkedCount}); suggestions may be incomplete.`
          ));
        }
        if (!suggestions.length) {
          let message;
          if (!checkedCount) {
            message = "No cast profiles were available to find suggestions.";
          } else if (failedCount === checkedCount) {
            message = "Could not load suggestions because all cast-credit requests failed.";
          } else if (failedCount) {
            message = "No suggestions were found in the cast credits that loaded successfully.";
          } else {
            message = "No other shows with these cast members were found.";
          }
          if (failedCount === checkedCount && checkedCount > 0) {
            container.append(createInlineError("Show suggestions", message));
          } else {
            container.append(createElement("p", "credit-message", message));
          }
          return;
        }

        for (const suggestion of suggestions) {
          const button = createElement("button", "result-choice");
          button.type = "button";
          button.append(
            createElement("span", "", suggestion.name),
            createElement(
              "span",
              "",
              `${suggestion.castMembers.length} shared cast member${suggestion.castMembers.length === 1 ? "" : "s"}`
            )
          );
          button.addEventListener("click", () => {
            input.value = suggestion.name;
            searchShows(suggestion.name);
          });
          container.append(button);
        }
      } catch (error) {
        if (error.name === "AbortError") return;
        container.replaceChildren(createInlineError(
          "Show suggestions",
          `Could not load from TVmaze: ${error.message}`
        ));
      }
    }

    // Prefer a stable IMDb identifier; name-only matching must be exact and unique.
    async function resolveWikidataPersonId(person, signal) {
      const imdbId = person.externals?.imdb;
      if (/^nm\d+$/.test(imdbId || "")) {
        const query = `
          SELECT DISTINCT ?person WHERE {
            ?person wdt:${APP_CONFIG.wikidata.imdb_property} "${imdbId}".
            ?person wdt:P31 wd:Q5.
          }
          LIMIT 2
        `;
        const rows = await runWikidataQuery(query, signal);
        const entityIds = [...new Set(
          rows
            .map((row) => row.person?.value?.match(/\/(Q\d+)$/)?.[1])
            .filter(Boolean)
        )];
        if (entityIds.length > 1) {
          throw new Error("Wikidata returned multiple people for this IMDb ID.");
        }
        return entityIds[0] || "";
      }

      const searchUrl = new URL("https://www.wikidata.org/w/api.php");
      searchUrl.search = new URLSearchParams({
        action: "wbsearchentities",
        search: person.name || "",
        language: "en",
        format: "json",
        origin: "*",
      });
      const searchData = await fetchJson(searchUrl, signal, "Wikidata search");
      const candidates = Array.isArray(searchData.search) ? searchData.search : [];
      const exactName = (person.name || "").trim().toLocaleLowerCase();
      const actorIds = [...new Set(candidates.filter(
        (candidate) =>
          candidate.label?.trim().toLocaleLowerCase() === exactName &&
          /^Q\d+$/.test(candidate.id || "") &&
          /\b(actor|actress|comedian)\b/i.test(candidate.description || "")
      ).map((candidate) => candidate.id))];
      if (actorIds.length > 1) {
        throw new Error("Wikidata has multiple exact-name actor matches.");
      }
      return actorIds[0] || "";
    }

    async function fetchFilmCredits(person, _currentShowId, signal) {
      // Avoid attributing films to a same-name person unless Wikidata identity is unique.
      const actorId = await resolveWikidataPersonId(person, signal);
      if (!actorId) {
        throw new Error(
          "No unique Wikidata person match; film credits are hidden " +
          "to avoid misattribution."
        );
      }

      const query = `
        SELECT DISTINCT ?work ?workLabel ?date WHERE {
          ?work wdt:P161 wd:${actorId};
                wdt:P31/wdt:P279* wd:Q11424.
          OPTIONAL { ?work wdt:P577 ?date. }
          SERVICE wikibase:label {
            bd:serviceParam wikibase:language "en".
          }
        }
        ORDER BY DESC(?date)
        LIMIT 100
      `;
      const rows = await runWikidataQuery(query, signal);

      const films = new Map();
      const today = new Date().toISOString().slice(0, 10);
      for (const row of rows) {
        const entityId = row.work?.value?.match(/\/(Q\d+)$/)?.[1];
        const name = row.workLabel?.value;
        const premiereDate = row.date?.value || "";
        if (!entityId || !name || name === entityId ||
            (premiereDate && premiereDate.slice(0, 10) > today) ||
            films.has(entityId)) {
          continue;
        }
        films.set(entityId, {
          name,
          year: premiereDate.slice(0, 4),
          character: "",
          url: wikidataUrl(entityId),
          premiered: premiereDate,
        });
      }
      return [...films.values()]
        .sort((left, right) => right.premiered.localeCompare(left.premiered));
    }

    async function loadCreditGroup(
      person,
      currentShowId,
      signal,
      container,
      title,
      fetchCredits,
      emptyMessage
    ) {
      container.append(createElement("p", "credit-message", `Loading ${title.toLowerCase()}…`));
      try {
        const credits = await fetchCredits(person, currentShowId, signal);
        renderCreditGroup(container, title, credits, emptyMessage);
        return false;
      } catch (error) {
        if (error.name === "AbortError") return false;
        const source = title === "Television" ? "TVmaze" : "Wikidata";
        renderCreditGroup(
          container,
          title,
          null,
          `Could not load ${title.toLowerCase()} credits from ${source}: ${error.message}`,
          true
        );
        return true;
      }
    }

    async function loadOtherCredits(person, currentShowId, panel, signal) {
      panel.replaceChildren(
        createElement(
          "p",
          "credits-note",
          "TV credits and guest-episode counts use TVmaze; film credits use Wikidata and may be incomplete. Film matches use an IMDb identifier when available; ambiguous name matches are not shown. Episode counts cover guest credits only; TVmaze does not provide per-episode totals for regular cast."
        )
      );
      const televisionGroup = createElement("div", "credit-group");
      const filmGroup = createElement("div", "credit-group");
      panel.append(televisionGroup, filmGroup);
      if (!person.id) {
        renderCreditGroup(televisionGroup, "Television", null, "No TVmaze person ID is available.");
        renderCreditGroup(filmGroup, "Films", null, "No Wikidata film credits available.");
        return false;
      }

      const errors = await Promise.all([
        loadCreditGroup(
          person,
          currentShowId,
          signal,
          televisionGroup,
          "Television",
          fetchTelevisionCreditsWithAppearances,
          "No other TV credits found."
        ),
        loadCreditGroup(
          person,
          currentShowId,
          signal,
          filmGroup,
          "Films",
          fetchFilmCredits,
          "No film credits found in Wikidata."
        ),
      ]);
      return errors.some(Boolean);
    }

    function renderCast(cast, currentShowId, signal) {
      const section = createElement("section", "cast-section");
      const heading = createElement("h2", "section-heading");
      heading.append(document.createTextNode("Cast profiles"));
      heading.append(createElement("span", "section-note", `${cast.length} listed`));
      section.append(heading);

      if (!cast.length) {
        section.append(createElement("p", "summary", "No cast profiles were listed by TVmaze."));
        return section;
      }

      const grid = createElement("div", "cast-grid");
      for (const entry of cast) {
        const person = entry.person || {};
        const character = entry.character || {};
        const card = createElement("article", "cast-card");
        const photo = imageUrl(person.image?.medium);

        if (photo) {
          const image = createElement("img", "cast-photo");
          image.src = photo;
          image.alt = `Portrait of ${person.name || "cast member"}`;
          image.loading = "lazy";
          card.append(image);
        } else {
          const placeholder = createElement("div", "cast-placeholder", "★");
          placeholder.setAttribute("aria-hidden", "true");
          card.append(placeholder);
        }

        const copy = createElement("div", "cast-copy");
        const profile = tvmazeUrl(person.url, "/people/");
        const name = profile
          ? createExternalLink(
              profile,
              person.name || "Unknown cast member",
              "cast-name"
            )
          : createElement("span", "cast-name", person.name || "Unknown cast member");
        if (profile) {
          name.setAttribute("aria-label", `View ${person.name || "cast member"} profile on TVmaze`);
        }
        const nameHeading = createElement("h3", "cast-person-heading");
        nameHeading.append(name);
        copy.append(nameHeading);
        copy.append(createElement("p", "character", `as ${character.name || "character not listed"}`));

        // Defer both credit providers until the user expands this person's profile.
        const credits = createElement("details", "credits");
        const summary = createElement("summary", "credits-toggle", "Other TV & film credits");
        const panel = createElement("div", "credits-panel");
        panel.setAttribute("aria-live", "polite");
        panel.append(createElement("p", "credit-message", "Expand to load this cast member’s credits."));
        credits.append(summary, panel);
        credits.addEventListener("toggle", async () => {
          if (!credits.open || credits.dataset.state === "loading" ||
              credits.dataset.state === "loaded") {
            return;
          }
          credits.dataset.state = "loading";
          const hasErrors = await loadOtherCredits(
            person,
            currentShowId,
            panel,
            signal
          );
          credits.dataset.state = hasErrors ? "failed" : "loaded";
        });

        copy.append(credits);
        card.append(copy);
        grid.append(card);
      }
      section.append(grid);
      return section;
    }

    function renderShowSuggestions(cast, currentShowId, signal) {
      const section = createElement("section", "suggestions-section");
      const heading = createElement("h2", "section-heading");
      heading.append(document.createTextNode("Other show suggestions"));
      heading.append(createElement("span", "section-note", "Based on shared cast"));
      section.append(heading);
      section.append(createElement(
        "p",
        "suggestions-note",
        `Ranked by cast overlap, checking up to ${APP_CONFIG.limits.suggestion_cast} cast members.`
      ));

      const list = createElement("div", "search-results");
      list.setAttribute("aria-live", "polite");
      list.append(createElement("p", "credit-message", "Finding shows with shared cast…"));
      section.append(list);
      loadShowSuggestions(cast, currentShowId, signal, list);
      return section;
    }

    // Render only provider data; missing fields remain explicit instead of being inferred.
    function renderShow(show, signal) {
      resultsArea.replaceChildren();
      document.title = `${show.name || "TV show"} | TV Show Finder`;
      const card = createElement("article", "show-card");
      const overview = createElement("div", "show-overview");
      const poster = imageUrl(show.image?.original || show.image?.medium);

      if (poster) {
        const image = createElement("img", "poster");
        image.src = poster;
        image.alt = `${show.name} poster`;
        image.loading = "lazy";
        overview.append(image);
      } else {
        overview.append(createElement("div", "poster-placeholder", show.name || "TV"));
      }

      const copy = createElement("div", "show-copy");
      copy.append(createElement("h2", "show-title", show.name || "Untitled show"));
      const details = [show.premiered, show.ended ? `Ended ${show.ended.slice(0, 4)}` : show.status]
        .filter(Boolean);
      if (details.length) copy.append(createElement("p", "show-meta", details.join(" · ")));

      const facts = createElement("div", "facts");
      addFact(facts, "Original broadcast", formatSchedule(show));
      const rating = show.rating?.average;
      const ratingElement = addFact(
        facts,
        "TVmaze audience rating",
        rating == null ? "Not rated" : `${rating} / 10`,
        "rating"
      );
      let ratingState = null;
      // Thresholds are loaded from config.json; values in between stay neutral.
      if (typeof rating === "number" && rating < APP_CONFIG.ratings.low_below) {
        ratingState = {
          className: "rating-low",
          description: "Low rating",
          iconPath: "M15 3H5.83c-.78 0-1.48.45-1.81 1.15L.21 11.44C.07 11.73 0 12.05 0 12.36v2.14c0 1.1.9 2 2 2h6.31l-.95 4.57c-.05.24-.01.49.11.7l.16.27c.29.5.91.67 1.41.38.1-.06.2-.13.29-.22l6.56-6.56c.74-.74 1.15-1.74 1.15-2.78V5c0-1.1-.9-2-2-2Zm4 0v12h4V3h-4Z",
        };
      } else if (typeof rating === "number" && rating > APP_CONFIG.ratings.high_above) {
        ratingState = {
          className: "rating-high",
          description: "High rating",
          iconPath: "M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57c.05-.24.01-.49-.11-.7l-.16-.27a1 1 0 0 0-1.41-.38c-.1.06-.2.13-.29.22L7.15 8.85A4 4 0 0 0 6 11.63V19c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.72V10z",
        };
      }
      if (ratingState) {
        ratingElement.classList.add(ratingState.className);
        ratingElement.prepend(
          createRatingIcon(ratingState.iconPath),
          createElement("span", "sr-only", `${ratingState.description}: `)
        );
      }
      const network = show.network?.name || show.webChannel?.name || "Not listed";
      addFact(facts, "Network", network);
      const ukBroadcaster = addFact(facts, "UK TV channel", "Checking Wikidata…");
      ukBroadcaster.setAttribute("aria-live", "polite");
      addFact(facts, "Status", show.status || "Not listed");
      copy.append(facts);

      const summary = plainText(show.summary);
      if (summary) copy.append(createElement("p", "summary", summary));

      const showUrl = tvmazeUrl(show.url, "/shows/");
      if (showUrl) {
        const link = createExternalLink(
          showUrl,
          "View show on TVmaze ↗",
          "show-link"
        );
        copy.append(link);
      }

      overview.append(copy);
      card.append(overview);
      const cast = show._embedded?.cast || [];
      card.append(renderCast(cast, show.id, signal));
      card.append(renderShowSuggestions(cast, show.id, signal));
      resultsArea.append(card);
      loadUkBroadcasters(show, signal, ukBroadcaster);
    }

    function renderChoices(matches, signal) {
      resultsArea.replaceChildren();
      const list = createElement("div", "search-results");
      list.append(createElement("h2", "section-heading", "Choose a matching show"));

      // Include available metadata so users can distinguish same-title records.
      for (const match of matches.slice(0, 8)) {
        const show = match.show;
        const button = createElement("button", "result-choice");
        const name = createElement("span", "", show.name || "Untitled show");
        const distinguishingDetails = [
          show.premiered?.slice(0, 4),
          show.language,
          show.network?.name || show.webChannel?.name,
        ].filter(Boolean).join(" · ") || "Details not listed";
        button.append(name, createElement("span", "", distinguishingDetails));
        button.type = "button";
        button.addEventListener("click", () => loadShow(show.id, signal));
        list.append(button);
      }
      resultsArea.append(list);
    }

    async function loadShow(showId, signal) {
      setStatus("Loading show details and cast…");
      try {
        const show = await fetchJson(
          `${APP_CONFIG.apis.tvmaze_root}/shows/${showId}?embed=cast`,
          signal,
          "TVmaze"
        );
        renderShow(show, signal);
        setStatus(`Showing ${show.name || "selected show"} from TVmaze.`);
      } catch (error) {
        if (error.name === "AbortError") return;
        resultsArea.replaceChildren();
        setSearchError(`TVmaze could not load show details: ${error.message}`);
        setStatus("Show details could not be loaded. See the search field for details.", "error");
      }
    }

    // A newer query cancels the previous request so stale results cannot replace current ones.
    async function searchShows(query) {
      query = query.trim();
      if (!query) {
        setSearchError("Enter a TV show title to search.", true, true);
        setStatus("Search needs a show title.", "error");
        return;
      }

      clearSearchError();
      if (statusLine.dataset.kind === "error") setStatus("");
      if (activeRequest) activeRequest.abort();
      activeRequest = new AbortController();
      const { signal } = activeRequest;
      resultsArea.replaceChildren();
      document.title = `Search: ${query} | TV Show Finder`;
      rememberSearch(query);
      setStatus(`Searching TVmaze for “${query}”…`);

      try {
        const matches = await fetchJson(
          `${APP_CONFIG.apis.tvmaze_root}/search/shows?q=${encodeURIComponent(query)}`,
          signal,
          "TVmaze"
        );
        if (!matches.length) {
          setSearchError(
            `No TVmaze shows matched “${query}”. Check the title or try another search.`
          );
          setStatus("No matching shows. See the search field for details.", "error");
          return;
        }

        const queryTitle = query.trim().toLocaleLowerCase();
        const exactMatches = matches.filter(
          ({ show }) => show.name.trim().toLocaleLowerCase() === queryTitle
        );
        // Auto-select only a unique exact title; duplicate titles require user choice.
        if (exactMatches.length === 1) {
          await loadShow(exactMatches[0].show.id, signal);
        } else {
          renderChoices(matches, signal);
          setStatus(
            exactMatches.length > 1
              ? "Multiple exact title matches. Choose the correct show."
              : "No exact title match. Choose a result to see its details."
          );
        }
      } catch (error) {
        if (error.name === "AbortError") return;
        setSearchError(`TVmaze search failed: ${error.message}`);
        setStatus("Search failed. See the search field for details.", "error");
      }
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      searchShows(input.value);
    });

    input.addEventListener("input", () => {
      if (!searchError.hidden) clearSearchError();
      if (statusLine.dataset.kind === "error") setStatus("");
    });

    // Load the last saved query, or the configured default, on initial page load.
    searchHistory = restoreSearchHistory();
    renderRecentSearches();
    input.value = restoreLastSearch();
    lastSearchValue.textContent = input.value;
    searchShows(input.value);
  </script>
</body>
</html>
"""


def load_config() -> Dict[str, Any]:
    """Load config.json and reject missing, malformed, or unsafe settings."""
    config_path = Path(__file__).with_name("config.json")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("config.json must contain a JSON object.")

    # This schema is the single required-settings contract for app generation.
    schema = {
        "app": {
            "default_show": str,
            "page_title": str,
            "output_filename": str,
        },
        "apis": {
            "tvmaze_root": str,
            "wikidata_query": str,
            "wikidata_entity_base": str,
        },
        "storage": {
            "last_search_key": str,
            "search_history_key": str,
        },
        "limits": {
            "search_history": int,
            "suggestion_cast": int,
            "suggestions": int,
            "wikidata_channels": int,
        },
        "ratings": {
            "low_below": int,
            "high_above": int,
        },
        "wikidata": {
            "language": str,
            "uk_country_id": str,
            "imdb_property": str,
            "network_property": str,
            "country_property": str,
        },
    }

    for section, fields in schema.items():
        section_config = config.get(section)
        if not isinstance(section_config, dict):
            raise ValueError(f"config.json must define an object for '{section}'.")
        for field, expected_type in fields.items():
            value = section_config.get(field)
            # Exact type checks prevent bool values from passing integer settings.
            if type(value) is not expected_type:
                raise ValueError(
                    f"config.json value '{section}.{field}' must be "
                    f"{expected_type.__name__}."
                )
            if expected_type is str and not value.strip():
                raise ValueError(f"config.json value '{section}.{field}' cannot be empty.")
            if expected_type is int and value < 1:
                raise ValueError(f"config.json value '{section}.{field}' must be positive.")

    if Path(config["app"]["output_filename"]).name != config["app"]["output_filename"]:
        raise ValueError("config.json app.output_filename must be a filename, not a path.")
    if config["ratings"]["low_below"] >= config["ratings"]["high_above"]:
        raise ValueError("config.json low rating boundary must be below the high boundary.")

    return config


def main() -> None:
    """Embed validated settings in the HTML template and write the standalone app."""
    logger = configure_logging()
    with dependency_operation(logger, "tv_show_app", "generate HTML", critical=True):
        config = load_config()
        app_config = config["app"]
        # Escape '<' so config strings cannot terminate the embedded script element.
        config_json = json.dumps(config, ensure_ascii=False, separators=(",", ":"))
        config_json = config_json.replace("<", "\\u003c")
        generated_html = HTML_TEMPLATE.replace("__APP_CONFIG_JSON__", config_json)
        generated_html = generated_html.replace(
            "__PAGE_TITLE__",
            html_escape(app_config["page_title"], quote=True),
        )
        generated_html = generated_html.replace(
            "__DEFAULT_SHOW__",
            html_escape(app_config["default_show"], quote=True),
        )
        unexpanded_placeholders = (
            "__APP_CONFIG_JSON__",
            "__PAGE_TITLE__",
            "__DEFAULT_SHOW__",
        )
        if any(placeholder in generated_html for placeholder in unexpanded_placeholders):
            raise ValueError("The HTML template contains an unexpanded config placeholder.")

        output_path = Path(__file__).with_name(app_config["output_filename"])
        output_path.write_text(generated_html, encoding="utf-8")

    logger.info("Created %s", output_path)


if __name__ == "__main__":
    main()
