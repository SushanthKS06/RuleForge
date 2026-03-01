# RuleForge

A production-ready No-Code Rule Engine with an LLM Rule Assistant.

## Stack
- Backend: Python, FastAPI, PostgreSQL, Redis, Celery
- Frontend: React, TypeScript, Monaco Editor, Zustand
- LLM: Groq API (`llama-3.3-70b-versatile`)

## Local Development
1. Export your Groq API key: `export GROQ_API_KEY=your_key`
2. Run `docker-compose up --build`
3. Backend docs available at `http://localhost:8000/api/v1/openapi.json`
4. Frontend available at `http://localhost:3000`
5. Prometheus metrics at `http://localhost:9090`

## Production Deployment Guidance
- Use **Kubernetes** with Helm charts.
- Deploy Postgres using an operator (e.g., Zalando Postgres Operator) or managed RDS.
- Deploy Redis using a managed service (AWS Elasticache) or Redis Cluster.
- Add an Ingress controller for the Frontend and API Gateway.
- Set up an external secrets manager (AWS Secrets Manager, HashiCorp Vault) for `GROQ_API_KEY` and DB credentials.
- Enable `PgBouncer` to pool database connections before reaching PostgreSQL.

## CI/CD Suggestions
**CI (Continuous Integration):**
- GitHub Actions pipeline on PR.
- Jobs:
  1. **Linting & Type Checking**: `black`, `flake8`, `mypy` for passing Python code, and `eslint`, `tsc --noEmit` for TypeScript.
  2. **Tests**: Run Pytest unit & integration tests on a spun-up Postgres test container.
  3. **Security Audit**: Run `bandit` and `safety` for dependency vulnerabilities.

**CD (Continuous Deployment):**
- Merge to `main` triggers Docker image build + push to ECR/GCR.
- Triggers ArgoCD or Flux to sync the new Helm chart versions to the Staging Kubernetes cluster.
- Tests (e.g., Playwright) run against Staging.
- Manual approval triggers prod sync.

## Observability & Monitoring
- **Prometheus** scrapes metrics.
- Export FastAPI metrics using `prometheus-fastapi-instrumentator`.
- Export Celery metrics using `celery-exporter`.
- Visualizations via **Grafana**.
- Logs collected via Promtail/Loki or Datadog.
