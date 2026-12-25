# SOCMan

SOCMan is a static social-content planning preview.

## Deploy to GitHub Pages

The repository includes a GitHub Actions workflow that publishes the `docs/` directory.

1. Push changes to `main`.
2. Open the repository's **Settings** > **Pages**.
3. Under **Build and deployment**, select **GitHub Actions**.
4. Use the **SOCMan Pages** workflow run to confirm the deployment.

The public Pages deployment is a preview only. Facebook publishing remains local-only because the Python gateway requires server-side credentials and is not safe to expose as-is.

## Run locally

```bash
python facebook_app.py
```
