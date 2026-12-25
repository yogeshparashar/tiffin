# Tiffin

A small lunch-ordering service used as the practice project in the RabbitHole course "DevOps and Cloud".
It is deliberately small, so that the whole path from a commit to a running service fits in your head.

## Run it

```
pip install -r requirements.txt
python app.py            # http://localhost:8000, SQLite file
python -m unittest -v    # six tests
docker compose up        # the same service with PostgreSQL
```

## What is here

| Path | What it is |
|---|---|
| `app.py`, `store.py`, `static/` | the service |
| `test_app.py`, `smoke.py` | tests, and a check of a running copy |
| `migrations/` | database changes, in order |
| `Dockerfile`, `compose.yaml` | the image, and a local run with a database |
| `.github/workflows/pipeline.yml` | test, build the image, staging, production |
| `k8s/`, `deploy.sh` | how it runs on a cluster, and how a release is rolled out and back |
| `infra/main.tf` | the cloud resources, as code |
| `monitoring/` | what is measured, and the alert rule |

## The pipeline in your own copy

The pipeline is green in any copy, with no edits and no cloud account. In a fork, open the **Actions** tab first
and switch workflows on: GitHub keeps them off in a new fork. Then push a commit. A pull request runs the
`test` job only. A push to `main` also runs `image`, which builds the image and pushes it to
`ghcr.io/<your GitHub name, in small letters>/tiffin`; it appears under **Packages** in your profile.
The `staging` and `production` jobs are skipped until the repository has a variable called `GCP_PROVIDER`
(Settings, then Secrets and variables, then Actions, then Variables). They need a cloud project; the course
explains what each needs, and what is left out on purpose.

See real runs under the **Actions** tab of https://github.com/yogeshparashar/tiffin.
