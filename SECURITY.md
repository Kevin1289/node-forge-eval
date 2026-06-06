# Security

## Reporting a vulnerability

Please report security issues privately via GitHub's **"Report a vulnerability"**
(Security → Advisories) rather than opening a public issue.

## Scope & expectations

`node-forge-eval` is a research/benchmark tool, not a production service.

- **No secrets in the repo.** Do not commit `.env`, API keys, or credentials.
  Excluded by `.gitignore`. The benchmark needs no credentials.
- **No code execution of inputs.** The validator only parses node-graph JSON; it
  does not execute anything. There is no network access in grading or the dashboard.
