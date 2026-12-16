# Semi Social Cards

An offline HTML renderer extracted from a semiconductor editorial workflow. A card scene uses normalized regions, an editorial safe margin and evidence IDs. Source links appear below the 1080 × 1350 composition for review.

```sh
python -m unittest -v
python cards.py examples/card.json preview.html
```

Open `preview.html` in a browser. The example is synthetic. The CLI handles local JSON and HTML. Production credentials, logos, provider integrations and publishing workflows are outside this extract. Requires Python 3.10+.
