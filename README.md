# Secure CI/CD Pipeline

A DevSecOps pipeline built with GitHub Actions for a small Flask app. Every push and pull request is checked automatically, and the Docker image is published from `main` only if all checks pass.

## Pipeline

```mermaid
flowchart TD
    A[Push or pull request] --> B[Gitleaks: secrets]
    B --> C[Semgrep: code flaws]
    C --> D[pytest: app works]
    D --> E[Docker build]
    E --> F[Trivy: image vulnerabilities]
    F --> G[OWASP ZAP: web headers]
    G --> H[Publish image from main]
```

| Tool | Purpose | Build fails when |
|---|---|---|
| Gitleaks | Secret scanning | A secret is detected |
| Semgrep | Static code analysis | An ERROR-severity finding is detected |
| pytest | Functional test | The home page test fails |
| Trivy | Image and dependency scanning | A fixable HIGH or CRITICAL vulnerability is found |
| OWASP ZAP | Passive baseline scan | A required security header is missing |

**Stack:** Python, Flask, Gunicorn, Docker, GitHub Actions, GitHub Container Registry

## Run locally

Requires Git, Python 3.13 and Docker.

```bash
git clone https://github.com/YOUR_USERNAME/Secure-CI-CD-pipeline.git
cd Secure-CI-CD-pipeline
python -m venv .venv
source .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt pytest
python -m pytest
docker build -t secure-app .
docker run --rm -p 5000:5000 secure-app
```

Open http://localhost:5000.

## Demo: blocking a SQL injection

On a separate branch, I added a route that built a SQL query from user input:

```python
db.execute(f"SELECT * FROM users WHERE name = '{name}'")
```

Semgrep flagged it and stopped the pipeline:

![Semgrep step failing](docs/screenshots/semgrep-blocked.png)

![SQL injection finding](docs/screenshots/semgrep-finding.png)

The fix was a parameterised query:

```python
db.execute("SELECT * FROM users WHERE name = ?", (name,))
```

The demo route was then removed.

## Vulnerabilities found by Trivy

Trivy reported 5 HIGH findings in `msgpack`, `setuptools` and `urllib3`, which were most likely bundled with `pip` in the base image. The app does not need `pip` at runtime, so I removed it in the `Dockerfile`, and the scan then passed.

## Troubleshooting

**Missing Flask import.** The test step caught that the app could not start.

![pytest NameError](docs/screenshots/pytest-error.png)

**Image name mismatch.** The build and scan steps used different image names. Using `secure-app` in both fixed it.

![Trivy cannot find the image](docs/screenshots/trivy-image-error.png)

## Limitations and next steps

- ZAP runs a passive baseline scan, not an active attack.
- Publishing pushes the image to a registry; it does not deploy a live app.
- Scanners can miss flaws, especially in business logic.
- Next: sign images with Cosign, generate an SBOM with Syft and deploy to Kubernetes.
