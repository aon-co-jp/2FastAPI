# -*- coding: utf-8 -*-
"""Target "RFastAPI": the converted FastAPI app plus a launcher that calls rfastapi.accelerate(app)."""
from __future__ import annotations

import os


def _write(path: str, data: str, mode: str) -> None:
    with open(path, mode, encoding="utf-8", newline="\n") as fh:
        fh.write(data)


def apply_rfastapi(p, out_dir: str) -> None:
    entry = "main" if p.kind == "django" else (os.path.splitext(p.entry)[0].replace(os.sep, ".").replace("/", ".") or "main")
    _write(
        os.path.join(out_dir, "run_rfastapi.py"),
        "# RFastAPI: the converted FastAPI app with Rust route acceleration.\n"
        "# Run: uvicorn run_rfastapi:app --reload\n"
        "import rfastapi\n"
        "from %s import app\n\n"
        "rfastapi.accelerate(app)  # call after all routes are registered\n" % entry,
        "w",
    )
    _write(os.path.join(out_dir, "requirements.txt"), "fastapi\nuvicorn\nopentelemetry-api!=1.46.0\nrfastapi\n", "w")
    rp = os.path.join(out_dir, "CONVERSION_REPORT.md")
    if os.path.isfile(rp):
        _write(
            rp,
            "\n## RFastAPI\n\nRun `pip install -r requirements.txt` then `uvicorn run_rfastapi:app --reload` "
            "(plain FastAPI behaviour if the Rust extension is unavailable).\n",
            "a",
        )
