"""Offline checks for build input filtering and configuration handling."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BuildInputs(unittest.TestCase):
    def test_ignore_rules(self):
        paths = ["env_dev.json", "backend/env.json", "frontend/.env.production",
                 "frontend/public/credentials.json", ".history/file", ".tmp/file",
                 "gha-creds-example.json", "frontend/node_modules/file", "snapshot.tar.gz",
                 "backend/app/private.pem", "frontend/src/secret.zip"]
        for filename in (".gitignore", ".dockerignore", ".gcloudignore"):
            # Run each policy in isolation. Docker requires explicit recursive globs.
            with tempfile.TemporaryDirectory() as temp:
                subprocess.run(["git", "init", "-q"], cwd=temp, check=True)
                rules = (ROOT / filename).read_text()
                if filename == ".dockerignore":
                    rules = "\n".join(line for line in rules.splitlines() if line.startswith("**/"))
                (Path(temp) / ".gitignore").write_text(rules)
                result = subprocess.run(
                    ["git", "-c", "core.ignorecase=false", "check-ignore", "-z", "--stdin"],
                    input="\0".join(paths + ["frontend/src/main.tsx", "frontend/public/icons/app.png"]),
                    text=True, capture_output=True, cwd=temp, check=True,
                )
                self.assertEqual(result.stdout.rstrip("\0").split("\0"), paths, filename)

    def test_configuration_filters(self):
        marker = "synthetic-private-value"
        config = dict(VITE_CLERK_PUBLISHABLE_KEY="pk_test_example",
                      VITE_GAPI_KEY="AIzaExample",
                      VITE_GDRIVE_CLIENT_ID="example.apps.googleusercontent.com",
                      CLERK_SECRET_KEY=marker, GOOGLE_APPLICATION_CREDENTIALS_JSON=marker)
        for name in ("01-load-frontend-env", "05-verify-secret-parsing"):
            script = (ROOT / "ci" / (name + ".sh")).read_text()
            code = script.split("python3 -c '", 1)[1].rstrip()[:-1]
            with tempfile.TemporaryDirectory() as temp:
                for payload, success in [(marker, False), (json.dumps(config), True)]:
                    result = subprocess.run(
                        [sys.executable, "-c", code.replace('Path("/workspace")', 'Path(".")')],
                        input=payload, text=True, capture_output=True, cwd=temp,
                    )
                    self.assertEqual(result.returncode == 0, success)
                    self.assertNotIn(marker, result.stdout + result.stderr)
                files = list(Path(temp).iterdir())
                self.assertEqual(len(files), 3 if name.startswith("01") else 0)
                for file in files:
                    self.assertNotIn(marker, file.read_text())


if __name__ == "__main__":
    unittest.main()
