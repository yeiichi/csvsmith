Development
===========

Running tests
-------------

Run the test suite against the locked dependencies.

.. code-block:: bash

   uv run --locked --with pytest pytest

Local docs build
----------------

Build the Sphinx documentation with warnings treated as errors.

.. code-block:: bash

   uv run --locked --extra docs sphinx-build -W -b html docs/source docs/build/html

The generated HTML files will be in `docs/build/html`.

Release publishing
------------------

Before releasing from ``main``, GitHub Actions checks the lockfile, runs tests
on Python 3.10 through 3.12, builds the Sphinx docs, validates the wheel and
source distribution with Twine, and runs the CLI from the installed wheel.
It also runs a read-only Python Semantic Release (PSR) preview using the full
commit and tag history.

To check the last tagged version and preview the next release locally, run
these commands on ``main`` in a checkout with the release tags.

.. code-block:: bash

   uvx --from python-semantic-release==10.5.3 semantic-release version --print-last-released
   uvx --from python-semantic-release==10.5.3 semantic-release --noop version

When a new version is due, PSR updates ``pyproject.toml``, ``uv.lock``, and
``CHANGELOG.rst``. It rebuilds the docs with the generated changelog and
validates the versioned distributions with Twine before it commits or tags the
release.

PyPI publishing then uses PyPI Trusted Publishing, so no long-lived PyPI API
token is stored in GitHub.

Before the first automated publish, configure a Trusted Publisher for the
``csvsmith`` project on PyPI with these values:

- Owner: ``yeiichi``
- Repository name: ``csvsmith``
- Workflow name: ``pypi.yml``
- Environment name: ``pypi``

To publish a release, merge commits using Conventional Commit messages such as
``feat: ...`` or ``fix: ...``. The release workflow runs after the merge to
``main``. Version ``1.0.0`` marks the start of Semantic Versioning commitments
for the documented CLI and public Python API. For subsequent releases:

- ``feat`` creates a minor release.
- ``fix`` creates a patch release.
- breaking changes create a major release.

After ``1.0.0``, the workflow skips publishing when there are no release-worthy
commits.

Contributing
------------

We welcome contributions! To get started:

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally.
3. **Install dependencies** (see :doc:`installation`).
4. **Create a branch** for your feature or bug fix.
5. **Add tests** for any new functionality in the ``tests/`` directory.
6. **Submit a Pull Request** with a clear description of your changes.

Code Checklist
^^^^^^^^^^^^^^

Before submitting a PR, please ensure:

- Your code follows PEP 8 style guidelines.
- All tests pass (run ``pytest``).
- New features are documented in the ``docs/source/tools/`` or ``api/`` directories.
- The ``CHANGELOG.rst`` is updated if you've made user-facing changes.

Notes
-----

- Follow PEP 8 style guidelines.
- Add tests for any new features or bug fixes.
- Update the documentation when changing user-facing behavior.
- Use `pyproject.toml` to manage dependencies.
