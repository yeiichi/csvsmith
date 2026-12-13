from __future__ import annotations

import csv
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from smith_utils import (
    NameOrder,
    PersonFingerprint,
    UserAccountIdentity,
    create_user_identity,
    parse_japanese_name,
)
from smith_utils.address import extract_prefecture
from smith_utils.com_name_cleaner import normalize_name


_ADDRESS_COLUMNS = ("normalized_address", "prefecture")
_IDENTITY_COLUMNS = ("person_id", "person_fingerprint", "person_fingerprint_key_version")


def _column_index(header: list[str], column: str | None) -> int | None:
    if column is None:
        return None
    if column not in header:
        raise ValueError(f"Column not found in CSV header: {column!r}")
    if header.count(column) > 1:
        raise ValueError(f"Column occurs more than once in CSV header: {column!r}")
    return header.index(column)


def _identity_values(
    name: str,
    address: str,
    *,
    existing: tuple[str, str, str],
    secret_key: bytes | bytearray,
    key_version: str,
    order: NameOrder,
    line: int,
) -> tuple[str, str, str]:
    person_id, digest, previous_key_version = existing
    if person_id:
        try:
            is_uuid4 = UUID(person_id).version == 4
        except ValueError:
            is_uuid4 = False
        if not is_uuid4:
            raise ValueError(f"person_id must be a UUIDv4 in record ending at line {line}.")

    if not name.strip() or not address.strip():
        return person_id, "", ""

    if person_id:
        identity = UserAccountIdentity(person_id, PersonFingerprint(digest, previous_key_version))
        identity = identity.with_updated_profile(
            name, address, secret_key=secret_key, key_version=key_version, order=order
        )
    else:
        identity = create_user_identity(
            name, address, secret_key=secret_key, key_version=key_version, order=order
        )
    return identity.user_id, identity.fingerprint.digest, identity.fingerprint.key_version


def enrich_contacts_csv(
    input_path: Path | str,
    output_path: Path | str,
    *,
    company_column: str | None = None,
    address_column: str | None = None,
    name_column: str | None = None,
    split_name_column: str | None = None,
    name_order: NameOrder = "family-first",
    encoding: str = "utf-8-sig",
    fingerprint_key: bytes | bytearray | None = None,
    fingerprint_key_version: str | None = None,
    refresh_identity: bool = False,
) -> None:
    """Copy a CSV and enrich selected contact fields.

    Identity enrichment requires a dedicated 32-byte ``fingerprint_key`` and a
    nonblank ``fingerprint_key_version``. Set ``refresh_identity`` to reuse the
    UUIDv4 values in an existing ``person_id`` column while updating fingerprints.
    """
    if name_column is not None and address_column is None:
        raise ValueError("--name-column requires --address-column to enrich identities.")
    if refresh_identity and name_column is None:
        raise ValueError("--refresh-identity requires --name-column and --address-column.")
    if name_column is not None:
        if not isinstance(fingerprint_key, (bytes, bytearray)) or len(fingerprint_key) != 32:
            raise ValueError("Identity enrichment requires a 32-byte fingerprint key.")
        if not isinstance(fingerprint_key_version, str) or not fingerprint_key_version.strip():
            raise ValueError("Identity enrichment requires a nonblank fingerprint key version.")
    if company_column is None and address_column is None and split_name_column is None:
        raise ValueError(
            "Select at least one of --company-column, --address-column, or --split-name-column."
        )

    source = Path(input_path)
    destination = Path(output_path)
    if source.resolve() == destination.resolve() or (
        destination.exists() and source.samefile(destination)
    ):
        raise ValueError("The output path must refer to a separate file.")

    temporary_path = None
    try:
        with source.open(encoding=encoding, newline="") as infile:
            reader = csv.reader(infile, strict=True)
            header = next(reader, [])
            if not header:
                raise ValueError("The input CSV must have a header row.")

            company_index = _column_index(header, company_column)
            address_index = _column_index(header, address_column)
            name_index = _column_index(header, name_column)
            split_name_index = _column_index(header, split_name_column)
            output_columns = []
            if company_index is not None:
                output_columns.append("clean_company_name")
            if address_index is not None:
                output_columns.extend(_ADDRESS_COLUMNS)
            if name_index is not None:
                output_columns.extend(_IDENTITY_COLUMNS)
            if split_name_index is not None:
                output_columns.extend(
                    ("family_name", "middle_name", "given_name", "name_parse_warnings")
                )
            refreshable = (*_ADDRESS_COLUMNS, *_IDENTITY_COLUMNS) if refresh_identity else ()
            collisions = [
                column for column in output_columns if column in header and column not in refreshable
            ]
            if collisions:
                raise ValueError(f"Output columns already exist: {', '.join(collisions)}")
            existing_identity_indexes = (None, None, None)
            if refresh_identity:
                _column_index(header, "person_id")
                existing_identity_indexes = tuple(
                    _column_index(header, column) if column in header else None
                    for column in _IDENTITY_COLUMNS
                )
            added_columns = [column for column in output_columns if column not in header]
            output_header = [*header, *added_columns]
            output_indexes = [_column_index(output_header, column) for column in output_columns]

            with NamedTemporaryFile(
                mode="w",
                dir=destination.parent,
                encoding="utf-8-sig",
                newline="",
                delete=False,
            ) as outfile:
                temporary_path = Path(outfile.name)
                writer = csv.writer(outfile)
                writer.writerow(output_header)
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(header):
                        raise ValueError(
                            f"Wrong number of fields in record ending at line {reader.line_num}."
                        )

                    values = []
                    if company_index is not None:
                        values.append(normalize_name(row[company_index]))
                    if address_index is not None:
                        raw_address = row[address_index]
                        address = extract_prefecture(raw_address)
                        values.extend((address.address, address.prefecture or ""))
                        if name_index is not None:
                            existing = tuple(
                                row[index] if index is not None else ""
                                for index in existing_identity_indexes
                            )
                            values.extend(
                                _identity_values(
                                    row[name_index], raw_address, existing=existing,
                                    secret_key=fingerprint_key, key_version=fingerprint_key_version,
                                    order=name_order, line=reader.line_num,
                                )
                            )
                    if split_name_index is not None:
                        parsed_name = parse_japanese_name(row[split_name_index], order=name_order)
                        warnings = ", ".join(
                            warning.replace("_", " ") for warning in parsed_name.warnings
                        )
                        values.extend(
                            (
                                parsed_name.family_name or "",
                                parsed_name.middle_name,
                                parsed_name.given_name or "",
                                warnings,
                            )
                        )
                    enriched = [*row, *([""] * len(added_columns))]
                    for index, value in zip(output_indexes, values, strict=True):
                        enriched[index] = value
                    writer.writerow(enriched)

        temporary_path.replace(destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
