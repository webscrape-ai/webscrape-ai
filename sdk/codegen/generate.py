"""Generate the low-level API from OpenAPI. Runtime packages need no generator."""

import argparse
from pathlib import Path
import re
import subprocess

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import yaml

HERE = Path(__file__).resolve().parent
SDK = HERE.parent
env = Environment(
    loader=FileSystemLoader(HERE),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
    trim_blocks=True,
    lstrip_blocks=True,
)


def snake(name):
    return re.sub(r"(?<=[a-z])([A-Z])", r"_\1", name.replace("-", "_")).lower()


def operation(method, path, schema):
    name = schema["operationId"]
    if not re.fullmatch("[a-z][a-zA-Z0-9]*", name) or method not in (
        "get",
        "post",
        "delete",
    ):
        raise ValueError(f"Unsupported operation {name} ({method})")
    if not re.fullmatch(r"/[a-z0-9_/{}-]+", path):
        raise ValueError(path)
    params = []
    for p in schema.get("parameters", []):
        kind, key = p["in"], p["name"]
        if kind not in ("path", "query", "header") or not re.fullmatch(
            r"[a-zA-Z][\w-]*", key
        ):
            raise ValueError(p)
        typ = p["schema"]["type"]
        if typ not in ("integer", "string") or (kind == "path") != bool(
            p.get("required")
        ):
            raise ValueError(f"Review parameter {p} for {name}")
        params.append(
            dict(key=key, var=snake(key), kind=kind, typ=typ, optional=kind != "path")
        )
    body = schema.get("requestBody")
    if body:
        if list(body["content"]) != ["application/json"]:
            raise ValueError(f"Review request content for {name}")
        params.append(
            dict(
                key="body",
                var="body",
                kind="body",
                typ="json",
                optional=not body.get("required"),
            )
        )
    params.sort(key=lambda p: p["optional"])
    success = {
        mime
        for code, response in schema["responses"].items()
        if str(code).startswith("2")
        for mime in response["content"]
    }
    if not success or success - {"application/json", "application/octet-stream"}:
        raise ValueError(f"Review response content for {name}")
    if sum(p["kind"] == "header" for p in params) > 1:
        raise ValueError(f"Review multiple request headers for {name}")
    segments = re.split(r"(\{\w+\})", path)
    ids = [segment[1:-1] for segment in segments if segment.startswith("{")]
    if ids != [p["var"] for p in params if p["kind"] == "path"]:
        raise ValueError(path)
    return dict(
        name=name,
        snake=snake(name),
        method=method.upper(),
        path=path,
        segments=segments,
        params=params,
        binary="application/octet-stream" in success,
        body=bool(body),
        optional_body=bool(body and not body.get("required")),
        query=[p for p in params if p["kind"] == "query"],
        headers=[p for p in params if p["kind"] == "header"],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    spec = yaml.safe_load((SDK / "openapi.yaml").read_text())
    ops = [
        operation(method, path, schema)
        for path, methods in spec["paths"].items()
        for method, schema in methods.items()
    ]
    if len({op["snake"] for op in ops}) != len(ops):
        raise ValueError("Duplicate operation name")
    outputs = {
        "go/api.gen.go": "go.j2",
        "node/src/api.ts": "node.j2",
        "python/src/webscrape_ai/api.py": "python.j2",
        "java/src/main/java/ai/webscrape/sdk/Api.java": "java.j2",
        "rust/src/api.rs": "rust.j2",
        "rust/src/blocking_api.rs": "rust.j2",
        "API.md": "api.md.j2",
    }
    stale = []
    for target, template in outputs.items():
        text = env.get_template(template).render(
            ops=ops, blocking="blocking" in target, rates=spec["x-credits"]
        )
        if target.endswith(".go"):
            text = subprocess.check_output(["gofmt"], input=text, text=True)
        text = text.rstrip() + "\n"
        file = SDK / target
        if not file.exists() or file.read_text() != text:
            if args.check:
                stale.append(target)
            else:
                file.write_text(text)
    if stale:
        raise SystemExit("Run make generate to update " + ", ".join(stale))
    print(f"{len(ops)} operations across five SDKs")


if __name__ == "__main__":
    main()
