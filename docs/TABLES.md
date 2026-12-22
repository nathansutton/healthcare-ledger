# Tables

Each table shows one type of record that a registry describes. The tables do not copy the CMS file layout:

- One table holds one type of record, from all the CMS files that contain it.
- Codes are decoded where a researcher must otherwise look them up.

Each table is a view over the version tables of the load, one for each CMS file. The version tables stay in the warehouse as the record of each file ([METHODOLOGY.md](METHODOLOGY.md) section 4a).

| Table | Grain | Notes |
|---|---|---|
| `provider` | NPI × version | the NPPES record of a clinician or organization: `entity_type` (`individual`, `organization`), `primary_taxonomy_code`, names, addresses, dates |
| `provider_taxonomy` | NPI × version × slot | up to 15 taxonomies with license and state, primary first |
| `provider_practice_location`, `provider_other_name` | NPI × version × row | secondary practice locations and organization other names, since July 2018 |
| `provider_endpoint` | NPI × version × row | electronic endpoints (Direct addresses, FHIR servers), since March 2019 |
| `medicare_enrollment` | enrollment id × version | Medicare fee-for-service enrollments (PECOS, the public PPEF file), quarterly from February 2016, with `enrollee_type` (`individual`, `organization`); optional |
| `medicare_practice_location`, `medicare_reassignment`, `medicare_secondary_specialty`, `medicare_additional_npi` | enrollment id × version × row | the practice locations of an enrollment, the groups to which it reassigns its benefits, its other specialties and its other NPIs |
| `facility` | CCN × version | every Medicare- or Medicaid-certified hospital, nursing home, home health agency, hospice, dialysis facility and clinic (Provider of Services), annual from December 2011, quarterly from 2019, with `facility_type` and `active`; optional |
| `medicare_facility_enrollment`, `medicare_facility_owner` | enrollment id × version (× row) | the Medicare enrollments of facilities and their owners (Enrollments and All Owners files), from 2022, with `facility_type`; optional |
| `doctors_clinicians` | NPI × version × row | clinicians with their groups, practice addresses and hospital affiliations (Doctors and Clinicians files), 2014 to 2022; optional |
| `snapshots`, `medicare_snapshots`, `pos_snapshots` | file | counts and content fingerprints of each monthly NPPES file and each quarter |
| `data_dictionary` | column | type, CMS header and notes for each column |
| `privacy_audit` | column | rows scanned for formatted SSNs and EINs and nine-digit numbers, and the verdict |

Each table starts with these columns:

- its key: `npi`, `enrollment_id` or `ccn`
- `effective_date`: the first date of the version (inclusive)
- `end_date`: the date the version stopped (exclusive; NULL while the version is current)
- `close_reason`: `changed` or `absent`

The dates are the dates of the CMS files: the as-of dates for NPPES, the extract dates for the PPEF, and the last day of the quarter for POS. If a table has more than one row for each key, it holds all the rows of the version.

