"""Command line entry point for the offline benchmark harness."""

from __future__ import annotations

import argparse
import json
import socket
import sys
from pathlib import Path

from .adapters import (
    AdapterError,
    application_samples,
    evidence_samples,
    simulation_samples,
    write_jsonl,
)
from .compare import compare_files
from .model import BenchmarkError, load_suite
from .report import write_json, write_markdown
from .runner import run_suite
from .unified import (
    UnifiedBenchmarkError,
    load_suite as load_unified_suite,
    render_markdown as render_unified_markdown,
    run_unified,
    write_report as write_unified_report,
)

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_INCONCLUSIVE = 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jcheng-benchmark",
        description=(
            "Offline, read-only benchmark harness. It reads a suite and a "
            "recorded JSONL dataset; it never joins DDS, opens a device or "
            "commands motion."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser(
        "list", help="list suite declarations in a directory"
    )
    list_parser.add_argument("--dir", default="benchmarks/suites")

    validate_parser = subparsers.add_parser(
        "validate", help="validate one or more suite declarations"
    )
    validate_parser.add_argument(
        "--spec", action="append", required=True, help="suite YAML path"
    )

    run_parser = subparsers.add_parser(
        "run", help="run a suite against a JSONL dataset"
    )
    run_parser.add_argument("--spec", required=True, help="suite YAML path")
    run_parser.add_argument("--data", required=True, help="JSONL dataset path")
    run_parser.add_argument("--json", help="write the JSON report here")
    run_parser.add_argument(
        "--markdown", help="write the Markdown report here"
    )
    run_parser.add_argument(
        "--operator", default="unknown", help="operator name for the report"
    )
    run_parser.add_argument(
        "--host", default=socket.gethostname(), help="host name for the report"
    )
    run_parser.add_argument(
        "--note", action="append", default=[], help="repeatable report note"
    )

    unified_parser = subparsers.add_parser(
        "unified", help="run a v2 unified suite and write a run-manifest report"
    )
    unified_parser.add_argument("--spec", required=True, help="v2 suite YAML path")
    unified_parser.add_argument("--data", required=True, help="JSONL sample path")
    unified_parser.add_argument("--repository-sha", required=True, help="source repository SHA")
    unified_parser.add_argument("--backend", default="unknown", help="backend type recorded in the run")
    unified_parser.add_argument("--seed", type=int, default=0, help="random seed")
    unified_parser.add_argument("--json", required=True, help="write the v2 report here")
    unified_parser.add_argument("--markdown", help="write the v2 human-readable report here")
    unified_parser.add_argument("--artifact", action="append", default=[], help="artifact path")
    unified_parser.add_argument("--note", action="append", default=[], help="repeatable note")
    unified_parser.add_argument(
        "--formal",
        action="store_true",
        help="require a signed formal admission record; refusal forces inconclusive",
    )
    unified_parser.add_argument(
        "--signoff",
        help="path to a jcheng.benchmark.formal-signoff.v1 JSON admission record",
    )

    adapt_parser = subparsers.add_parser(
        "adapt", help="convert repository-native records to v2 JSONL samples"
    )
    adapt_parser.add_argument(
        "--kind",
        choices=("simulation", "application", "l2", "l3"),
        required=True,
    )
    adapt_parser.add_argument("--input", action="append", required=True, help="source record path")
    adapt_parser.add_argument("--out", required=True, help="output JSONL path")

    compare_parser = subparsers.add_parser(
        "compare", help="paired bootstrap comparison of two sample files"
    )
    compare_parser.add_argument("--baseline", required=True)
    compare_parser.add_argument("--candidate", required=True)
    compare_parser.add_argument("--field", required=True)
    compare_parser.add_argument(
        "--direction", choices=("lower_is_better", "higher_is_better"), default="lower_is_better"
    )
    compare_parser.add_argument("--seed", type=int, default=0)
    compare_parser.add_argument("--json", help="write the comparison here")
    return parser


def _suite_schema(path: str | Path) -> int:
    import yaml

    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return 0
    return int(data.get("schema_version", 0))


def _describe_suite(path: str | Path) -> str:
    if _suite_schema(path) == 2:
        spec = load_unified_suite(path)
        return (
            f"{spec.suite}\t{spec.level}\t{spec.data_source}\t"
            f"{len(spec.thresholds)} threshold(s)\t{spec.title}"
        )
    spec = load_suite(path)
    return (
        f"{spec.suite}\t{spec.level}\t{spec.data_source}\t"
        f"{len(spec.thresholds)} threshold(s)\t{spec.title}"
    )


def _list_suites(directory: str) -> int:
    paths = sorted(
        path
        for path in Path(directory).glob("*")
        if path.suffix in (".yaml", ".yml") and path.is_file()
    )
    if not paths:
        print(f"no suite declarations in {directory}")
        return EXIT_INCONCLUSIVE
    failures = 0
    for path in paths:
        try:
            print(_describe_suite(path))
        except (BenchmarkError, UnifiedBenchmarkError) as exc:
            print(f"INVALID {path}: {exc}", file=sys.stderr)
            failures += 1
    return EXIT_INCONCLUSIVE if failures else EXIT_PASS


def _validate(specs: list[str]) -> int:
    failures = 0
    for spec_path in specs:
        try:
            print(f"OK {spec_path}: {_describe_suite(spec_path)}")
        except (BenchmarkError, UnifiedBenchmarkError) as exc:
            print(f"INVALID {spec_path}: {exc}", file=sys.stderr)
            failures += 1
    return EXIT_INCONCLUSIVE if failures else EXIT_PASS


def _run(args: argparse.Namespace) -> int:
    spec = load_suite(args.spec)
    report = run_suite(
        spec,
        args.data,
        operator_name=args.operator,
        host=args.host,
        notes=tuple(args.note),
    )
    if args.json:
        write_json(args.json, report)
    if args.markdown:
        write_markdown(args.markdown, report)

    print(
        f"suite: {spec.suite} ({spec.level}, {spec.data_source})"
    )
    print(
        f"dataset: {args.data} "
        f"({report['dataset']['samples']} samples)"
    )
    print(f"result: {report['result']} — {report['result_reason']}")
    for metric_id, metric in report["metrics"].items():
        if metric["kind"] == "success_rate":
            print(f"{metric_id}: rate={metric['rate']:.6g} (count={metric['count']})")
        else:
            print(
                f"{metric_id}: mean={metric['mean']:.6g} "
                f"p95={metric['p95']:.6g} max={metric['max']:.6g} "
                f"{metric['unit']}"
            )
    if args.json:
        print(f"json: {args.json}")
    if args.markdown:
        print(f"markdown: {args.markdown}")

    return {
        "pass": EXIT_PASS,
        "fail": EXIT_FAIL,
        "inconclusive": EXIT_INCONCLUSIVE,
    }[report["result"]]


def _unified(args: argparse.Namespace) -> int:
    report = run_unified(
        suite_path=args.spec,
        data_path=args.data,
        repository_sha=args.repository_sha,
        backend_type=args.backend,
        random_seed=args.seed,
        artifact_paths=tuple(args.artifact),
        notes=tuple(args.note),
        formal=bool(args.formal or args.signoff),
        signoff_path=args.signoff,
    )
    write_unified_report(report, args.json)
    if args.markdown:
        Path(args.markdown).write_text(render_unified_markdown(report), encoding="utf-8")
    print(f"suite: {report['suite']['id']} ({report['suite']['level']}, {report['suite']['data_source']})")
    print(f"evidence class: {report['evidence_class']} (formal eligible: {report['formal_eligible']})")
    print(f"result: {report['result']} — {report['result_reason']}")
    for metric_id, metric in report["metric_results"].items():
        if "rate" in metric:
            print(f"{metric_id}: rate={metric['rate']:.6g} (n={metric['count']})")
        elif "mean" in metric:
            print(
                f"{metric_id}: mean={metric['mean']:.6g} p95={metric['p95']:.6g} "
                f"max={metric['max']:.6g} {metric['unit']}"
            )
    print(f"json: {args.json}")
    return {
        "pass": EXIT_PASS,
        "fail": EXIT_FAIL,
        "inconclusive": EXIT_INCONCLUSIVE,
    }[report["result"]]


def _adapt(args: argparse.Namespace) -> int:
    if args.kind == "simulation":
        samples = []
        for path in args.input:
            samples.extend(simulation_samples(path))
    elif args.kind in ("l2", "l3"):
        samples = []
        for path in args.input:
            samples.extend(evidence_samples(path, args.kind))
    else:
        samples = application_samples(args.input)
    write_jsonl(samples, args.out)
    print(f"wrote {len(samples)} sample(s) to {args.out}")
    return EXIT_PASS


def _compare(args: argparse.Namespace) -> int:
    result = compare_files(
        args.baseline,
        args.candidate,
        field=args.field,
        direction=args.direction,
        seed=args.seed,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return EXIT_FAIL if result["regression"] else EXIT_PASS


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "list":
            return _list_suites(args.dir)
        if args.command == "validate":
            return _validate(args.spec)
        if args.command == "run":
            return _run(args)
        if args.command == "unified":
            return _unified(args)
        if args.command == "adapt":
            return _adapt(args)
        if args.command == "compare":
            return _compare(args)
    except (BenchmarkError, UnifiedBenchmarkError, AdapterError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_INCONCLUSIVE
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_INCONCLUSIVE
    raise AssertionError(f"unhandled command {args.command!r}")


if __name__ == "__main__":
    raise SystemExit(main())
