# Phase 6 external-source follow-up

This follow-up runs the existing retrieval comparison on a larger corpus fetched directly from the Wikidata Query Service and the official NASA Apollo 8 Earthrise photograph.

## Run

```bash
python -m pip install Pillow==11.1.0
python -m unittest discover -s Phase_6/tests -v
python Phase_6/external_retrieval_experiment.py --repeats 25
```

The runner requires network access to Wikidata and NASA. It fails closed if fewer than 100 unique triples are returned or the image is not a supported JPEG. It writes `Phase_6/output/phase6_external_report.json`.

## Independent inputs and rights

- Knowledge source: Wikidata Query Service, query of country statements for direct properties P36 (capital), P30 (continent), P37 (official language), and P38 (currency), capped at 1,200 result rows. Exact query-response bytes are retained in the generated capsule snapshot hash and size.
- Image: [Apollo 8’s Iconic Earthrise](https://science.nasa.gov/resource/apollo-8s-iconic-earthrise/), credit NASA/Bill Anders, historical date December 24, 1968. The runtime asset is hosted by NASA at `https://assets.science.nasa.gov/dynamicimage/assets/science/psd/solar/2023/09/a/as08-14-2383-1.jpg`. NASA provides original and highest-resolution JPEG downloads on the source page. General NASA media-use guidance is [here](https://www.nasa.gov/nasa-brand-center/images-and-media/); page-specific third-party notices, if any, take precedence. No NASA endorsement is implied.
- The image is downloaded at runtime and its byte length, dimensions, and SHA-256 are recorded. No image binary is committed to this repository.

## Interpretation

The runner uses the existing Phase 6 methods unchanged: numeric ID, graph, flat synthetic canvas, seeded-random address, synthetic forest, random forest, natural-image address, and natural-image forest. Each source claim has an evidence record linked to a JSON excerpt representing the exact Wikidata result row. Exact positive/negative queries are generated deterministically.

This is machine-only exact structured-ID retrieval. Wikidata is one structured source, not independent multi-source corroboration; imported statements are not independently fact-checked. The image features are non-semantic patch statistics used as addresses. The experiment does not establish factual truth, natural-language understanding, semantic image recognition, lossless text compression, or that image patterns encode claim meaning.

The six-claim Phase 3 synthetic result remains separately preserved. Do not pool the two corpora when reporting results.
