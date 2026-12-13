Enrich contacts
===============

``csvsmith enrich-contacts`` takes a CSV with a header row and writes a
separate CSV with the original columns, values, and row order preserved.
Select input columns by their exact header names.

.. code-block:: bash

   csvsmith enrich-contacts contacts.csv -o enriched.csv \
     --company-column 'Company name' --address-column Address --name-column Name

- ``--company-column`` appends ``clean_company_name`` using the default
  ``smith-utils`` organization-name normalization, including full-width ASCII
  equivalents and expansion of recognized Japanese legal forms.
- ``--address-column`` appends ``normalized_address`` and ``prefecture``.
  The full normalized address is retained. The prefecture cell is blank if
  the address does not begin with a recognized Japanese prefecture.
- ``--name-column`` works with ``--address-column`` to append ``person_id``,
  a deterministic identifier based on the name and address. The ID is blank
  if either input is empty or whitespace-only.
- ``--split-name-column`` appends ``family_name``, ``middle_name``,
  ``given_name``, and ``name_parse_warnings`` together. Missing name parts
  are blank. Multiple middle names share one cell, separated by spaces.
  The warning cell is blank for a clean parse. Multiple warnings are
  separated by commas within the same cell.

Both name options use ``--name-order``, which defaults to ``family-first``.
Use ``--name-order given-first`` for given-name-first input.

To split names on their own, run:

.. code-block:: bash

   csvsmith enrich-contacts contacts.csv -o enriched.csv --split-name-column Name

For an input containing only the ``Name`` column, the output looks like this:

.. csv-table::
   :header: Name, family_name, middle_name, given_name, name_parse_warnings

   山田 太郎, 山田, , 太郎,
   遠洋 インド マグロ子, 遠洋, インド, マグロ子,
   山田太郎, 山田太郎, , , single token

The parser splits names on whitespace, including full-width spaces. It
treats an unspaced name as a single family-name token and flags it for review.

Specify at least one of ``--company-column``, ``--address-column``, or
``--split-name-column``. By default,
the output is named ``<input-stem>.enriched.csv``. Input can be UTF-8 with or
without a BOM. Use ``--encoding cp932`` for CP932 input. Output is always
UTF-8 with a BOM. The command reports an error if a requested input header
is missing or ambiguous, or if any column it would append already exists.

The ``com-name-cleaner --csv`` command from ``smith-utils`` also supports
CSV workflows that need legal-form parts and parsing status.
