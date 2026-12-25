"""Settings of the manual. CITATION.cff and meerkat.toml give the rest."""

extensions = [
    "autodoc2",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "meerkat.sphinx_site",
]
project = html_title = "ASV Memray Benchmark"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3/", None),
    "sphinx": ("https://www.sphinx-doc.org/en/master", None),
    "asv": ("https://asv.readthedocs.io/en/latest/", None),
    "asv_runner": ("https://asv.readthedocs.io/projects/asv-runner/en/latest/", None),
}
autodoc2_render_plugin = "myst"
autodoc2_packages = ["../../asv_bench_memray"]
myst_enable_extensions = ["fieldlist", "deflist"]
