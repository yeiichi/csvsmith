Strip a UTF-8 BOM
=================

Use ``strip-bom`` when an importer expects a CSV without a UTF-8 byte order
mark (BOM). The command removes only the leading UTF-8 BOM and preserves
every other byte. A file without a BOM is copied byte for byte by default.

Command line
------------

Write ``input.no-bom.csv`` alongside ``input.csv``.

.. code-block:: console

   csvsmith strip-bom input.csv

Use ``-o`` or ``--output`` to set the destination.

.. code-block:: console

   csvsmith strip-bom input.csv -o import.csv

Use ``--in-place`` to rewrite the input file. Choose either ``--in-place`` or
``--output``.

.. code-block:: console

   csvsmith strip-bom input.csv --in-place

Python API
----------

.. code-block:: python

   from csvsmith import strip_utf8_bom

   result = strip_utf8_bom("input.csv", "import.csv")
   print(result.output_path, result.removed)

``result.removed`` is true when the input started with a UTF-8 BOM.
