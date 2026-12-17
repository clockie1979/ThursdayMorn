# TV Show Finder

TV Show Finder is a small, browser-based app for looking up TV shows. The Python
script generates the standalone `A seat at the bar.html` file in the same folder.
The page uses an original, self-contained bar illustration as a subtle background.

Edit `config.json` to change the default show, output filename, API endpoints,
browser storage keys, result limits, Wikidata identifiers, or rating boundaries.
Regenerate the HTML after changing the configuration. The generator embeds these
settings in the standalone HTML, so the config file is not needed to run the app.

## Features

- Search the TVmaze catalogue and view show details, original broadcast time,
  rating, network, and cast profiles.
- Automatically open only a unique exact-title match; choose manually when
  titles are ambiguous, with year, language, and network shown when available.
- Ratings below 6/10 are highlighted in red with a thumbs-down icon; ratings
  above 7/10 are highlighted in green with a thumbs-up icon.
- Check Wikidata for a UK TV channel; the app says when one is not listed.
- Expand a cast profile to load that person's other TV and film credits.
- TV credits show guest-episode appearance counts when TVmaze lists them;
  otherwise, the count is marked as unavailable.
- Get up to six show suggestions based on cast overlap with up to five cast
  members from the current show. Suggestions are ranked by cast overlap.
- Revisit up to five recent searches. Search history is stored in the browser's
  local storage.
- Show details, ratings, schedules, and cast are attributed to TVmaze; UK
  broadcasters and film credits use Wikidata. Missing identifiers and ambiguous
  person matches are disclosed rather than guessed.
- Search and lookup errors are shown in red beside the affected search field or
  output and announced to assistive technology.

## Generate and open the app

From the repository root, run:

```powershell
python "TV Show\create_tv_show_app.py"
```

Then open `TV Show\A seat at the bar.html` in a web browser. The generator uses only
the Python standard library; no package installation is needed.

## Application flow

```mermaid
flowchart TD
  subgraph build["Build time - Python"]
    config["config.json"]
    generator["create_tv_show_app.py<br/>Load and validate settings"]
    html["A seat at the bar.html<br/>Standalone page with embedded APP_CONFIG"]
    logger["tv_show_logging.py"]
    logFile["logs/tv_show.log<br/>Rotating file: DEBUG+; console: INFO+"]
    generatorTests["test_create_tv_show_app.py"]
    loggingTests["test_tv_show_logging.py"]

    config --> generator --> html
    generator -. "records run and failures" .-> logger
    generatorTests --> generator
    loggingTests --> logger
    logger --> logFile
  end

  subgraph browser["Browser runtime"]
    page["Open generated HTML"]
    init["Read APP_CONFIG<br/>Restore recent searches from localStorage"]
    start["Search last query or configured default"]
    action["Submit search, choose recent search,<br/>or click a suggestion"]
    search["searchShows(query)<br/>Abort prior request; save capped history"]
    tvSearch["TVmaze search API"]
    matches{"Any matching shows?"}
    noMatch["Show no-results or request error"]
    exact{"Exactly one exact title match?"}
    choices["Show matching choices"]
    select["Select a show"]
    detail["Load selected show"]
    tvShow["TVmaze show API<br/>Details and embedded cast"]
    loaded{"Show loaded?"}
    showError["Show load error"]
    render["Render show details, cast,<br/>schedule, network, and summary"]
    rating["Rating display<br/>Below 6: red/down; above 7: green/up;<br/>otherwise neutral"]
    broadcaster["Look up UK broadcaster"]
    wikidata["Wikidata SPARQL API"]
    castCredits["Find suggestions from up to 5 cast members"]
    tvmazeCredits["TVmaze cast-credit API"]
    rank["Rank by shared cast;<br/>show up to 6 suggestions"]
    expand{"Expand a cast profile?"}
    tvCredits["TVmaze TV credits and<br/>guest-episode counts"]
    filmIdentity["Match a person by IMDb ID or unique exact-name actor"]
    filmUnique{"Unique person match?"}
    filmCredits["Query verified Wikidata film credits"]
    filmUnverified["Show an error; hide unverified film credits"]
    creditView["Render other credits<br/>and guest appearance counts"]
    suggestions["Display show suggestions"]
    storage[("Browser localStorage<br/>last search + recent searches")]
  end

  html --> page --> init
  storage --> init --> start --> search
  action --> search
  search --> storage
  search --> tvSearch --> matches
  matches -- "No" --> noMatch
  matches -- "Yes" --> exact
  exact -- "Yes" --> detail
  exact -- "No or ambiguous" --> choices --> select --> detail
  detail --> tvShow --> loaded
  loaded -- "No" --> showError
  loaded -- "Yes" --> render
  render --> rating
  render --> broadcaster --> wikidata
  render --> castCredits --> tvmazeCredits --> rank --> suggestions
  suggestions --> action
  render --> expand
  expand -- "Yes" --> tvCredits --> creditView
  expand -- "Yes" --> filmIdentity --> filmUnique
  filmUnique -- "Yes" --> filmCredits --> creditView
  filmUnique -- "No" --> filmUnverified
```

Open the [HTML flowchart](./tv_show_app_flow.html) to view the rendered diagram.

## Python logging

`tv_show_logging.py` provides reusable logging for the generator, tests, and
Python dependencies. It records DEBUG and higher levels to the rotating
`TV Show\logs\tv_show.log` file, and INFO and higher levels to the console.
Use `log_test_result` to record test outcomes and `dependency_operation` around
dependency calls; failed operations are logged with their traceback and re-raised.
The library captures dependency loggers that use Python's standard logging and
propagate to the root logger. It does not capture browser-side JavaScript errors
or remote API activity from the generated HTML.

Run the Python tests with:

```powershell
python -m unittest discover -s "TV Show" -p "test_*.py"
```

This runs the config/generation and logging tests.

The app needs an internet connection to retrieve show and cast information.
Show data and TV credits come from [TVmaze](https://www.tvmaze.com/); UK channel
and film-credit lookups use [Wikidata](https://www.wikidata.org/). Wikidata
entries may be incomplete, and the app identifies channels and credits only
when they are listed there. TVmaze's public API does not provide per-episode
totals for regular cast, so the appearance counts are for guest credits only.
