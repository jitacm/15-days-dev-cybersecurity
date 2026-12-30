# PacketScope test cases

From the project directory, run `python -m unittest discover -v` after installing its requirements.

## Automated coverage

Validate 30 packets and five protocol groups of six each; assert totals agree across buckets/conversations; flag the burst; reject invalid captures and threshold; create four PNG charts and preserve input bytes.

The tests use the packaged synthetic input files and temporary output directories where appropriate. Results are computed by the analyzer; expected values are assertions, not application responses.

## Interactive verification

1. Run `python main.py`, select option 1 and accept the packaged sample.
2. Open each analysis view; check labels, displayed counts and return to menu.
3. Select export and confirm; inspect the new report directory.
4. Attempt to load a non-existent file; verify that a clear error is shown.
5. Exit using the menu.

Batch test: `python main.py --sample --export` should produce an analysis summary and a unique report directory.
