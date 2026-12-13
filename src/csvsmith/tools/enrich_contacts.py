from __future__ import annotations

import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

from smith_utils import NameOrder, generate_person_id, parse_japanese_name
from smith_utils.address import extract_prefecture
from smith_utils.com_name_cleaner import normalize_name


def _column_index(header: list[str], column: str | None) -> int | None:
    if column is None:
        return None
    if column not in header:
        raise ValueError(f"Column not found in CSV header: {column!r}")
    if header.count(column) > 1:
        raise ValueError(f"Column occurs more than once in CSV header: {column!r}")
    return header.index(column)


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
) -> None:
    """Copy a CSV and append contact fields for the selected input columns."""
    if name_column is not None and address_column is None:
        raise ValueError("--name-column requires --address-column to generate person IDs.")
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
            added_columns = []
            if company_index is not None:
                added_columns.append("clean_company_name")
            if address_index is not None:
                added_columns.extend(("normalized_address", "prefecture"))
            if name_index is not None:
                added_columns.append("person_id")
            if split_name_index is not None:
                added_columns.extend(
                    ("family_name", "middle_name", "given_name", "name_parse_warnings")
                )
            collisions = [column for column in added_columns if column in header]
            if collisions:
                raise ValueError(f"Output columns already exist: {', '.join(collisions)}")

            with NamedTemporaryFile(
                mode="w",
                dir=destination.parent,
                encoding="utf-8-sig",
                newline="",
                delete=False,
            ) as outfile:
                temporary_path = Path(outfile.name)
                writer = csv.writer(outfile)
                writer.writerow([*header, *added_columns])
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(header):
                        raise ValueError(
                            f"Wrong number of fields in record ending at line {reader.line_num}."
                        )

                    enriched = row.copy()
                    if company_index is not None:
                        enriched.append(normalize_name(row[company_index]))
                    if address_index is not None:
                        raw_address = row[address_index]
                        address = extract_prefecture(raw_address)
                        enriched.extend((address.address, address.prefecture or ""))
                        if name_index is not None:
                            name = row[name_index]
                            person_id = ""
                            if name.strip() and address.address:
                                person_id = generate_person_id(
                                    name, raw_address, order=name_order
                                ).person_id
                            enriched.append(person_id)
                    if split_name_index is not None:
                        parsed_name = parse_japanese_name(row[split_name_index], order=name_order)
                        warnings = ", ".join(
                            warning.replace("_", " ") for warning in parsed_name.warnings
                        )
                        enriched.extend(
                            (
                                parsed_name.family_name or "",
                                parsed_name.middle_name,
                                parsed_name.given_name or "",
                                warnings,
                            )
                        )
                    writer.writerow(enriched)

        temporary_path.replace(destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
