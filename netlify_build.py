import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
PUBLISH_DIR = ROOT / "dist"
STATIC_URL_PATTERN = re.compile(
    r"\{\{\s*url_for\('static',\s*filename='([^']+)'\)\s*\}\}"
)


def main():
    backend_url = os.environ.get("BACKEND_URL", "").strip().rstrip("/")
    if backend_url:
        parsed_url = urlparse(backend_url)
        if not parsed_url.netloc or parsed_url.path not in ("", "/"):
            raise SystemExit("BACKEND_URL must be a service origin without a path.")
        if parsed_url.scheme != "https" and not (
            parsed_url.scheme == "http"
            and parsed_url.hostname in ("localhost", "127.0.0.1")
        ):
            raise SystemExit("BACKEND_URL must use HTTPS.")
        if parsed_url.query or parsed_url.fragment:
            raise SystemExit("BACKEND_URL must not include a query or fragment.")

    template_file = ROOT / "templates" / "index.html"
    if not template_file.exists():
        template_file = ROOT / "college chatbot" / "templates" / "index.html"

    template = template_file.read_text(encoding="utf-8")
    page = STATIC_URL_PATTERN.sub(r"/static/\1", template)
    if "{{" in page or "}}" in page:
        raise SystemExit("Unconverted template syntax remains in index.html.")

    if PUBLISH_DIR.exists():
        shutil.rmtree(PUBLISH_DIR)
    (PUBLISH_DIR / "static").mkdir(parents=True)
    (PUBLISH_DIR / "index.html").write_text(page, encoding="utf-8")

    # Copy static assets
    shutil.copytree(
        ROOT / "static",
        PUBLISH_DIR / "static",
        dirs_exist_ok=True
    )

    # Place PWA manifest and service worker at root of publish dir
    manifest_src = ROOT / "static" / "manifest.json"
    if manifest_src.exists():
        shutil.copy2(manifest_src, PUBLISH_DIR / "manifest.json")

    sw_src = ROOT / "static" / "sw.js"
    if sw_src.exists():
        shutil.copy2(sw_src, PUBLISH_DIR / "sw.js")

    # Ensure netlify/functions has chat-engine.js
    functions_dir = ROOT / "netlify" / "functions"
    functions_dir.mkdir(parents=True, exist_ok=True)
    engine_src = ROOT / "static" / "chat-engine.js"
    if engine_src.exists():
        shutil.copy2(engine_src, functions_dir / "chat-engine.js")

    # Write Netlify redirects
    if backend_url:
        redirects_content = (
            "# Proxy API calls to external backend service\n"
            f"/chat {backend_url}/chat 200\n"
            f"/transcribe {backend_url}/transcribe 200\n"
            f"/feedback {backend_url}/feedback 200\n"
        )
    else:
        redirects_content = (
            "# Serverless 24/7 Netlify Function API routes\n"
            "/chat /.netlify/functions/chat 200\n"
            "/feedback /.netlify/functions/feedback 200\n"
        )

    (PUBLISH_DIR / "_redirects").write_text(redirects_content, encoding="utf-8")
    print("Netlify build completed successfully into dist/")


if __name__ == "__main__":
    main()
