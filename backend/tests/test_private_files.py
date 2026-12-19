from flask import Flask

from app.bootstrap.web import register_spa_routes


def test_private_paths_bypass_static_and_spa(tmp_path):
    (tmp_path / "index.html").write_text("reader")
    (tmp_path / "ocr-runtime").mkdir()
    (tmp_path / "ocr-runtime/dict.dat.gz").write_bytes(b"dictionary")
    (tmp_path / "ocr-runtime/env_dev.json").write_text("synthetic")
    (tmp_path / ".env").write_text("synthetic")
    app = Flask(__name__, static_folder=str(tmp_path), static_url_path="")
    register_spa_routes(app)
    client = app.test_client()
    for path in ("/.env", "/%2eenv.local", "/assets/ENV_DEV.JSON", "/.git/config",
                 "/ocr-runtime/env_dev.json", "/nested/credentials.json", "/env.json",
                 "/.history/file", "/snapshot.tar.gz", "/secrets/key", "/private.pem"):
        response = client.get(path)
        assert response.status_code == 404
        assert not response.data
        assert client.head(path).status_code == 404
    assert client.get("/reader/chapter.1").data == b"reader"
    assert client.get("/ocr-runtime/dict.dat.gz").data == b"dictionary"
    assert client.get("/api/missing").status_code == 404
