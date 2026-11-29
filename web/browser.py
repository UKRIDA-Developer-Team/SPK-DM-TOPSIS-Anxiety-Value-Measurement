"""Session-local analysis entry point for the browser worker."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import BadZipFile

import numpy as np

from spk.data.repository import from_upload
from spk.data.schema import StudentData
from spk.inference import TrainedModel

from . import analysis
from .state import AppState

ROOT = Path(__file__).resolve().parents[1]
MAX_IMPORTS = 10


class BrowserForest:
    """Evaluate the exported sklearn tree arrays with the same float32 inputs."""

    def __init__(self, arrays):
        self.roots = arrays["roots"]
        self.feature = arrays["feature"]
        self.threshold = arrays["threshold"]
        self.left = arrays["left"]
        self.right = arrays["right"]
        self.value = arrays["value"]

    def predict(self, features):
        values = np.asarray(features, dtype=np.float32)
        result = np.zeros(len(values))
        rows = np.arange(len(values))
        for root in self.roots:
            node = np.full(len(values), root, dtype=np.int32)
            active = self.left[node] != -1
            while active.any():
                branches = node[active]
                columns = self.feature[branches]
                go_left = values[rows[active], columns] <= self.threshold[branches]
                node[active] = np.where(go_left, self.left[branches], self.right[branches])
                active = self.left[node] != -1
            result += self.value[node]
        return result / len(self.roots)


class BrowserSession(AppState):
    def __init__(self):
        card = json.loads((ROOT / "models" / "model_card.json").read_text())
        with np.load(ROOT / "models" / "forest.npz", allow_pickle=False) as arrays:
            trained = TrainedModel(BrowserForest(arrays), card)
        super().__init__(trained)
        self.imports: dict[str, StudentData] = {}
        self.next_import = 1

    def dataset(self, src):
        if src in self.imports:
            return self.imports[src]
        return super().dataset(src)

    def sources(self):
        return super().sources() + list(reversed(self.imports.items()))

    def import_class(self, content, name):
        # Drop the raw file after parsing. Only the validated table stays in the worker.
        data = from_upload(content, name)
        src = f"import:{self.next_import}"
        self.next_import += 1
        self.imports[src] = data
        if len(self.imports) > MAX_IMPORTS:
            oldest = next(iter(self.imports))
            del self.imports[oldest]
            for key in list(self._cache):
                if key[0] == oldest:
                    del self._cache[key]
        return {
            "src": src, "name": data.name, "n": len(data.frame),
            "dropped": len(data.report.get("dropped_ids", [])),
            "duplicates": int(data.report.get("duplicates_removed", 0)),
            "straight_lining": int(data.report.get("straight_lining_rows", 0)),
        }

    def dispatch(self, action, options, content=None):
        args = json.loads(options)
        if action == "meta":
            out = analysis.source_meta(self)
        elif action == "import":
            try:
                out = self.import_class(content.to_bytes(), args["name"])
            except BadZipFile:
                out = {"error": "Berkas Excel rusak atau tidak dapat dibaca."}
            except (ValueError, ImportError, OSError) as error:
                out = {"error": str(error)[:300]}
        else:
            settings = analysis.Settings(args.get("settings", {}), self)
            if action == "class":
                out = analysis.class_list(self, settings)
            elif action == "student":
                out = analysis.student_detail(self, settings, args["id"])
            elif action == "export":
                out = analysis.flagged_csv(self, settings)
            elif action == "screen":
                out = analysis.assess_screening(self, settings, args["answers"])
            elif action == "check":
                out = analysis.check_student(self, settings, args["answers"])
            else:
                raise ValueError("Operasi analisis tidak dikenal.")
        return json.dumps(out, allow_nan=False)
