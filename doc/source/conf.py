# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

import importlib.util
from pathlib import Path


def _read_project_version():
    # Walk to the repository root: the directory that holds both
    # pyproject.toml and the asv_bench_memray package. Same rule as
    # asv_bench_memray._version._pyproject_path. A fixed parent index is
    # not used, so moving this file under doc/ does not change the result.
    here = Path(__file__).resolve()
    root = None
    for candidate in here.parents:
        if (candidate / "pyproject.toml").is_file() and (
            candidate / "asv_bench_memray"
        ).is_dir():
            root = candidate
            break
    if root is None:
        raise RuntimeError(f"repository root not found from {here}")
    path = root / "asv_bench_memray" / "_version.py"
    spec = importlib.util.spec_from_file_location(
        "asv_bench_memray._version", path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_project_version()


project = 'ASV Memray Benchmark'
copyright = '2024, Rohit Goswami'
author = 'Rohit Goswami'
# Sphinx release is the full version string:
# https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-release
release = _read_project_version()

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "autodoc2",
    "myst_parser",
    "sphinx_sitemap",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",  # Links to source code
]

templates_path = ['_templates']
exclude_patterns = [".well-known"]

autodoc2_render_plugin = 'myst'

autodoc2_packages = [
    "../../asv_bench_memray",
]

intersphinx_mapping = {
    "python": ("https://docs.python.org/3/", None),
    "sphinx": ("https://www.sphinx-doc.org/en/master", None),
    "asv": ("https://asv.readthedocs.io/en/latest/", None),
    "asv_runner": ("https://asv.readthedocs.io/projects/asv-runner/en/latest/", None),
}
myst_enable_extensions = ["fieldlist", "deflist"]


# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'furo'
html_static_path = ['_static']
html_baseurl = 'https://haozeke.github.io/asv_bench_memray/'
sitemap_url_scheme = '{link}'
html_extra_path = ['robots.txt', 'llms.txt']


def _page_metadata(app, pagename, templatename, context, doctree):
    """Use a page summary or a named manual entry for reference pages."""
    from docutils import nodes

    meta = dict(context.get("meta") or {})
    if not meta.get("image") and not meta.get("cover"):
        meta["cover"] = html_baseurl + "_static/preview.png"
    if not meta.get("description"):
        summary = "Use Memray with Airspeed Velocity to track memory allocation, configure tracing and choose warmup and repeat settings."
        if pagename != "index" and doctree is not None:
            for node in doctree.findall(nodes.paragraph):
                text = " ".join(node.astext().split())
                if len(text) >= 45:
                    summary = text if len(text) <= 170 else text[:167].rsplit(" ", 1)[0] + "..."
                    break
        meta["description"] = summary
    context["meta"] = meta


def _publish_well_known(app, exception):
    """Copy .well-known discovery assets and .nojekyll into the HTML output."""
    if exception is not None or app.builder.name not in ("html", "dirhtml"):
        return
    import shutil
    from pathlib import Path as _Path

    src_dir = _Path(app.confdir) / ".well-known"
    out_dir = _Path(app.outdir)
    if src_dir.is_dir():
        shutil.copytree(src_dir, out_dir / ".well-known", dirs_exist_ok=True)
    (out_dir / ".nojekyll").touch()


def setup(app):
    app.connect("html-page-context", _page_metadata, priority=450)
    app.connect("build-finished", _publish_well_known)
