# Station State

[Open the public station desk](https://harsh23kashyap.github.io/station-state/) · [Read the findings](FINDINGS.md) · [Inspect the protocol](PROTOCOL.json)

A saved-case assumption desk after Kabra, Belavina and Girotra’s *Bike-Share Systems: Accessibility and Availability* (INSEAD working paper 2015/08/TOM, January 26, 2015).

Inspect an authored eight-station network, compare six calculations, review twelve prospectively selected conditional audits, and export a complete saved case with a separate personal note. All review storage stays in your browser.

Across 216 prespecified correlated, nonzero-shock cases, local conditional weighting reduced mean absolute station-choice error by **0.0252 percentage points** relative to the normalized source-inspired approximation. The absolute effect is small. This finite authored census uses known probabilities; it does not reproduce Paris field demand, improve a fitted estimator or establish a population effect. Exact conditional mixtures are oracle identities. The secondary literal raw score is not a normalized probability.

## Run locally

Use Python 3.14.7 and NumPy 2.4.4:

```sh
python -m pip install -r requirements.txt
python verify_release.py
python check_site_data.py
python -m http.server 8000 --directory site
```

Open http://localhost:8000.

## Reproduce all 384 systems

```sh
python run_study.py fresh-run
python check_study.py fresh-run
python compare_fresh.py fresh-run
```

The scalar checker independently recomputes the frozen model; it does not import the vectorized runner. The comparison checks the full output structure and exact categories, using the original protocol’s absolute numeric tolerance. Local repeat outputs were byte-identical; cross-platform numerical comparison is recorded separately by CI. Choose a new output directory for every run; the runner refuses to overwrite an existing one.

The original protocol and amendment preceded the first outcomes. `SCIENTIFIC_SEAL.json` protects their bytes, the implementation and the original saved evidence. `FINDINGS.md` describes the design, results and limitations. `WEBSITE_RELEASE.json` binds every runtime file.

## Source boundary

The [2015 working paper](https://sites.insead.edu/facultyresearch/research/doc.cfm?did=55916) was read in full, including its figures and tables. The final 2020 journal text was not accessible and is not silently substituted. Original field data, fitted residuals and estimation code were not acquired. No source PDF is redistributed. The source-inspired normalized approximation and the displayed-equation raw-score diagnostic are explicitly separated in the application.

## Interface verification

Native browser checks covered case/station/origin selection, search and empty recovery, pagination, notes/save/reload/clear/undo, actual JSON and static HTML downloads, source/style editor recovery, text scaling and deliberate404/checksum error recovery. Desktop, phone and tablet application fit was inspected. Named light/dark contrast tokens were measured. These checks are not a spoken screen-reader, exhaustive rendered-contrast or external usability audit. OS reduced-motion emulation and every interruption timing remain manual coverage gaps; the explicit static motion-off fallback is available.

The editor changes introductory presentation copy locally; it does not modify saved scientific cases. Static snapshots disable controls and contain no application scripts.
