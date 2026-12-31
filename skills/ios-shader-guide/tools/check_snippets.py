#!/usr/bin/env python3
"""Type-check every ```swift block in references/*.md against the iOS 17 SDK.

The recipes' Metal code is generated from files the demo app compiles, but the
Swift next to it is written by hand. This wraps each block in a small view with
stand-ins for names like `content` or `touch`, then runs `swiftc -typecheck`
in Swift 5 and Swift 6 mode.
Needs Xcode. Usage: python3 tools/check_snippets.py [-v]
"""
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET = "arm64-apple-ios17.0-simulator"

# Names the snippets use without declaring them.
STUBS = {
    "content": "var content: some View { Color.red }",
    "card": "var card: some View { Color.red }",
    "view": "var view: some View { Color.red }",
    "touch": "@State var touch = CGPoint.zero",
    "progress": "@State var progress = 0.5",
    "show": "@State var show = true",
    "size": "var size = CGSize(width: 100, height: 100)",
}
CARD = """
struct CardView: View {
    var index = 0
    var body: some View { Color.red }
}
"""


def blocks(text):
    """Yield (line number, heading, code) for each swift block."""
    heading, code, start = "", None, 0
    for number, line in enumerate(text.splitlines(), 1):
        if code is None and line.startswith("#"):
            heading = line.lstrip("# ")
        elif code is None and line.startswith("```swift"):
            code, start = [], number + 1
        elif code is not None and line.startswith("```"):
            yield start, heading, "\n".join(code)
            code = None
        elif code is not None:
            code.append(line)


def wrap(code):
    """Turn a snippet into a complete Swift file."""
    declarations, body = "", code
    if re.search(r"^(import|struct|final class|func|extension|@Observable)\b", code, re.M):
        declarations, _, body = code.partition("// usage")
    properties = re.findall(r"^@State .*$", body, re.M)
    body = re.sub(r"^@State .*$", "", body, flags=re.M)
    if body.lstrip().startswith("."):
        body = "view\n" + body.lstrip()
    declared = " ".join(properties)
    stubs = [s for name, s in STUBS.items() if not re.search(rf"\bvar {name}\b", declared)]
    source = "import SwiftUI\n" + declarations + CARD
    if body.strip():
        source += (
            "struct Snippet: View {\n" + "\n".join(stubs + properties)
            + "\n@ViewBuilder func snippet(proxy: GeometryProxy, t: Float) -> some View {\n"
            + body
            + "\n}\nvar body: some View { GeometryReader { snippet(proxy: $0, t: 0) } }\n}\n"
        )
    return source


def check(job):
    folder, sdk, version, doc, line, heading, code = job
    work = pathlib.Path(folder) / f"{doc.stem}-{line}-{version}"
    work.mkdir()
    path = work / "Snippet.swift"
    path.write_text(wrap(code))
    files = [str(path)]
    if "struct AnimatedShader" not in code:
        files.append(str(ROOT / "examples/ShaderLab/AnimatedShader.swift"))
    result = subprocess.run(
        ["xcrun", "swiftc", "-typecheck", "-parse-as-library", "-swift-version", version,
         "-sdk", sdk, "-target", TARGET, *files], capture_output=True, text=True)
    errors = [l for l in result.stderr.splitlines() if "error:" in l]
    return result.returncode, f"{doc.name}:{line} ({heading}) Swift {version}", errors


def main():
    verbose = "-v" in sys.argv
    sdk = subprocess.check_output(
        ["xcrun", "--sdk", "iphonesimulator", "--show-sdk-path"], text=True).strip()
    snippets = [(doc, *block) for doc in sorted((ROOT / "references").glob("*.md"))
                for block in blocks(doc.read_text())]
    failed = 0
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(4) as pool:
        jobs = [(folder, sdk, version, *snippet) for version in ("5", "6") for snippet in snippets]
        for code, name, errors in pool.map(check, jobs):
            if code:
                failed += 1
                print("FAIL", name, *errors, sep="\n  ")
            elif verbose:
                print("ok  ", name)
    print(f"{len(snippets)} snippets in Swift 5 and 6 mode, {failed} failed")
    return 1 if failed or not snippets else 0


if __name__ == "__main__":
    sys.exit(main())
