from __future__ import annotations

from pathlib import Path

import yaml

from jcheng_benchmark import __version__
from jcheng_benchmark.model import load_suite

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_package_and_manifest() -> None:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    manifest = yaml.safe_load(
        (ROOT / "capability.yaml").read_text(encoding="utf-8")
    )
    assert version == __version__ == manifest["version"]


def test_capability_manifest_is_offline_and_read_only() -> None:
    manifest = yaml.safe_load(
        (ROOT / "capability.yaml").read_text(encoding="utf-8")
    )
    assert manifest["name"] == "jcheng-benchmark"
    assert manifest["layer"] == "bench"
    assert manifest["status"] == "experimental"
    assert manifest["hardware_access"]["kind"] == "none"
    assert manifest["motion_authority"] == "none"
    assert manifest["control_path"] == "none"
    assert manifest["fail_closed"] is True
    assert manifest["topics"] == {"subscribes": [], "publishes": []}
    assert manifest["runtime_roles"]


def test_every_shipped_suite_validates() -> None:
    import yaml
    from jcheng_benchmark.unified import load_suite as load_unified_suite

    paths = sorted((ROOT / "benchmarks" / "suites").glob("*.yaml"))
    assert paths, "at least one suite declaration must ship"
    for path in paths:
        version = yaml.safe_load(path.read_text(encoding="utf-8")).get("schema_version")
        spec = load_unified_suite(path) if version == 2 else load_suite(path)
        assert spec.metrics
