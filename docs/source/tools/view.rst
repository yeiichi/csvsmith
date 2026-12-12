View CSV files
==============

The view tool prints CSV rows as a compact text table. It can show the first
rows, select columns, and apply simple filters from the command line. It reads
UTF-8 CSV files with or without a byte order mark (BOM).

Command line
------------

View a CSV file:

.. code-block:: console

   csvsmith view sample.csv

Show the first rows:

.. code-block:: console

   csvsmith view sample.csv --head 5

Select columns and filter rows:

.. code-block:: console

   csvsmith view sample.csv --columns date,value --filter value ">" 700

By default, numeric-looking values are converted before filters are evaluated.
Use ``--no-convert-types`` to keep cell values as text, including leading zeros.

When stdout and stdin are connected to a terminal, ``csvsmith view`` paginates
larger output. Use ``--page-size`` to control the number of rows per page.

Python API
----------

.. code-block:: python

   from csvsmith import DataFrame, build_filter

   df = DataFrame.from_csv("sample.csv")
   filtered = df.filter(build_filter("value", ">", "700")).select(["date", "value"])

   print(filtered.head(5))
   filtered.to_csv("filtered.csv")

The API returns formatted tables as strings via ``render`` and ``head``.
Call ``to_csv()`` without arguments to get a CSV string. Pass a file path to
write the selected rows and columns and get a ``pathlib.Path`` back. Files are
written as UTF-8 by default. Pass ``encoding="utf-8-sig"`` to include a BOM.

Use ``DataFrame.from_csv("sample.csv", convert_types=False)`` when you need
to preserve text such as IDs with leading zeros in the exported CSV.
