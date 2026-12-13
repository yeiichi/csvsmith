import csv
import os
from uuid import UUID

import pytest
from smith_utils import compute_person_fingerprint

from csvsmith.cli import main


@pytest.fixture
def fingerprint_config(monkeypatch):
    key = bytes(range(32))
    version = "test-v1"
    monkeypatch.setenv("CSVSMITH_PERSON_FINGERPRINT_KEY", key.hex())
    monkeypatch.setenv("CSVSMITH_PERSON_FINGERPRINT_KEY_VERSION", version)
    return key, version


def _read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as csv_file:
        return list(csv.reader(csv_file))


def test_enrich_contacts_preserves_original_cells_and_adds_requested_fields(
    tmp_path, fingerprint_config
):
    source = tmp_path / "contacts.csv"
    destination = tmp_path / "enriched.csv"
    header = ["contact", "company", "address", "notes", "notes"]
    rows = [
        ["Hana Sato", "(株) Demo", " 東　京　都  千代田区１－２ ", "00123", 'quoted, "line"\nnext'],
        ["　", "", "Osaka　123", "00000", ""],
        ["Hana Sato", "", "", "", ""],
        ["Hana　Sato", "", "東 京 都 千代田区1-2", "", ""],
    ]
    with source.open("w", encoding="utf-8-sig", newline="") as csv_file:
        csv.writer(csv_file).writerows([header, *rows])
    original = source.read_bytes()

    assert main([
        "enrich-contacts", str(source), "-o", str(destination),
        "--company-column", "company", "--address-column", "address",
        "--name-column", "contact", "--name-order", "given-first",
    ]) == 0

    assert source.read_bytes() == original
    key, version = fingerprint_config
    fingerprint = compute_person_fingerprint(
        rows[0][0], rows[0][2], secret_key=key, key_version=version, order="given-first"
    )
    output = _read_csv(destination)
    first_id, duplicate_id = output[1][-3], output[4][-3]
    assert UUID(first_id).version == UUID(duplicate_id).version == 4
    assert first_id != duplicate_id
    assert output == [
        [*header, "clean_company_name", "normalized_address", "prefecture",
         "person_id", "person_fingerprint", "person_fingerprint_key_version"],
        [*rows[0], "株式会社Ｄｅｍｏ", "東 京 都 千代田区1-2", "東京都", first_id,
         fingerprint.digest, version],
        [*rows[1], "", "Osaka 123", "", "", "", ""],
        [*rows[2], "", "", "", "", "", ""],
        [*rows[3], "", "東 京 都 千代田区1-2", "東京都", duplicate_id,
         fingerprint.digest, version],
    ]


def test_enrich_contacts_refreshes_profile_and_rotates_key(tmp_path, monkeypatch, fingerprint_config):
    source = tmp_path / "contacts.csv"
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    source.write_text("name,address\nHana Sato,Tokyo\nTaro Yamada,Kyoto\n", encoding="utf-8")
    options = ["--name-column", "name", "--address-column", "address"]
    assert main(["enrich-contacts", str(source), "-o", str(first), *options]) == 0

    header, updated, incomplete = _read_csv(first)
    updated[1] = "大阪府 大阪市"
    incomplete[1] = ""
    with first.open("w", encoding="utf-8-sig", newline="") as csv_file:
        csv.writer(csv_file).writerows([header, updated, incomplete])

    key, version = bytes(reversed(fingerprint_config[0])), "test-v2"
    monkeypatch.setenv("CSVSMITH_PERSON_FINGERPRINT_KEY", key.hex())
    monkeypatch.setenv("CSVSMITH_PERSON_FINGERPRINT_KEY_VERSION", version)
    assert main([
        "enrich-contacts", str(first), "-o", str(second), *options, "--refresh-identity",
    ]) == 0

    fingerprint = compute_person_fingerprint(*updated[:2], secret_key=key, key_version=version)
    assert _read_csv(second) == [
        header,
        [*updated[:2], "大阪府 大阪市", "大阪府", updated[-3], fingerprint.digest, version],
        [*incomplete[:2], "", "", incomplete[-3], "", ""],
    ]


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("CSVSMITH_PERSON_FINGERPRINT_KEY", None),
        ("CSVSMITH_PERSON_FINGERPRINT_KEY", "invalid hex"),
        ("CSVSMITH_PERSON_FINGERPRINT_KEY", "00" * 31),
        ("CSVSMITH_PERSON_FINGERPRINT_KEY_VERSION", "  "),
    ],
)
def test_enrich_contacts_requires_fingerprint_configuration(
    tmp_path, monkeypatch, capsys, fingerprint_config, variable, value
):
    if value is None:
        monkeypatch.delenv(variable)
    else:
        monkeypatch.setenv(variable, value)
    source = tmp_path / "contacts.csv"
    source.write_text("name,address\nHana Sato,Tokyo\n", encoding="utf-8")

    assert main([
        "enrich-contacts", str(source), "--name-column", "name", "--address-column", "address",
    ]) == 1
    error = capsys.readouterr().err
    assert variable in error
    if value == "invalid hex":
        assert value not in error
    assert set(tmp_path.iterdir()) == {source}


