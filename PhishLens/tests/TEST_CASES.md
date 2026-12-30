# PhishLens test cases

From the project directory, run `python -m unittest discover -v` after installing its requirements.

## Automated coverage

All sample expectations are checked, normal fixtures have no indicators, score is bounded, missing input raises an error, reports exclude sender metadata and exports do not overwrite prior output.

`tests/test_lookalike.py` covers each look-alike trick, ordinary and trusted domains that must not match, malformed punycode, labels without a scheme, configurable weights and report privacy.

The tests use the packaged synthetic input files and temporary output directories where appropriate. Results are computed by the analyzer; expected values are assertions, not application responses.

## Interactive verification

1. Run `python main.py`, select option 1 and accept the packaged sample.
2. Open each analysis view; check labels, displayed counts and return to menu.
3. Select export and confirm; inspect the new report directory.
4. Attempt to load a non-existent file; verify that a clear error is shown.
5. Load `data/samples/review_required/lookalike-link.eml`, open Review URLs and check that the finding names `example.com`.
6. Exit using the menu.

Batch test: `python main.py --sample --export` should produce an analysis summary and a unique report directory.
