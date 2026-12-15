"""Check the wire keys exposed by typed helpers. New fields require a review."""

import ast
from pathlib import Path
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = yaml.safe_load((ROOT / "openapi.yaml").read_text())["components"]["schemas"]
PYTHON = ROOT / "python/src/webscrape_ai"
JAVA = ROOT / "java/src/main/java/ai/webscrape/sdk"
TS = (ROOT / "node/src/types.ts").read_text()
GO = "\n".join(
    (ROOT / f"go/{name}.go").read_text()
    for name in ("scrape", "smartscraper", "smartbrowse")
)
RUST = "\n".join(
    (ROOT / f"rust/src/{name}.rs").read_text() for name in ("request", "response")
)

# The existing clients use different names for the same payload.
ALIASES = {
    "SmartBrowseRunDispatchData": "SmartBrowseDispatch",
    "SmartBrowseRunData": "SmartBrowseRun",
    "SmartBrowseUsageData": "SmartBrowseUsage",
}


def block(source, pattern):
    match = re.search(pattern + r"[^\n]*\{\n(.*?)\n}", source, re.S)
    if not match:
        raise ValueError(f"Missing declaration: {pattern}")
    return match[1]


def python_keys(name, request):
    for file in ["client", "async_client"] if request else ["models"]:
        tree = ast.parse((PYTHON / (file + ".py")).read_text())
        if request:
            method = name.removesuffix("Request").lower()
            node = next(
                n
                for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.name == method
            )
            yield file, {arg.arg for arg in node.args.kwonlyargs}
            body = next(
                n
                for n in ast.walk(node)
                if isinstance(n, ast.Call)
                and getattr(n.func, "id", None) == "build_page_body"
            )
            yield file + " serialization", {arg.arg for arg in body.keywords}
        else:
            cls = name.replace("RunDispatchData", "DispatchData")
            node = next(
                n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls
            )
            yield file, {n.target.id for n in node.body if isinstance(n, ast.AnnAssign)}


def fields(name):
    request = name.endswith("Request")
    alias = ALIASES.get(name, name)
    go = alias.replace("SmartBrowseDispatch", "SmartBrowseDispatchData")
    java = alias.replace("SmartScraper", "Smartscraper").replace(
        "SmartBrowseDispatch", "SmartBrowseRunDispatch"
    )
    yield "Go", set(re.findall(r'json:"(\w+)', block(GO, f"type {go} struct")))
    yield (
        "Rust",
        set(re.findall(r"pub (?:r#)?(\w+):", block(RUST, f"pub struct {alias} "))),
    )
    yield (
        "Java",
        set(
            re.findall(
                r'@JsonProperty\("(\w+)"\)', (JAVA / (java + ".java")).read_text()
            )
        ),
    )
    yield from python_keys(name, request)
    ts = block(TS, rf"(?:interface|type) {name}\b")
    if request:
        ts += "\n" + block(TS, "interface BrowserOptions")
    elif "extends Capture" in next(
        line for line in TS.splitlines() if f"interface {name}" in line
    ):
        ts += "\n" + block(TS, "interface Capture")
    keys = set(re.findall(r"^  (\w+)\??:", ts, re.M))
    if request:
        source = TS.split("type ContentSource =", 1)[1].split(
            "interface BrowserOptions"
        )[0]
        keys.update(re.findall(r"(\w+)\??:", source))
    yield "TypeScript", keys


errors = []
for model in (
    "ScrapeRequest",
    "SmartScraperRequest",
    "PageMetadata",
    "ScrapeData",
    "SmartScraperData",
    *ALIASES,
):
    expected = set(SCHEMAS[model]["properties"])
    for language, actual in fields(model):
        if expected != actual:
            errors.append(
                f"{language} {model}: missing {sorted(expected - actual)}, extra {sorted(actual - expected)}"
            )
if errors:
    raise SystemExit("\n".join(errors))
print("Typed model keys match the contract")
