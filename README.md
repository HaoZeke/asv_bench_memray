# asv_bench_memray

A benchmark plugin for [airspeed velocity](https://asv.readthedocs.io/) that measures the peak memory of a function with [memray](https://bloomberg.github.io/memray/).

[![docs](https://github.com/HaoZeke/asv_bench_memray/actions/workflows/docs.yml/badge.svg)](https://haozeke.github.io/asv_bench_memray/)
[![PyPI](https://img.shields.io/pypi/v/asv-bench-memray)](https://pypi.org/project/asv-bench-memray/)

## Quick start

Add the package to the requirements matrix of `asv.conf.json`:

```json
"matrix": {
    "req": {
        "asv_bench_memray": [""]
    }
}
```

A method whose name starts with `ray_` is then a memory benchmark:

```python
class MyBenchmark:
    params = [10, 20000]

    def ray_sum(self, n):
        self.data = bytearray(n)
```

```sh
asv run --bench ray_sum
```

The [manual](https://haozeke.github.io/asv_bench_memray/) describes warmup, repeats, native traces and the HTML profile of a benchmark.

## Layout

`asv_bench_memray/benchmarks` holds the benchmark type, `docs/source` the manual and `changelog.d` the entries for the next version.

## Development

[CONTRIBUTING.md](CONTRIBUTING.md) has the commands that check a change.
A maintainer releases as the [shared guide](https://github.com/stackhands/.github/blob/main/RELEASING.md) describes.

## License

MIT.
