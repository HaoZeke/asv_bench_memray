# asv_bench_memray

Externally defined `memray` **benchmark type** plugin for `asv`.

Defines `ray_*` and `Ray*` benchmarks. `asv run` measures peak allocated memory
in bytes with [memray](https://bloomberg.github.io/memray/) and stores the
result in standard ASV JSON for history, comparisons, and plots.

## Related packages (metric plugin vs web UI)

| Package | Role |
|---------|------|
| **[asv](https://asv.readthedocs.io/)** | Run benchmarks, write results, `asv publish` |
| **[asv-runner](https://github.com/airspeed-velocity/asv_runner)** | Discovers builtin and external `asv_bench*` types |
| **asv_bench_memray** (this package) | **`ray_*` peak-memory metric plugin** and memray HTML publisher |
| **[asv-tachyon](https://github.com/HaoZeke/asv_tachyon)** | **Web UI** over published ASV HTML (not this package) |
| **[asv-spyglass](https://github.com/airspeed-velocity/asv_spyglass)** | CLI compare and `env-diff` inventory |
| **[asv-perch](https://github.com/HaoZeke/asv-perch)** | PR comment tables in CI |
| **[asv_bench_tachyon](https://github.com/HaoZeke/asv_bench_tachyon)** | `sample_*` Python 3.15 sampling metric plugin (same discovery contract) |

**asv_bench_memray is a metric plugin, not the asv-tachyon web UI.** Installing
this package registers the `RayMemBenchmark` type so `asv_runner` discovers
`ray_*` / `Ray*` methods and writes peak bytes into ASV results. Pair it with
`asv-tachyon` when you want to browse published HTML and flamegraphs in the web
dashboard.

## Install

```bash
pip install asv_bench_memray
```

The package must be importable **inside each ASV benchmark environment**, not
only on the host that runs `asv`. Add `asv_bench_memray` to the requirements
matrix in `asv.conf.json`:

```json
{
  "matrix": {
    "req": {
      "asv_bench_memray": [""]
    }
  }
}
```

On a conda environment, request `"pip+asv-bench-memray": [""]` so pip installs
the PyPI distribution.

For a local checkout during development, point the matrix entry at the checkout
path:

```json
{
  "matrix": {
    "req": {
      "asv_bench_memray": ["../asv_bench_memray"]
    }
  }
}
```

## Usage and profile publishing

Write a plain class with `ray_*` (or `Ray*`) methods. `asv_runner` instantiates
the class with no arguments and wraps each matching method as
`RayMemBenchmark`; do not subclass `RayMemBenchmark`.

```python
class MyBenchmark:
    params = [10, 20000]

    def ray_sum(self, n):
        self.data = bytearray(n)

    ray_sum.ray_save_profile = True
```

Run benchmarks with `asv run --bench ray_`. To save memray flamegraph HTML
reports across all `ray_*` benchmarks without setting `ray_save_profile` per
method, export `ASV_BENCH_MEMRAY_PROFILE=1` (or set
`ASV_BENCH_MEMRAY_PROFILE_DIR` to an absolute output directory):

```bash
ASV_BENCH_MEMRAY_PROFILE=1 asv run --bench ray_

asv publish
python -m asv_bench_memray profiles publish --html-dir .asv/html
asv-tachyon serve .asv/html --open
```

During `asv run`, artifacts default to `$ASV_CONF_DIR/.asv/profiles/memray/`
(falling back to `.asv/profiles/memray/` outside `asv`, or overridden by
`ASV_BENCH_MEMRAY_PROFILE_DIR`). `profiles publish` merges into the same
`profiles.json` sidecar used by `asv_bench_tachyon`, and `python -m
asv_bench_memray profiles show` prints the local registry.

## Allocator tracing, warmup, and repeat

`warmup_time` and `repeat` use the same attribute names as timing benchmarks.
Warmup calls run outside the tracker. Each repeat is its own memray capture. A
`repeat` of 1 (the default) returns that peak as an integer. A larger count, or
a `(min_repeat, max_repeat, max_time)` triple, returns
`{"samples": [...], "number": 1}` so `asv` reports the median. The default
warmup is 0 seconds.

`ray_trace_python_allocators` records allocations served by Python's pymalloc
allocator. `ray_native_traces` records native stack frames. Both default to off.
The same switches exist as `ASV_BENCH_MEMRAY_TRACE_PYTHON_ALLOCATORS` and
`ASV_BENCH_MEMRAY_NATIVE_TRACES`.

```python
class MyBenchmark:
    warmup_time = 0.1
    repeat = 3

    def ray_sum(self, n):
        self.data = bytearray(n)

    ray_sum.ray_trace_python_allocators = True
    ray_sum.ray_native_traces = False
```

`asv run --quick` forces `repeat = 1` and `warmup_time = 0`. When a profile is
saved with `repeat > 1`, the HTML report comes from the last sample.

## Development

Install the test dependencies and run the suite:

```bash
pip install -e '.[test]'
pytest -q
```

Documentation lives at [haozeke.github.io/asv_bench_memray](https://haozeke.github.io/asv_bench_memray/).
For sample benchmark layouts, see the `memray-plugin` branch of
[asv_samples](https://github.com/HaoZeke/asv_samples) or
[asv_experiments](https://github.com/HaoZeke/asv_experiments).

### Conventions

External benchmark plugins for `asv` follow the `asv_runner` discovery layout:

- The package name begins with `asv_bench`.
- Benchmarks live in a `benchmarks` subpackage.
- Exported benchmark classes are listed in `export_as_benchmark = [NAMEBenchmark]`.

See the `asv_runner` documentation for full plugin details.

## License

MIT.
