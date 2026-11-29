"""Build the public analysis bundle and download its pinned, same-origin runtime."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk import model

DEST = ROOT / "web" / "browser_assets"
PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/"
RUNTIME = {
    "pyodide.mjs": "1bb8cc14f9405aaa7cd4e00c12edd0a8539de9cc026618d6ee5a9663f367dc70",
    "pyodide.asm.mjs": "22514b8be6980e28a02c8b1d6387ce8dfe666fc4edf8d547cff5dce29ff4d972",
    "pyodide.asm.wasm": "e14d49ceca9b4a0e274ea918f3a898de2d3880b6e5573a6cfe1a2267ecc70329",
    "python_stdlib.zip": "2bd3394a145bfbbe5bbc9d9d6ab9136abbb986c6fef6c142b3a2962227aa5c28",
    "pyodide-lock.json": "5dc2fc119108bc148c7457dc86e7675b5c87e1cafd420b9c34c1eaef7b36c010",
}
PYPI_WHEELS = ("et_xmlfile==2.0.0", "openpyxl==3.1.5")
ENGINE_FILES = ("__init__.py", "analysis.py", "browser.py", "state.py")


def read(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def download(url, path, digest):
    if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        return
    content = read(url)
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path.name}")
    path.write_bytes(content)


def runtime(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda name: download(PYODIDE + name, directory / name, RUNTIME[name]), RUNTIME))
        packages = json.loads((directory / "pyodide-lock.json").read_text())["packages"]
        pending = ["pandas", "xlrd"]
        names = set()
        while pending:
            name = pending.pop()
            if name not in names:
                names.add(name)
                pending.extend(packages[name]["depends"])
        jobs = [pool.submit(download, "https://raw.githubusercontent.com/pyodide/pyodide/314.0.8/LICENSE",
                            directory / "LICENSE-pyodide.txt",
                            "1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5")]
        for name in sorted(names):
            package = packages[name]
            filename = package["file_name"]
            jobs.append(pool.submit(download, PYODIDE + filename, directory / filename, package["sha256"]))
        wheels = []
        for requirement in PYPI_WHEELS:
            name, version = requirement.split("==")
            metadata = json.loads(read(f"https://pypi.org/pypi/{name}/{version}/json"))
            wheel = next(obj for obj in metadata["urls"] if obj["packagetype"] == "bdist_wheel")
            filename = wheel["filename"]
            wheels.append(filename)
            jobs.append(pool.submit(download, wheel["url"], directory / filename, wheel["digests"]["sha256"]))
        for job in jobs:
            job.result()
    (directory / "excel-wheels.json").write_text(json.dumps(wheels))


def tree_arrays(forest):
    trees = [tree.tree_ for tree in forest.estimators_]
    offsets = np.cumsum([0] + [tree.node_count for tree in trees[:-1]])
    return {
        "roots": offsets.astype(np.int32),
        "feature": np.concatenate([tree.feature for tree in trees]).astype(np.int8),
        "threshold": np.concatenate([tree.threshold for tree in trees]),
        "left": np.concatenate([np.where(t.children_left < 0, -1, t.children_left + i)
                                for t, i in zip(trees, offsets)]).astype(np.int32),
        "right": np.concatenate([np.where(t.children_right < 0, -1, t.children_right + i)
                                 for t, i in zip(trees, offsets)]).astype(np.int32),
        "value": np.concatenate([tree.value.ravel() for tree in trees]),
    }


def bundle(directory):
    trained = model.load(ROOT / "models")
    if trained.card["trained_on"] != "Data sintetis (20.000 siswa)":
        raise ValueError("The public bundle requires the synthetic-data model.")
    forest = io.BytesIO()
    np.savez(forest, **tree_arrays(trained.model))
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / "analysis.zip"
    temporary = output.with_suffix(".tmp")
    files = [
        *sorted((ROOT / "spk").glob("*.py")),
        *sorted((ROOT / "spk" / "data").glob("*.py")),
        ROOT / "spk/data/questionnaire_mapping.json",
        *(ROOT / "web" / name for name in ENGINE_FILES),
        ROOT / "data/demo/demo_class_DUMMY.csv",
        ROOT / "data/synthetic/students_synthetic.csv",
    ]
    with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT))
        archive.writestr("models/model_card.json", json.dumps({
            key: trained.card[key] for key in ("holdout_ids", "safety_threshold")
        }))
        archive.writestr("models/forest.npz", forest.getvalue())
    os.replace(temporary, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle-only", action="store_true", help="Reuse the installed browser runtime")
    args = parser.parse_args()
    if not args.bundle_only:
        runtime(DEST / "runtime")
    bundle(DEST)


if __name__ == "__main__":
    main()