The `medicare_*` tables make the same history from the quarterly CMS [Medicare Fee-For-Service Public Provider Enrollment](https://data.cms.gov/provider-characteristics/medicare-provider-supplier-enrollment/medicare-fee-for-service-public-provider-enrollment) files, from 2016. Their key is the PECOS enrollment id. Use `medicare_enrollment.npi` to join them to `provider` ([METHODOLOGY.md](METHODOLOGY.md) section 6). A release includes them only if the maintainer loaded the quarters (`load --source-name ppef`).

`facility` makes the same history from the quarterly CMS [Provider of Services](https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities/provider-of-services-file-quality-improvement-and-evaluation-system) files. It lists each certified facility with its address, type, certification and termination dates, ownership, beds, staff and services. Its key is the CMS Certification Number (`ccn`). Since the end of 2023, CMS moves provider types from its old certification system (QIES) to a new system (iQIES), and publishes one file for each system. `facility` does these things ([METHODOLOGY.md](METHODOLOGY.md) section 7):

- It follows a CCN from one file to the other.
- It uses the same type names for the two files (`facility_types.csv`).
- It keeps the file of each version in `pos_file`.

`facility` is optional, as are the Medicare tables (`load --source-name pos`).

```python
import healthcare_ledger
con = healthcare_ledger.connect("export")    # a view per table, Parquet read lazily
con.sql("SELECT entity_type, count(*) FROM provider WHERE end_date IS NULL GROUP BY 1")
# with POS loaded: SELECT facility_type, count(*) FROM facility WHERE end_date IS NULL AND active GROUP BY 1
```

```sql
-- the registry as CMS published it on 2019-01-13 (5,844,727 providers in the 2026-12-13 build)
SELECT count(*) FROM read_parquet('export/parquet/provider/*/*.parquet', hive_partitioning = true)
WHERE effective_date <= DATE '2019-01-13' AND (end_date IS NULL OR end_date > DATE '2019-01-13');

-- every version of Banner Health Services, Inc. since 2007: 11 rows in the 2026-12-13 build
SELECT effective_date, end_date, practice_address_1, practice_city, practice_state
FROM read_parquet('export/parquet/provider/*/*.parquet', hive_partitioning = true)
WHERE npi = '1144225327' ORDER BY effective_date;
```

Each table is a directory under `parquet/`, partitioned by `effective_year` (hive partitions). Thus `read_parquet('export/parquet/<table>/*/*.parquet', hive_partitioning = true)` reads each table without the package.

Each export has a `README.md` with a worked example and recipes for DuckDB, Python, R and Stata. It also has `CITATION.cff`, `data_dictionary.csv`, `snapshots.csv`, `privacy_audit.csv`, `SHA256SUMS` and `manifest.json`. The exporter writes `manifest.json` last. If `manifest.json` is not there, the export is not complete.

## Reading a release

1. Download `README.md`, `manifest.json`, `SHA256SUMS`, `data_dictionary.csv`, `snapshots.csv` and `parquet_provider.zip` into one empty folder.
2. Unzip `parquet_provider.zip` in that folder.
3. When you need another table, download its `parquet_<table>.zip` into the same folder and unzip it. For example, `provider_taxonomy` is 0.4 GB. The full release is about 3.5 GB.
4. To check the files, run `sha256sum -c --ignore-missing SHA256SUMS`. On Windows, run `certutil -hashfile <file> SHA256`.

If you get `IO Error: No files found that match the pattern "parquet/provider/*/*.parquet"`, DuckDB is not in the folder with the unzipped files. Go to that folder and run the query again.

To read the data from Python, run `pip install git+https://github.com/nathansutton/healthcare-ledger`. Then `healthcare_ledger.connect("<that folder>")` gives one view for each table. If you query a table that you did not download, the error tells you which zip to get.

The `README.md` of the release has recipes for DuckDB, Python, R and Stata.

To cite the data, use the release id. It is in `manifest.json` and in the title of the Zenodo record. Do not cite the concept DOI, because it moves to each new release.

## Monthly files

`export --monthly-files` (or `make export MONTHLY_FILES=1`) also writes the data as a monthly panel: `parquet/provider_monthly/provider_YYYY-MM.parquet`.

- There is one file for each snapshot, with one row for each NPI in the CMS file of that month.
- The files use the wide CMS layout, without the 200 other-identifier columns.
- Each file is the as-of query over the version table.

The files are large: 0.3 to 0.8 GB for each month, and about 100 GB for the full history. Thus you must ask for them, and they are Parquet only.

## How NPPES becomes a panel

Each month, CMS publishes a full copy of the NPI registry and keeps only the latest copy. The `nppes` source reads an archive of the monthly files and makes an SCD Type 2 panel:

- The panel has one row for each NPI and version, with the first and last dates that CMS showed that version.
- A change in any published CMS column makes a new version.
- When an NPI leaves the file, its last version closes with `close_reason = 'absent'`.

Privacy rules ([METHODOLOGY.md](METHODOLOGY.md) section 2a):

- The loader removes tax ids and SSNs before it calculates the hashes.
- The release does not include the 50 "Other Provider Identifier" slots or the EIN columns, which are always blank.
- The exporter scans each export for tax ids and SSNs before the release.

## Limits

- The archive has 199 files, from 2007-11-12 to 2026-12-13.
- The files are monthly from April 2011, except May 2013.
- Before April 2011 there are 11 files, two to five for each year. Thus a change in those years can be up to a year older than its `effective_date`.
- CMS made some edits to the full file, for example upper-case names in April 2009. These edits make a new version for almost all providers.
- The October 2026 file has no values in the `taxonomy_group_*` columns. The values came back in November 2026. This makes two extra versions for approximately 1.1 million providers.
- Cosmetic edits, for example `ST. LOUIS` to `ST LOUIS`, also make versions.
