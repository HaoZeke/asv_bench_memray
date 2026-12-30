from __future__ import annotations

import json

from asv_bench_memray.profiles import (
    default_profile_dir,
    profile_key,
    publish,
    register_profile,
)


def test_default_profile_dir_uses_asv_conf_dir_over_temp_cwd(tmp_path, monkeypatch):
    project_dir = tmp_path / "project"
    temp_cwd = tmp_path / "asv_runner_tmp_cwd"
    project_dir.mkdir()
    temp_cwd.mkdir()

    monkeypatch.delenv("ASV_BENCH_MEMRAY_PROFILE_DIR", raising=False)
    monkeypatch.setenv("ASV_CONF_DIR", str(project_dir))
    monkeypatch.chdir(temp_cwd)

    resolved = default_profile_dir()
    expected = project_dir / ".asv" / "profiles" / "memray"
    assert resolved == expected
    assert not (temp_cwd / ".asv").exists()

    report = temp_cwd / "temp_report.html"
    report.write_text("<html>memray</html>", encoding="utf-8")
    dest = register_profile("suite.ray_alloc", report)
    assert dest == expected / "suite.ray_alloc.html"
    assert (expected / "registry.json").is_file()


def test_default_profile_dir_precedence(tmp_path, monkeypatch):
    conf_dir = tmp_path / "conf"
    explicit_dir = tmp_path / "explicit"
    results_dir = tmp_path / "custom" / "results"
    cwd_dir = tmp_path / "cwd"
    cwd_dir.mkdir()
    monkeypatch.chdir(cwd_dir)

    monkeypatch.setenv("ASV_CONF_DIR", str(conf_dir))
    monkeypatch.setenv("ASV_BENCH_MEMRAY_PROFILE_DIR", str(explicit_dir))
    assert default_profile_dir(results_dir=results_dir) == explicit_dir

    monkeypatch.delenv("ASV_BENCH_MEMRAY_PROFILE_DIR")
    assert (
        default_profile_dir(results_dir=results_dir)
        == tmp_path / "custom" / "profiles" / "memray"
    )
    assert default_profile_dir() == conf_dir / ".asv" / "profiles" / "memray"

    monkeypatch.delenv("ASV_CONF_DIR")
    assert (
        default_profile_dir().resolve()
        == (cwd_dir / ".asv" / "profiles" / "memray").resolve()
    )


def test_publish_merge(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    src = tmp_path / "profiles" / "memray"
    html = src / "bench.ray_sum.html"
    html.parent.mkdir(parents=True)
    html.write_text("<html>mem</html>", encoding="utf-8")
    register_profile("bench.ray_sum", html, profile_dir=src)

    site = tmp_path / "html"
    site.mkdir()
    (site / "profiles.json").write_text(
        json.dumps({"paths": {"bench.sample_hot": "profiles/tachyon/x.html"}}),
        encoding="utf-8",
    )
    paths = publish(site, from_dir=src, merge=True)
    assert paths["bench.ray_sum"].startswith("profiles/memray/")
    assert paths["bench.sample_hot"] == "profiles/tachyon/x.html"
    assert profile_key("a", 1) == "a@1"
