# Building the ledger

You need Linux or macOS, Python 3.12 or newer, [uv](https://docs.astral.sh/uv/) and `unzip`.

## Try one month

Before you download the full archive, try the pipeline on one month:

```bash
uv sync
uv run healthcare-ledger smoke        # or `make smoke`
```

`smoke` does these steps, all in `data/smoke/`:

1. It downloads the newest zip in `releases/sources.csv` into `data/smoke/raw` (about 1.2 GB) and checks its sha256.
2. It loads the zip into a warehouse.
3. It validates the warehouse and verifies it against the zip.
4. It exports the warehouse and reads the export back.

The run needs about 15 GB of free disk. If you run it again, it keeps the zip and builds the rest again. To use a different month, add `--snapshot YYYYMMDD`.

By default, DuckDB uses up to 80% of RAM. On a smaller computer, add `--memory 8GB --threads 4` (or `make smoke MEMORY=8GB THREADS=4`). The run then takes about ten minutes.

## Full build

```bash
uv sync
uv run healthcare-ledger download     # get the recorded zips into data/raw, sha256-checked
uv run healthcare-ledger load         # build data/warehouse/nppes.duckdb (hours for the full archive)
uv run healthcare-ledger validate     # SCD invariants, snapshot reconstruction, privacy rules
uv run healthcare-ledger export --csv # write export/
uv run healthcare-ledger load --source-name ppef  # optional: Medicare PPEF quarters in data/ppef -> data/warehouse/ppef.duckdb
uv run healthcare-ledger load --source-name pos   # optional: Provider of Services quarters in data/pos -> data/warehouse/pos.duckdb
uv run healthcare-ledger load --source-name ownership           # optional: All Owners releases in data/ownership
uv run healthcare-ledger load --source-name doctors_clinicians  # optional: Doctors and Clinicians archive files in data/dac
```

The `Makefile` has one target for each command. To add one month to the panel and make a release, use `make monthly`. [MAINTAINING.md](MAINTAINING.md) is the runbook.

## Add a source from a different package

A different installed package can add a source under the `healthcare_ledger.sources` entry point (see `src/healthcare_ledger/sources/__init__.py`). The commands `download`, `load`, `validate` and `status` then include that source. The release never includes such a source, because the export uses only the versioned sources above.
