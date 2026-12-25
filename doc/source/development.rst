Development
===========

During development, one needs to pass a relative path:

.. code:: json

   "matrix": {
       "req": {
           "asv_bench_memray": ["../asv_bench_memray"]
       },
   },

Also it may be necessary to cleanup older environments and explicitly
point to an instance of ``asv_runner``:

.. code:: sh

   rm -rf .asv && ASV_RUNNER_PATH="../asv_runner" asv run --bench sum

Personally I keep benchmarks for testing at an `experiments
repo <https://github.com/HaoZeke/asv_experiments>`__, but any local test
will do.

Conventions
-----------

Like all externally defined benchmark plugins for ``asv``, this has a strict hierarchy:

- The package name begins with ``asv_bench``.
- Benchmarks are defined in a ``benchmarks`` folder under the package module.
- Each exported new benchmark type has the ``export_as_benchmark = [NAMEBenchmark]`` attribute.

For more conventions, follow the documentation of ``asv_runner``.

How a ``ray_*`` method is constructed
-------------------------------------

Write an ordinary class. ``asv_runner`` builds that class with no arguments,
then wraps each ``ray_*`` or ``Ray*`` method as
``RayMemBenchmark(name, func, attr_sources)``. Those three parameters are the
wrapper constructor. Assigning ``name``, ``func``, and ``attr_sources`` on
your class leaves that call empty.

A subclass of ``RayMemBenchmark`` is constructed with no arguments too, which raises::

    TypeError: RayMemBenchmark.__init__() missing 3 required positional arguments: 'name', 'func', and 'attr_sources'

Use a plain class instead:

.. code:: python

   class MyBenchmark:
       params = [10, 20000]

       def ray_sum(self, n):
           self.data = bytearray(n)

The requirements entry is the project ``asv_bench_memray``. On a conda
environment, request ``pip+asv-bench-memray`` so pip installs the PyPI
project. The ``memray-plugin`` branch of `asv_samples
<https://github.com/HaoZeke/asv_samples>`_ is a working copy of that layout.

Version
-------

The version is written by hand once, as ``version`` under ``[project]``
in ``pyproject.toml``. PEP 621 defines that field
(`version <https://peps.python.org/pep-0621/#version>`_). Hatchling
publishes the static field
(`static version <https://hatch.pypa.io/latest/version/#static>`_).

``asv_bench_memray.__version__`` reads that field from a checkout. An
installed wheel has no ``pyproject.toml``, so it reads the distribution
metadata instead
(`importlib.metadata <https://docs.python.org/3/library/importlib.metadata.html>`_).
Sphinx sets ``release`` from the same reader
(`release <https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-release>`_).

A release is a tag ``vX.Y.Z``. The `shared release guide
<https://github.com/stackhands/.github/blob/main/RELEASING.md>`_ has its steps.
Fragments under ``doc/changelog.d`` are the source of ``CHANGELOG.md``.
