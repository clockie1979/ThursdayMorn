# TV Show Finder

TV Show Finder is a small, browser-based app for looking up TV shows. The Python
script generates the standalone `tv_show_app.html` file in the same folder.

## Features

- Search the TVmaze catalogue and view show details, original broadcast time,
  rating, network, and cast profiles.
- Check Wikidata for a UK TV channel; the app says when one is not listed.
- Expand a cast profile to load that person's other TV and film credits.
- Get up to six show suggestions based on cast overlap with up to five cast
  members from the current show. Suggestions are ranked by cast overlap.
- Revisit up to five recent searches. Search history is stored in the browser's
  local storage.

## Generate and open the app

From the repository root, run:

```powershell
python "TV Show\create_tv_show_app.py"
```

Then open `TV Show\tv_show_app.html` in a web browser. The generator uses only
the Python standard library; no package installation is needed.

The app needs an internet connection to retrieve show and cast information.
Show data and TV credits come from [TVmaze](https://www.tvmaze.com/); UK channel
and film-credit lookups use [Wikidata](https://www.wikidata.org/). Wikidata
entries may be incomplete, and the app identifies channels and credits only
when they are listed there.
