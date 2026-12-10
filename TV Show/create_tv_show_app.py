from pathlib import Path


HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#201b1a">
  <title>Cheers | TV Show Finder</title>
  <style>
    :root {
      color-scheme: dark;
      font-family: "Segoe UI", Arial, sans-serif;
      background: #201b1a;
      color: #f7f0e5;
      font-synthesis: none;
      text-rendering: optimizeLegibility;
    }

    * { box-sizing: border-box; }

    body {
      min-width: 320px;
      min-height: 100vh;
      margin: 0;
      background:
        radial-gradient(ellipse at 82% 4%, #654331 0, transparent 30rem),
        linear-gradient(145deg, #201b1a 0%, #171516 72%);
    }

    a { color: inherit; }

    .page {
      width: min(1120px, calc(100% - 40px));
      margin: 0 auto;
    }

    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      min-height: 76px;
      border-bottom: 1px solid rgb(255 255 255 / 12%);
    }

    .brand {
      color: #f0bf74;
      font-size: 0.9rem;
      font-weight: 750;
      letter-spacing: 0.15em;
      text-decoration: none;
      text-transform: uppercase;
    }

    .source {
      color: #c5b9aa;
      font-size: 0.85rem;
    }

    .source a { text-underline-offset: 3px; }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      clip-path: inset(50%);
    }

    main { padding: 64px 0 80px; }

    .intro { max-width: 670px; }

    .eyebrow {
      color: #efbd73;
      font-size: 0.75rem;
      font-weight: 750;
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }

    h1 {
      margin: 13px 0 12px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.8rem, 8vw, 5rem);
      font-weight: 500;
      letter-spacing: -0.055em;
      line-height: 1;
    }

    h1 span { color: #efbd73; }

    .lede {
      max-width: 540px;
      margin: 0;
      color: #c5b9aa;
      font-size: 1.05rem;
      line-height: 1.65;
    }

    form {
      display: flex;
      gap: 10px;
      max-width: 590px;
      margin-top: 30px;
    }

    input, button { font: inherit; }

    input {
      min-width: 0;
      flex: 1;
      padding: 14px 16px;
      border: 1px solid #66574d;
      border-radius: 8px;
      outline: none;
      background: #2b2523;
      color: #fffaf1;
    }

    input:focus { border-color: #efbd73; }

    button {
      border: 0;
      border-radius: 8px;
      background: #efbd73;
      color: #241a12;
      cursor: pointer;
      font-weight: 750;
    }

    .search-button { padding: 0 22px; }
    button:hover { background: #ffd18e; }
    button:focus-visible, a:focus-visible, input:focus-visible {
      outline: 3px solid #fff0cb;
      outline-offset: 3px;
    }

    #status {
      min-height: 1.5em;
      margin: 13px 0 0;
      color: #d3c7b9;
      font-size: 0.9rem;
    }

    #status[data-kind="error"] { color: #ff9a8b; }

    .last-search {
      margin: 11px 0 0;
      color: #bcae9f;
      font-size: 0.84rem;
    }

    .last-search strong { color: #efbd73; }

    #last-search-note {
      margin-left: 5px;
      font-size: 0.76rem;
    }

    .recent-section {
      max-width: 700px;
      margin-top: 24px;
    }

    .recent-heading {
      margin: 0 0 10px;
      color: #c5b9aa;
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
      padding: 8px 12px;
      border: 1px solid #66574d;
      border-radius: 999px;
      background: #2b2523;
      color: #f7f0e5;
      font-size: 0.84rem;
      font-weight: 600;
    }

    .recent-empty {
      margin: 0;
      color: #bcae9f;
      font-size: 0.84rem;
    }

    #results { margin-top: 38px; }

    .show-card {
      overflow: hidden;
      border: 1px solid rgb(255 255 255 / 12%);
      border-radius: 16px;
      background: rgb(39 33 31 / 90%);
      box-shadow: 0 26px 70px rgb(0 0 0 / 22%);
    }

    .show-overview {
      display: grid;
      grid-template-columns: minmax(180px, 270px) 1fr;
      gap: 32px;
      padding: 28px;
    }

    .poster {
      width: 100%;
      aspect-ratio: 2 / 3;
      border-radius: 10px;
      background: #40332e;
      object-fit: cover;
    }

    .poster-placeholder {
      display: grid;
      min-height: 280px;
      place-items: center;
      border-radius: 10px;
      background: #40332e;
      color: #efbd73;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 2rem;
    }

    .show-copy { align-self: center; }

    .show-title {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.4rem, 5vw, 4rem);
      font-weight: 500;
      letter-spacing: -0.04em;
      line-height: 1.05;
    }

    .show-meta {
      margin: 12px 0 0;
      color: #d0c3b4;
    }

    .facts {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
      margin: 26px 0;
    }

    .fact {
      min-height: 86px;
      padding: 14px;
      border: 1px solid rgb(255 255 255 / 10%);
      border-radius: 10px;
      background: rgb(255 255 255 / 3%);
    }

    .fact-label {
      display: block;
      margin-bottom: 7px;
      color: #bcae9f;
      font-size: 0.75rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }

    .fact-value { font-weight: 700; }

    .fact-value a {
      color: #efbd73;
      text-underline-offset: 3px;
    }

    .rating { color: #ffd17f; }

    .summary {
      max-width: 680px;
      color: #d4c9bd;
      line-height: 1.7;
    }

    .show-link {
      display: inline-block;
      margin-top: 8px;
      color: #efbd73;
      font-size: 0.92rem;
      text-underline-offset: 4px;
    }

    .cast-section { padding: 0 28px 30px; }
    .suggestions-section { padding: 0 28px 30px; }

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
      color: #bcae9f;
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 0.8rem;
    }

    .cast-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(165px, 1fr));
      gap: 14px;
    }

    .cast-card {
      overflow: hidden;
      border: 1px solid rgb(255 255 255 / 10%);
      border-radius: 10px;
      background: #302927;
    }

    .cast-photo {
      display: block;
      width: 100%;
      aspect-ratio: 4 / 3;
      background: #473a34;
      object-fit: cover;
      object-position: center 30%;
    }

    .cast-placeholder {
      display: grid;
      aspect-ratio: 4 / 3;
      place-items: center;
      background: #473a34;
      color: #d7b17a;
      font-size: 2rem;
    }

    .cast-copy { padding: 12px; }

    .cast-name {
      display: inline-block;
      font-weight: 750;
      line-height: 1.35;
      text-decoration-color: #89796b;
      text-underline-offset: 3px;
    }

    .character {
      margin: 5px 0 0;
      color: #c5b9aa;
      font-size: 0.88rem;
      line-height: 1.4;
    }

    .credits {
      margin-top: 14px;
      padding-top: 11px;
      border-top: 1px solid rgb(255 255 255 / 10%);
    }

    .credits-toggle {
      color: #efbd73;
      cursor: pointer;
      font-size: 0.86rem;
      font-weight: 700;
    }

    .credits-note, .credit-message {
      color: #bcae9f;
      font-size: 0.78rem;
      line-height: 1.45;
    }

    .credits-note { margin: 8px 0 12px; }

    .credit-group { margin-top: 11px; }

    .credit-heading {
      margin: 0 0 5px;
      color: #f0bf74;
      font-size: 0.78rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    .credits-list {
      display: grid;
      gap: 5px;
      margin: 0;
      padding: 0;
      list-style: none;
    }

    .credits-list a {
      font-size: 0.82rem;
      text-decoration-color: #89796b;
      text-underline-offset: 2px;
    }

    .credit-meta {
      display: block;
      margin-top: 2px;
      color: #bcae9f;
      font-size: 0.75rem;
      line-height: 1.4;
    }

    .credit-message { margin: 6px 0 0; }
    .suggestions-note {
      margin: -4px 0 14px;
      color: #bcae9f;
      font-size: 0.84rem;
    }

    .search-results {
      display: grid;
      gap: 8px;
      max-width: 720px;
    }

    .result-choice {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 14px 16px;
      border: 1px solid rgb(255 255 255 / 12%);
      border-radius: 9px;
      background: #2b2523;
      color: #f7f0e5;
      text-align: left;
    }

    .result-choice span:last-child {
      color: #c5b9aa;
      font-size: 0.85rem;
    }

    @media (max-width: 640px) {
      .page { width: min(100% - 28px, 540px); }
      main { padding-top: 45px; }
      .show-overview { grid-template-columns: 1fr; gap: 22px; padding: 18px; }
      .poster { width: min(100%, 240px); }
      .cast-section { padding: 0 18px 22px; }
      .suggestions-section { padding: 0 18px 22px; }
      .cast-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .source { font-size: 0.75rem; }
    }

    @media (prefers-reduced-motion: no-preference) {
      .show-card { animation: rise-in 350ms ease-out both; }
      @keyframes rise-in {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
      }
    }
  </style>
</head>
<body>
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
        <form id="search-form">
          <label class="sr-only" for="search-input">Search for a TV show</label>
          <input id="search-input" name="query" type="search" value="Cheers" autocomplete="off" required>
          <button class="search-button" type="submit">Search</button>
        </form>
        <p class="last-search">
          Last searched criteria: <strong id="last-search-value">Cheers</strong>
          <span id="last-search-note"></span>
        </p>
        <p id="status" role="status" aria-live="polite">Searching for Cheers…</p>
      </section>

      <section class="recent-section" aria-labelledby="recent-heading">
        <h2 class="recent-heading" id="recent-heading">Recent searches</h2>
        <div class="recent-list" id="recent-searches" aria-live="polite"></div>
      </section>

      <section id="results" aria-live="polite" aria-label="Show details"></section>
    </main>
  </div>

  <script>
    const API_ROOT = "https://api.tvmaze.com";
    const form = document.querySelector("#search-form");
    const input = document.querySelector("#search-input");
    const statusLine = document.querySelector("#status");
    const resultsArea = document.querySelector("#results");
    const lastSearchValue = document.querySelector("#last-search-value");
    const lastSearchNote = document.querySelector("#last-search-note");
    const LAST_SEARCH_KEY = "tv-show-finder.last-search";
    const SEARCH_HISTORY_KEY = "tv-show-finder.search-history";
    const SEARCH_HISTORY_LIMIT = 5;
    const SUGGESTION_CAST_LIMIT = 5;
    const SUGGESTION_LIMIT = 6;
    const recentSearches = document.querySelector("#recent-searches");
    let searchHistory = [];
    let activeRequest;

    function setStatus(message, kind = "") {
      statusLine.textContent = message;
      statusLine.dataset.kind = kind;
    }

    function restoreSearchHistory() {
      try {
        const storedHistory = localStorage.getItem(SEARCH_HISTORY_KEY);
        if (storedHistory) {
          const parsedHistory = JSON.parse(storedHistory);
          if (!Array.isArray(parsedHistory)) {
            throw new Error("Saved search history is not a list.");
          }
          return parsedHistory
            .filter((query) => typeof query === "string" && query.trim())
            .slice(0, SEARCH_HISTORY_LIMIT);
        }
        const previousSearch = localStorage.getItem(LAST_SEARCH_KEY)?.trim();
        return previousSearch ? [previousSearch] : [];
      } catch (error) {
        lastSearchNote.textContent = `Search history unavailable: ${error.message}`;
        return [];
      }
    }

    function restoreLastSearch() {
      return searchHistory[0] || "Cheers";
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
      lastSearchNote.textContent = "";
      const normalizedQuery = query.toLocaleLowerCase();
      searchHistory = [
        query,
        ...searchHistory.filter(
          (previousQuery) => previousQuery.toLocaleLowerCase() !== normalizedQuery
        ),
      ].slice(0, SEARCH_HISTORY_LIMIT);
      renderRecentSearches();
      try {
        localStorage.setItem(SEARCH_HISTORY_KEY, JSON.stringify(searchHistory));
        localStorage.setItem(LAST_SEARCH_KEY, query);
      } catch (error) {
        lastSearchNote.textContent = `(could not save: ${error.message})`;
      }
    }

    function createElement(tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      if (text !== undefined) element.textContent = text;
      return element;
    }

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

    function wikidataUrl(entityId) {
      return /^Q\d+$/.test(entityId || "")
        ? `https://www.wikidata.org/wiki/${entityId}`
        : "";
    }

    async function fetchJson(url, signal, source, headers = {}) {
      const response = await fetch(url, { headers, signal });
      if (!response.ok) throw new Error(`${source} returned HTTP ${response.status}.`);
      return response.json();
    }

    async function runWikidataQuery(query, signal) {
      const queryUrl = new URL("https://query.wikidata.org/sparql");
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

    async function fetchUkBroadcasters(show, signal) {
      const imdbId = show.externals?.imdb;
      if (!/^tt\d+$/.test(imdbId || "")) return [];

      const query = `
        SELECT DISTINCT ?channel ?channelLabel WHERE {
          ?series wdt:P345 "${imdbId}";
                  p:P449 ?networkStatement.
          ?networkStatement ps:P449 ?channel.
          {
            ?channel wdt:P17 wd:Q145.
          } UNION {
            ?networkStatement pq:P17 wd:Q145.
          }
          SERVICE wikibase:label {
            bd:serviceParam wikibase:language "en".
          }
        }
        ORDER BY ?channelLabel
        LIMIT 20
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
        if (!channels.length) {
          container.textContent = "Not listed in Wikidata";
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
        container.textContent = `Could not load: ${error.message}`;
      }
    }

    function renderCreditGroup(container, title, credits, emptyMessage) {
      container.replaceChildren();
      container.append(createElement("h4", "credit-heading", title));
      if (credits === null || credits.length === 0) {
        container.append(createElement("p", "credit-message", emptyMessage));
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
        const meta = [credit.year, credit.character].filter(Boolean).join(" · ");
        if (meta) item.append(createElement("span", "credit-meta", meta));
        list.append(item);
      }
      container.append(list);
    }

    async function fetchTelevisionCredits(person, currentShowId, signal) {
      const entries = await fetchJson(
        `${API_ROOT}/people/${person.id}/castcredits?embed=show`,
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

    async function fetchShowSuggestions(cast, currentShowId, signal) {
      const people = cast
        .map((entry) => entry.person)
        .filter((person) => person?.id && person.name)
        .slice(0, SUGGESTION_CAST_LIMIT);
      const outcomes = await Promise.allSettled(
        people.map((person) => fetchTelevisionCredits(person, currentShowId, signal))
      );
      if (signal.aborted) return null;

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
          .slice(0, SUGGESTION_LIMIT),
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
        if (failedCount) {
          container.append(createElement(
            "p",
            "credit-message",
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
          container.append(createElement("p", "credit-message", message));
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
        container.replaceChildren(createElement(
          "p",
          "credit-message",
          `Could not load show suggestions: ${error.message}`
        ));
      }
    }

    async function fetchFilmCredits(person, _currentShowId, signal) {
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
      const actor = candidates.find(
        (candidate) =>
          candidate.label?.trim().toLocaleLowerCase() === exactName &&
          /\b(actor|actress|comedian)\b/i.test(candidate.description || "")
      ) || candidates.find(
        (candidate) => candidate.label?.trim().toLocaleLowerCase() === exactName
      );
      if (!actor || !/^Q\d+$/.test(actor.id || "")) return [];

      const query = `
        SELECT DISTINCT ?work ?workLabel ?date WHERE {
          ?work wdt:P161 wd:${actor.id};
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
        renderCreditGroup(
          container,
          title,
          null,
          `Could not load ${title.toLowerCase()}: ${error.message}`
        );
        return true;
      }
    }

    async function loadOtherCredits(person, currentShowId, panel, signal) {
      panel.replaceChildren(
        createElement(
          "p",
          "credits-note",
          "TV credits use TVmaze; film credits use Wikidata and may be incomplete."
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
          fetchTelevisionCredits,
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
        copy.append(name);
        copy.append(createElement("p", "character", `as ${character.name || "character not listed"}`));

        const credits = createElement("details", "credits");
        const summary = createElement("summary", "credits-toggle", "Other TV & film credits");
        const panel = createElement("div", "credits-panel");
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
        `Ranked by cast overlap, checking up to ${SUGGESTION_CAST_LIMIT} cast members.`
      ));

      const list = createElement("div", "search-results");
      list.append(createElement("p", "credit-message", "Finding shows with shared cast…"));
      section.append(list);
      loadShowSuggestions(cast, currentShowId, signal, list);
      return section;
    }

    function renderShow(show, signal) {
      resultsArea.replaceChildren();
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
      addFact(facts, "TVmaze rating", rating == null ? "Not rated" : `${rating} / 10`, "rating");
      const network = show.network?.name || show.webChannel?.name || "Not listed";
      addFact(facts, "Network", network);
      const ukBroadcaster = addFact(facts, "UK TV channel", "Checking Wikidata…");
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

      for (const match of matches.slice(0, 8)) {
        const show = match.show;
        const button = createElement("button", "result-choice");
        const name = createElement("span", "", show.name || "Untitled show");
        const year = show.premiered ? show.premiered.slice(0, 4) : show.language || "";
        button.append(name, createElement("span", "", year));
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
          `${API_ROOT}/shows/${showId}?embed=cast`,
          signal,
          "TVmaze"
        );
        renderShow(show, signal);
        setStatus(`Showing ${show.name || "selected show"} from TVmaze.`);
      } catch (error) {
        if (error.name === "AbortError") return;
        resultsArea.replaceChildren();
        setStatus(`Could not load show details: ${error.message}`, "error");
      }
    }

    async function searchShows(query) {
      if (activeRequest) activeRequest.abort();
      activeRequest = new AbortController();
      const { signal } = activeRequest;
      resultsArea.replaceChildren();
      rememberSearch(query);
      setStatus(`Searching TVmaze for “${query}”…`);

      try {
        const matches = await fetchJson(
          `${API_ROOT}/search/shows?q=${encodeURIComponent(query)}`,
          signal,
          "TVmaze"
        );
        if (!matches.length) {
          setStatus(`No shows found for “${query}”.`, "error");
          return;
        }

        const queryTitle = query.trim().toLocaleLowerCase();
        const exactMatches = matches.filter(
          ({ show }) => show.name.trim().toLocaleLowerCase() === queryTitle
        );
        const selected = exactMatches.find(({ show }) => show.language === "English") ||
          exactMatches[0];

        if (selected) {
          await loadShow(selected.show.id, signal);
        } else {
          renderChoices(matches, signal);
          setStatus("No exact title match. Choose a result to see its details.");
        }
      } catch (error) {
        if (error.name === "AbortError") return;
        setStatus(`Search failed: ${error.message}`, "error");
      }
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const query = input.value.trim();
      if (!query) {
        setStatus("Enter a show title to search.", "error");
        return;
      }
      searchShows(query);
    });

    searchHistory = restoreSearchHistory();
    renderRecentSearches();
    input.value = restoreLastSearch();
    lastSearchValue.textContent = input.value;
    searchShows(input.value);
  </script>
</body>
</html>
"""


def main():
    output_path = Path(__file__).with_name("tv_show_app.html")
    output_path.write_text(HTML, encoding="utf-8")
    print(f"Created {output_path}")


if __name__ == "__main__":
    main()
