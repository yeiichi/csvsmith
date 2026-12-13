Enrich contacts
===============

``csvsmith enrich-contacts`` takes a CSV with a header row and writes a
separate CSV in the same row order. By default it preserves the original
cells and appends fields. Select input columns by their exact header names.

.. code-block:: bash

   csvsmith enrich-contacts contacts.csv -o enriched.csv \
     --company-column 'Company name' --address-column Address --split-name-column Name

- ``--company-column`` appends ``clean_company_name`` using the default
  ``smith-utils`` organization-name normalization, including full-width ASCII
  equivalents and expansion of recognized Japanese legal forms.
- ``--address-column`` appends ``normalized_address`` and ``prefecture``.
  The full normalized address is retained. The prefecture cell is blank if
  the address does not begin with a recognized Japanese prefecture.
- ``--name-column`` works with ``--address-column`` to append a UUIDv4
  ``person_id``, ``person_fingerprint``, and ``person_fingerprint_key_version``.
  All three cells are blank for new rows with a missing name or address.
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

Person IDs and duplicate matching
---------------------------------

Provision a dedicated random 32-byte key once and load its hex encoding from
your secret store into ``CSVSMITH_PERSON_FINGERPRINT_KEY``. Set
``CSVSMITH_PERSON_FINGERPRINT_KEY_VERSION`` to a nonblank identifier for that
key. Use the same key and version across files you want to compare. The Python
API takes the decoded bytes in ``fingerprint_key`` and the version in
``fingerprint_key_version``.

.. code-block:: bash

   csvsmith enrich-contacts contacts.csv -o enriched.csv \
     --name-column Name --address-column Address

Rows with the same nonblank ``person_fingerprint_key_version`` and
``person_fingerprint`` are potential duplicates. Review both fields together.
Keep fingerprints in internal files used for matching. Save the assigned
``person_id`` values for any future updates or references to those rows.

After updating source names or addresses, run ``--refresh-identity`` on the
saved CSV to preserve existing UUIDs and recompute fingerprints. Use the
same option after provisioning a new key and giving it a new version. The
command updates the normalized address, prefecture, fingerprint, and key
version in the output. An existing ID is retained even when a name or address
becomes blank. Its fingerprint and key version are cleared in that case.

.. code-block:: bash

   csvsmith enrich-contacts enriched.csv -o refreshed.csv \
     --name-column Name --address-column Address --refresh-identity

Migrating older exports
^^^^^^^^^^^^^^^^^^^^^^^

For an older export whose ``person_id`` column contains name-and-address
digests, assign a UUIDv4 to each existing record and migrate any downstream
references using a temporary mapping. Where multiple records share a digest,
resolve those references using the source records. Replace the values in the
``person_id`` column with the assigned UUIDs, then run ``--refresh-identity``
to compute fingerprints from the source name and address columns. Retire old
digests from active lookups and shared exports. See the `smith-utils migration
guide <https://smith-utils.readthedocs.io/en/latest/api/person_id.html#migrating-legacy-person-ids>`_.
