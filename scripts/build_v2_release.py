# SPDX-License-Identifier: MIT
"""Build and verify deterministic Flood v2 preprint release assets."""

import argparse
import gzip
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
SOURCE = PAPER / "source"
OUTPUT = ROOT / "output"
PDF = PAPER / "Flood_v2_Preprint.pdf"
BUNDLE = PAPER / "Flood_v2_arXiv_Source.tar.gz"
SUMS = PAPER / "SHA256SUMS"
SOURCE_DATE_EPOCH = 1787068800
RELEASE_FILES = (
    PAPER / "Flood_Preprint.pdf",
    PAPER / "Flood_arXiv_Source.tar.gz",
    PDF,
    BUNDLE,
)


def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_figure_check():
    completed = subprocess.run(
        [sys.executable, "scripts/build_shifted_figures.py", "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode:
        raise RuntimeError(completed.stdout + completed.stderr)


def source_dependencies():
    pending = [Path("main.tex")]
    found = set()
    while pending:
        relative = pending.pop()
        if relative in found:
            continue
        path = SOURCE / relative
        if not path.is_file():
            raise RuntimeError("missing LaTeX dependency: {}".format(relative))
        found.add(relative)
        text = path.read_text(encoding="utf-8")
        for raw in re.findall(r"\\input\{([^}]+)\}", text):
            child = Path(raw if Path(raw).suffix else raw + ".tex")
            pending.append(child)
        for raw in re.findall(r"\\bibliography\{([^}]+)\}", text):
            for item in raw.split(","):
                pending.append(Path(item.strip() + ".bib"))
    return sorted(found, key=lambda path: path.as_posix())


def build_source_bundle():
    output = io.BytesIO()
    with gzip.GzipFile(
        filename="",
        mode="wb",
        fileobj=output,
        mtime=SOURCE_DATE_EPOCH,
    ) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as archive:
            for relative in source_dependencies():
                payload = (SOURCE / relative).read_bytes()
                info = tarfile.TarInfo(relative.as_posix())
                info.size = len(payload)
                info.mode = 0o644
                info.uid = 0
                info.gid = 0
                info.uname = ""
                info.gname = ""
                info.mtime = SOURCE_DATE_EPOCH
                archive.addfile(info, io.BytesIO(payload))
    return output.getvalue()


def build_pdf():
    with tempfile.TemporaryDirectory(prefix="flood-v2-build-") as directory:
        build_dir = Path(directory)
        environment = os.environ.copy()
        environment["SOURCE_DATE_EPOCH"] = str(SOURCE_DATE_EPOCH)
        environment["TZ"] = "UTC"
        completed = subprocess.run(
            ["tectonic", "main.tex", "--outdir", str(build_dir), "--keep-logs"],
            cwd=SOURCE,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode:
            raise RuntimeError(completed.stdout + completed.stderr)
        log_path = build_dir / "main.log"
        if not log_path.is_file():
            raise RuntimeError("Tectonic did not retain main.log")
        log = log_path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"FLOOD_MAIN_TEXT_END_PAGE=(\d+)", log)
        if not match:
            raise RuntimeError("main-text page marker is absent from main.log")
        page = int(match.group(1))
        if not 10 <= page <= 12:
            raise RuntimeError("main-text page gate failed: {} not in 10..12".format(page))
        return (build_dir / "main.pdf").read_bytes(), page


def expected_sums(pdf_payload, bundle_payload):
    digests = {
        RELEASE_FILES[0]: sha256_file(RELEASE_FILES[0]),
        RELEASE_FILES[1]: sha256_file(RELEASE_FILES[1]),
        PDF: sha256_bytes(pdf_payload),
        BUNDLE: sha256_bytes(bundle_payload),
    }
    return "".join(
        "{}  {}\n".format(digests[path], path.relative_to(ROOT).as_posix())
        for path in RELEASE_FILES
    )


def build(check):
    run_figure_check()
    for legacy in RELEASE_FILES[:2]:
        if not legacy.is_file():
            raise RuntimeError("missing retained v1 asset: {}".format(legacy))
    pdf_payload, page = build_pdf()
    bundle_payload = build_source_bundle()
    sums_payload = expected_sums(pdf_payload, bundle_payload)

    if check:
        expected = {
            PDF: pdf_payload,
            BUNDLE: bundle_payload,
            SUMS: sums_payload.encode("utf-8"),
        }
        for path, payload in expected.items():
            if not path.is_file() or path.read_bytes() != payload:
                raise RuntimeError("release asset is stale or missing: {}".format(path))
        print("PASS: Flood v2 release assets verified (main text ends on page {})".format(page))
        return

    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "main.pdf").write_bytes(pdf_payload)
    PDF.write_bytes(pdf_payload)
    BUNDLE.write_bytes(bundle_payload)
    SUMS.write_text(sums_payload, encoding="utf-8")
    print("PASS: built Flood v2 release assets (main text ends on page {})".format(page))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed assets")
    arguments = parser.parse_args()
    try:
        build(arguments.check)
    except (OSError, RuntimeError) as error:
        print("FAIL: {}".format(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