def test_enrich_contacts_rejects_legacy_digest_on_refresh(tmp_path, capsys, fingerprint_config):
    source = tmp_path / "contacts.csv"
    source.write_text(f"name,address,person_id\nHana Sato,Tokyo,{'a' * 64}\n", encoding="utf-8")
    destination = tmp_path / "enriched.csv"
    destination.write_text("existing output\n", encoding="utf-8")

    assert main([
        "enrich-contacts", str(source), "-o", str(destination), "--name-column", "name",
        "--address-column", "address", "--refresh-identity",
    ]) == 1
    assert "person_id must be a UUIDv4" in capsys.readouterr().err
    assert destination.read_text(encoding="utf-8") == "existing output\n"
    assert set(tmp_path.iterdir()) == {source, destination}


def test_enrich_contacts_splits_names_without_an_address(tmp_path):
    source = tmp_path / "contacts.csv"
    source.write_text(
        'Name\n太郎　山田\nマグロ子 インド 太平洋 遠洋\n山田太郎\n""\nHana Sato\n',
        encoding="utf-8",
    )

    assert main([
        "enrich-contacts", str(source), "--split-name-column", "Name",
        "--name-order", "given-first",
    ]) == 0

    assert _read_csv(tmp_path / "contacts.enriched.csv") == [
        ["Name", "family_name", "middle_name", "given_name", "name_parse_warnings"],
        ["太郎　山田", "山田", "", "太郎", ""],
        ["マグロ子 インド 太平洋 遠洋", "遠洋", "インド 太平洋", "マグロ子", "many parts"],
        ["山田太郎", "山田太郎", "", "", "single token"],
        ["", "", "", "", "empty input"],
        ["Hana Sato", "Sato", "", "Hana", "ambiguous order"],
    ]


@pytest.mark.parametrize(
    ("flag", "column", "added_columns"),
    [
        ("--company-column", "会社名", ["clean_company_name"]),
        ("--address-column", "住所", ["normalized_address", "prefecture"]),
    ],
)
def test_enrich_contacts_supports_selected_columns_on_header_only_csv(
    tmp_path, flag, column, added_columns
):
    source = tmp_path / "contacts.csv"
    source.write_bytes("会社名,住所\n".encode("cp932"))
    destination = tmp_path / "contacts.enriched.csv"

    assert main(["enrich-contacts", str(source), flag, column, "--encoding", "cp932"]) == 0
    assert destination.read_bytes().startswith(b"\xef\xbb\xbf")
    assert _read_csv(destination) == [["会社名", "住所", *added_columns]]


@pytest.mark.parametrize(
    ("input_text", "options", "error"),
    [
        ("company\n", [], "Select at least one"),
        ("company\n", ["--name-column", "company"], "requires --address-column"),
        ("", ["--company-column", "company"], "header row"),
        ("contact\n", ["--company-column", "company"], "Column not found"),
        ("company,company\n", ["--company-column", "company"], "occurs more than once"),
        ("company,clean_company_name\n", ["--company-column", "company"], "already exist"),
        ("Name,family_name\n", ["--split-name-column", "Name"], "already exist"),
        ("company\nDemo\nextra,field\n", ["--company-column", "company"], "line 3"),
    ],
)
def test_enrich_contacts_reports_invalid_input_without_replacing_output(
    tmp_path, capsys, input_text, options, error
):
    source = tmp_path / "contacts.csv"
    source.write_text(input_text, encoding="utf-8")
    destination = tmp_path / "enriched.csv"
    destination.write_text("existing output\n", encoding="utf-8")

    assert main(["enrich-contacts", str(source), "-o", str(destination), *options]) == 1
    assert error in capsys.readouterr().err
    assert destination.read_text(encoding="utf-8") == "existing output\n"
    assert set(tmp_path.iterdir()) == {source, destination}


def test_enrich_contacts_rejects_output_linked_to_input(tmp_path, capsys):
    source = tmp_path / "contacts.csv"
    source.write_text("company\nDemo\n", encoding="utf-8")
    destination = tmp_path / "enriched.csv"
    os.link(source, destination)

    assert main([
        "enrich-contacts", str(source), "-o", str(destination), "--company-column", "company",
    ]) == 1
    assert "separate file" in capsys.readouterr().err
    assert source.samefile(destination)
    assert source.read_text(encoding="utf-8") == "company\nDemo\n"
