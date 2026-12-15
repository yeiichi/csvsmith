..
    version list

Unreleased
==========

Bug Fixes
---------

* Keep the filter value as text when using ``view --no-convert-types``.


.. _changelog-v2.0.0:

v2.0.0 (2026-12-13)
===================

Features
--------

* **enrich-contacts**: Replace person ID digests with UUIDv4 (`73398b8`_)

Breaking Changes
----------------

* **enrich-contacts**: Person_id now contains a UUIDv4 instead of a digest. Migrate existing IDs and
  their references, then refresh fingerprints from the source name and address. Identity enrichment
  requires a dedicated fingerprint key and key version.

.. _73398b8: https://github.com/yeiichi/csvsmith/commit/73398b8965151130930fab0e76e4fd68dbfe5c68


.. _changelog-v1.1.0:

v1.1.0 (2026-12-13)
===================

Features
--------

* Add Japanese name splitting to enrich-contacts (`308be96`_)

.. _308be96: https://github.com/yeiichi/csvsmith/commit/308be96cfc22408b9b6e58c99824eb1e59d05662


.. _changelog-v1.0.1:

v1.0.1 (2026-12-13)
===================

Bug Fixes
---------

* Use Markdown for the PyPI README (`7a6a482`_)

.. _7a6a482: https://github.com/yeiichi/csvsmith/commit/7a6a4822ac4426764739a15b0bba9085338c0a8e


.. _changelog-v1.0.0:

v1.0.0 (2026-12-12)
===================

Build System
------------

* Prepare csvsmith for its 1.0.0 release (`685433b`_)

Chores
------

* Sync lockfile version (`b3e2722`_)

Features
--------

* Add enrich-contacts command (`97343b4`_)

.. _685433b: https://github.com/yeiichi/csvsmith/commit/685433b61570cdab8e7a06eacf98311d52bc4570
.. _97343b4: https://github.com/yeiichi/csvsmith/commit/97343b4344e2976885153414ac0d891e87ff5731
.. _b3e2722: https://github.com/yeiichi/csvsmith/commit/b3e27226a9c4b4c243daf0e3efbe10d14c977ca7


.. _changelog-v0.13.0:

v0.13.0 (2026-08-02)
====================

Features
--------

* Add DataFrame.to_csv file output (`d308f42`_)

.. _d308f42: https://github.com/yeiichi/csvsmith/commit/d308f423a3cc44107f8bca3a042b551f8dbe6692


.. _changelog-v0.12.0:

v0.12.0 (2026-08-02)
====================

Features
--------

* Add strip-bom command (`5af9904`_)

.. _5af9904: https://github.com/yeiichi/csvsmith/commit/5af990426e53aa5c2f79fbedc13d441a704f9503


.. _changelog-v0.11.1:

v0.11.1 (2026-08-02)
====================

Bug Fixes
---------

* Read viewer CSVs with utf-8-sig (`71d2c28`_)

Continuous Integration
----------------------

* Use uv for tests and builds (`e7a77cd`_)

.. _71d2c28: https://github.com/yeiichi/csvsmith/commit/71d2c28e3c82227a04c2b5284cc44ed92133a883
.. _e7a77cd: https://github.com/yeiichi/csvsmith/commit/e7a77cde7367d5bb543cc9cec4ac6d8342c10e7b


.. _changelog-v0.11.0:

v0.11.0 (2026-08-02)
====================

Features
--------

* Add csv viewer command (`6042424`_)

.. _6042424: https://github.com/yeiichi/csvsmith/commit/604242454d41d4033bbbd71afe83c71f167ca4d9


.. _changelog-v0.10.0:

v0.10.0 (2026-08-01)
====================

Bug Fixes
---------

* Configure RST changelog generation (`55b84d6`_)

Continuous Integration
----------------------

* Add PyPI publishing workflows (`ec133d3`_)

* Release with python semantic release (`9e11cfc`_)

Features
--------

* Add CSV knapsack marker (`ce443ce`_)

* Add sample CSV generator (`4ae1547`_)

Testing
-------

* Use package import for normalize tests (`94e7a07`_)

.. _4ae1547: https://github.com/yeiichi/csvsmith/commit/4ae1547dade1ea4fe046ba73de9319153fa2ff83
.. _55b84d6: https://github.com/yeiichi/csvsmith/commit/55b84d65e276ed96d41e52b6289072c35c74fa50
.. _94e7a07: https://github.com/yeiichi/csvsmith/commit/94e7a0748ed8c343ffb871c964416149ac05f781
.. _9e11cfc: https://github.com/yeiichi/csvsmith/commit/9e11cfcc9c66221165123b19f285131fd6002b93
.. _ce443ce: https://github.com/yeiichi/csvsmith/commit/ce443ceaaa6700cad95b71d6768ac141678662ea
.. _ec133d3: https://github.com/yeiichi/csvsmith/commit/ec133d38a542f219a7fdc0c1829002d14215c019


v0.9.0
======

Released: 2026-06-21

CSVSmith v0.9.0 adds the dense CSV concentration and rehydration workflow for
deduplicating repeated values before downstream processing.

Added
-----

- Added the ``concentrate_csv`` and ``rehydrate_csv`` Python APIs.
- Added the ``concentrate`` and ``rehydrate`` CLI subcommands.
- Added versioned map metadata, safe token prefixes, path-collision checks,
  and atomic output writes.
- Added default output paths for the concentrated CSV and JSON map.
- Added reporting for potential repeated-operation reduction among mapped
  values.

Changed
-------

- Expanded the README, Quickstart, CLI reference, recipes, and tool
  documentation around the main csvsmith workflows.
- Added Python Semantic Release configuration with support for ``0.x``
  versions.

v0.8.0
======

Released: 2026-04-16

CSVSmith v0.8.0 adds the ``strict-concat`` tool and API for concatenating CSV
files with identical headers. This release also includes documentation
and CLI support for the new feature.

Added
-----

- Added ``strict_concat_rows`` and ``save_csv`` to the ``csvsmith.tools.strict_concat`` module.
- Exposed ``strict_concat_rows`` and ``save_csv`` at the top-level package API.
- Added the ``strict-concat`` CLI subcommand.
- Bumped the package version to ``0.8.0``.

v0.7.3
======

Released: 2026-04-10

- Minor bug fixes and internal improvements.

v0.7.1
======

Released: 2026-04-03

CSVSmith v0.7.1 exposes ``find_matches_in_csv`` at the top-level package API
and refreshes the README to document the existing CLI and Python usage.

Changed
-------

- Exposed ``find_matches_in_csv`` as a top-level package API.
- Documented the existing ``find-matches`` CLI subcommand in the README.
- Refreshed the README with badges and updated usage examples.
- Bumped the package version to ``0.7.1``.

v0.7.0
======

Released: 2026-04-02

CSVSmith v0.7.0 introduces a major package reorganization that separates
command-oriented tools from shared utilities. This release updates module
locations, import paths, and tests to reflect the new structure, improving
maintainability and making the project layout clearer for future development.

Changed
-------

- Reorganized tool modules into ``csvsmith.tools``.
- Moved shared helper modules into ``csvsmith.utils``.
- Updated imports, package exports, and tests to match the new layout.
- Renamed modules and functions for clearer intent and consistency.

Notes
-----

This release focuses on structural cleanup and API layout improvements. Users
may need to update import paths to match the new module organization.
