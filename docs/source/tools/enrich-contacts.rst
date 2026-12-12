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
  if either input is empty or whitespace-only. Use ``--name-order given-first``
  for given-name-first input. The default is ``family-first``.

Specify at least ``--company-column`` or ``--address-column``. By default,
the output is named ``<input-stem>.enriched.csv``. Input can be UTF-8 with or
without a BOM. Use ``--encoding cp932`` for CP932 input. Output is always
UTF-8 with a BOM. The command reports an error if a requested input header
is missing or ambiguous, or if any column it would append already exists.

The ``com-name-cleaner --csv`` command from ``smith-utils`` also supports
CSV workflows that need legal-form parts and parsing status.
