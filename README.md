# healthcare-ledger: what the provider registries used to say

[![tests](https://github.com/nathansutton/healthcare-ledger/actions/workflows/test.yml/badge.svg)](https://github.com/nathansutton/healthcare-ledger/actions/workflows/test.yml)

This is one home health agency in Illinois.

```
effective_date  end_date    practice_address_1         practice_city
2008-11-10      2009-03-08  5940 W. Touhy Avenue       Niles
2009-03-08      2010-01-11  5940 W. TOUHY AVENUE       NILES
2010-01-11      2011-04-11  2121 WEST ARMY TRAIL ROAD  ADDISON
2011-04-11      2012-05-14  7301 N LINCOLN AVE         LINCOLNWOOD
...
2020-10-11      2021-11-07  2815 FORBS AVE STE 107     HOFFMAN ESTATES
2021-11-07      2025-02-09  33 W HIGGINS RD STE 650    SOUTH BARRINGTON
2025-02-09      NULL        33 W HIGGINS RD STE 650    SOUTH BARRINGTON
```

It moved eight times across seven towns. The file CMS publishes today only has the last address.

healthcare-ledger stacks up the old files and keeps every version of every record, with the dates CMS showed it. It covers 9.95 million NPIs back to November 2007, plus Medicare enrollments, facilities and their owners.

## What's in it

| Source | What it lists | Files |
|---|---|---|
| NPPES | every NPI | 199, mostly monthly, 2007-11-12 to 2026-12-13 |
| Medicare PPEF | fee-for-service enrollments, and which groups a clinician bills through | 43 quarters, 2016-02-01 to 2026-09-29 |
| Provider of Services | certified hospitals, nursing homes, home health agencies and other facilities | 38, 2011-12-31 to 2026-09-30, quarterly from 2019 |
| Enrollments and All Owners | who owns hospitals, nursing homes, home health agencies, hospices, FQHCs and RHCs | 54 CMS releases, 2022-09-20 to 2026-11-12 |
| Doctors and Clinicians | clinicians, their groups and their hospital affiliations | 2014 to 2022 |

They join on NPI, CCN and the Medicare enrollment id. [Tables](docs/TABLES.md) has every table and how to query it.

## Get the data

**Not published yet.** The first release will go on Zenodo as Parquet and CSV, and its DOI will go here. Until then you have to [build it](#build-it-yourself).

Once it is up, you won't need this package. Download `parquet_provider.zip` (about 2.2 GB), unzip it, and open [DuckDB](https://duckdb.org/docs/installation/) in the same folder. This is the query behind the table above:

```sql
-- 14 rows
SELECT effective_date, end_date, practice_address_1, practice_city
FROM read_parquet('parquet/provider/*/*.parquet', hive_partitioning = true)
WHERE npi = '1205089596' ORDER BY effective_date;
```

For the registry as it stood on any day, keep the rows where `effective_date` is on or before that day and `end_date` is after it or NULL. [Reading a release](docs/TABLES.md#reading-a-release) covers the other tables, checksums and Python.

## Why

CMS publishes these registries as full files and takes the old ones down. In December 2026 its site had two months of NPPES. [NBER](https://www.nber.org/research/data/npinppes-cumulative-collection-preliminary) keeps the older monthly files, but that leaves you with 199 zips of about a gigabyte each at the recent end, and column layouts that changed along the way.

Here they are one table. If you don't trust it, `verify` rebuilds a month from the table and compares it with the original zip, row by row. [`releases/`](releases/) has the URL and sha256 of every file that went in.

## Why not

You only need to look up an NPI today. The [CMS registry](https://npiregistry.cms.hhs.gov/) does that, and it's free.

You need claims, prices or patients. None of that is in here.

You need the date something really happened. These are the dates CMS showed a change, and plenty of providers update their records late. Before April 2011 there are only 11 files, so a date can be off by up to a year.

You want to count versions as events. CMS upper-cased nearly everyone's name in 2009, and dropped the group taxonomy for one month in October 2026. Both made new versions of records that hadn't changed. The [limits](docs/TABLES.md#limits) are worth reading before you count anything.

## Build it yourself

You need Linux or macOS, Python 3.12+, [uv](https://docs.astral.sh/uv/) and `unzip`. Start with one month, which takes a 1.2 GB download and about 15 GB of disk:

```bash
uv sync
uv run healthcare-ledger smoke
```

The full archive takes hours and about 150 GB. [Building the ledger](docs/BUILDING.md) covers it.

## Documentation

- [Tables](docs/TABLES.md): every table, its key, example queries and the known limits.
- [Building the ledger](docs/BUILDING.md): the one-month trial, the full build and adding your own source.
- [Methodology](docs/METHODOLOGY.md): how versions are made, what gets removed for privacy, and the oddities of each CMS file.
- [Maintaining](docs/MAINTAINING.md): the monthly update and how a release gets out.
- [Getting started notebook](examples/getting-started/): a tour of the export with the output saved.

Found something wrong in the data? [Tell us](https://github.com/nathansutton/healthcare-ledger/issues/new?template=data-problem.yml).

The code is Apache 2.0. The data is [CC0](https://creativecommons.org/publicdomain/zero/1.0/); please cite the release id and CMS.
