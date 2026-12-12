Installation
============

Install from PyPI
-----------------

.. code-block:: bash

   pip install csvsmith

Install in editable mode
------------------------

If you want to contribute or use the latest development version:

.. code-block:: bash

   git clone https://github.com/yeiichi/csvsmith.git
   cd csvsmith
   pip install -e .

Notes
-----

- csvsmith requires Python 3.10 or later.
- Excel conversion uses ``openpyxl``. Builds with ``enrich-contacts`` also
  install ``smith-utils>=2.3.0`` for contact enrichment.
