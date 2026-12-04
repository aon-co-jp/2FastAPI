import sys

from tofastapi.safety_target import protect_source
from tofastapi.scan import convert_project_to, scan

SRC = '''from flask import Flask, request

app = Flask(__name__)


@app.route("/echo", methods=["POST"])
def echo():
    return request.get_json()


if __name__ == "__main__":
    app.run()
'''


def test_converted_app_limits_bodies_and_sends_nosniff(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    src = tmp_path / "src"
    src.mkdir()
    (src / "safeapp.py").write_text(SRC, encoding="utf-8")
    out = tmp_path / "out"
    projects = scan(str(src))
    assert len(projects) == 1
    convert_project_to(projects[0], str(out))
    monkeypatch.syspath_prepend(str(out))
    sys.modules.pop("fa_safety", None)
    sys.modules.pop("safeapp", None)
    import safeapp

    client = TestClient(safeapp.app)
    ok = client.post("/echo", json={"a": 1})
    assert ok.status_code == 200 and ok.json() == {"a": 1}
    assert ok.headers["x-content-type-options"] == "nosniff"
    big = client.post("/echo", content=b"x" * 100_000)
    assert big.status_code == 413
    chunked = client.post("/echo", content=iter([b"x" * 40_000, b"x" * 40_000]))
    assert chunked.status_code == 413


def test_protection_is_inserted_before_the_main_guard():
    code = "app = FastAPI()\n\nif __name__ == '__main__':\n    uvicorn.run(app)\n"
    new = protect_source(code)
    assert new.index("protect(app)") < new.index("if __name__")
    assert protect_source("def create_app():\n    return FastAPI()\n") is None
