# Semi Social Cards

Turn a semiconductor process explanation into a portrait HTML social card whose claims link back to their source evidence. The offline Python renderer checks that elements stay inside the editorial safe margin and that every evidence ID resolves.

## Synthetic preview

The [example input](examples/card.json) produces a **1080 × 1350** trial-lot card with three process steps:

1. Prepare wafer.
2. Deposit test film.
3. Measure thickness.

The takeaway is “Compare thickness across wafer sites.” The example marks the claims with evidence ID **D1** and lists its link beneath the card. The example uses fictional content.

## Render a card

```sh
python -m unittest -v
python cards.py examples/card.json preview.html
```

Open `preview.html` in a browser. The example is synthetic. The CLI handles local JSON and HTML. Production credentials, logos, provider integrations and publishing workflows are outside this extract. Requires Python 3.10+.

## License

MIT. See [LICENSE](LICENSE).
