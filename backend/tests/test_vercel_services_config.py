"""Validation tests for root Vercel Services configuration and FastAPI entrypoint."""

import json
from pathlib import Path


def test_root_vercel_services_config_invariants() -> None:
    """Verify root vercel.json conforms to Vercel Services rules and repo layout."""
    repo_root = Path(__file__).resolve().parents[2]
    vercel_path = repo_root / "vercel.json"
    assert vercel_path.exists(), "Root vercel.json must exist"

    config = json.loads(vercel_path.read_text(encoding="utf-8"))

    # No service-level build keys at top level when services is present
    forbidden_top_level = {
        "functions",
        "installCommand",
        "buildCommand",
        "devCommand",
        "ignoreCommand",
        "outputDirectory",
        "framework",
    }
    assert not (forbidden_top_level & set(config.keys()))

    services = config["services"]
    assert services["backend"] == {
        "root": "backend",
        "framework": "fastapi",
        "entrypoint": "app/main.py",
    }
    assert services["frontend"] == {
        "root": "frontend",
        "framework": "vite",
        "installCommand": "npm ci",
        "buildCommand": "npm run build",
        "outputDirectory": "dist",
    }

    # No unnecessary server-side bindings on static Vite SPA
    assert "bindings" not in services["frontend"]
    assert "bindings" not in services["backend"]

    # Entrypoint file must exist under backend root
    assert (repo_root / "backend" / services["backend"]["entrypoint"]).is_file()

    # Rewrites: /api/(.*) -> backend must precede SPA fallback and /(.*) -> frontend
    rewrites = config["rewrites"]
    assert len(rewrites) == 3
    assert rewrites[0] == {"source": "/api/(.*)", "destination": {"service": "backend"}}
    assert rewrites[1] == {
        "source": "/((?!api/|assets/|.*\\..*).*)",
        "destination": {"service": "frontend", "path": "/index.html"},
    }
    assert rewrites[2] == {"source": "/(.*)", "destination": {"service": "frontend"}}
