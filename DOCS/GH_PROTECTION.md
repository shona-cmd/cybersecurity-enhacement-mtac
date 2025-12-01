Branch protection and secrets setup

After pushing the repository, enable recommended protections and secrets.

Using GitHub UI:
1. Go to Settings -> Branches -> Add rule for `main`.
2. Require pull request reviews before merging.
3. Require status checks to pass (select the CI workflow `CI-Tests`).
4. Require signed commits or linear history as desired.

Add repository secrets (Settings -> Secrets -> Actions):
- ZTA_SECRET_KEY: long random secret for JWT
- LEDGER_DB (if using remote DB credentials)

Using `gh` CLI (example):

```bash
# add a secret
echo -n "supersecretvalue" | gh secret set ZTA_SECRET_KEY --repo shona-cmd/cybersecurity-enhacement-mtac
```

NOTE: Adjust names and values to your deployment environment. Use a secret manager for production.
