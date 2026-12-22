"""The exported files are scanned once more on disk."""

import duckdb

from healthcare_ledger.core import privacy


def test_audit_catches_what_the_warehouse_checks_cannot(tmp_path):
    # a table written by a buggy export: the warehouse was clean, the file is not
    out = tmp_path / "export"
    (out / "parquet").mkdir(parents=True)
    con = duckdb.connect()
    con.execute(f"""COPY (SELECT '1000000001' AS npi, 'ACME 123-45-6789' AS org_name, '606111234' AS postal_code,
                         '123456789' AS license_number, 'NY' AS license_state, DATE '2020-01-01' AS effective_date)
                    TO '{out}/parquet/provider.parquet'""")
    rows = {(r.table, r.column): r for r in privacy.audit(out)}
    assert rows[("provider", "org_name")].status == "FAIL" and rows[("provider", "org_name")].ssn_formatted == 1
    assert rows[("provider", "postal_code")].status == "exempt" and rows[("provider", "postal_code")].nine_digit == 1
    assert rows[("provider", "license_number")].status == "FAIL"
    assert sorted(privacy.failures(list(rows.values()))) == [
        "privacy audit: provider.license_number: 1 row(s) hold a possible SSN or tax id",
        "privacy audit: provider.org_name: 1 row(s) hold a possible SSN or tax id"]
