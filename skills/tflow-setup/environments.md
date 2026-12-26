# Environments

The goal is to work out where commands and exports run and what each environment allows, so the agent acts with confidence where risk is low and stops where it's high.

Agents tend to fear the wrong thing. They avoid staging, which exists to be broken, and still take risks near prod. An explicit tier per environment fixes both: staging becomes a place to act freely, and prod becomes a place to stop.

## 1. Where builds and tests run

Read `runtime` from detect:

- `heavy_build` (maven, gradle, compose, dotnet) is a sign that a laptop may not be the place to build. A Java monorepo or a full compose stack is often more than the dev machine can carry.
- `ci` means a pipeline already runs the tests.

Default to **local** when `heavy_build` is empty, with `ci` (if any) as the second check, and don't ask. Ask once, recommended option first, only when `heavy_build` is set or the README points elsewhere. Only offer options that fit the project:

- **local**: run commands on this machine.
- **remote host**: a VPS, a home server, or a tailnet machine, reached by an ssh alias (e.g. `ssh build-box`). Record the alias and the repo path on the host, never IPs, keys or passwords. How code gets there:
  - **git** (push a branch, the host pulls) is reproducible and the safe default;
  - **rsync** iterates faster. In private mode it must exclude the agent files and must never follow symlinks (`-L`), or the companion content gets copied onto the server.
- **agent on the host**: the agent itself runs where the code builds, through a linked T3 environment or a CLI agent on the VPS. Nothing has to be synced.
- **CI only**: push a branch and read the pipeline result. It's slow but needs nothing local. Fits when the user can't build anywhere else.

**Data:** take it from the repo (seed scripts, `.env.example`, compose files). Ask only when the project clearly uses a database and the repo doesn't say which. "Don't use local data" is a real preference; record it.

## 2. Risk tier per environment

These are pureko's risk tiers, applied to environments:

| Tier | Typical env | What the agent does |
|---|---|---|
| 1, comes back | local, preview deploys, a personal staging | acts freely: build, deploy, migrate, reset data, load-test |
| 2, costs others | shared staging or dev that QA or teammates use | acts freely on reads and deploys. Asks before anything that wipes or reseeds shared data |
| 3, real users | prod | read-only by default: logs, metrics, read queries. Any write needs approval per action, with the exact command shown first |

Fill from evidence (`env_files`, `deploy_files`, `ci`) without asking: local is tier 1, and any deploy target whose tier the repo doesn't state is tier 3 until the user says otherwise. An environment nobody mentions isn't guessed: it stays unknown, and the agent treats unknown as tier 3. Flag consequential assumptions in the setup summary.

## Output

A table for `AGENTS.md`. The agent follows it every turn, so it should say each environment's tier outright:

```
## Where things run
| env | how to reach | tier | notes |
|---|---|---|---|
| build/test | ssh build-box, ~/src/app | 1 | gradle too heavy for the laptop |
| staging | deploy: `make deploy-staging` | 1 | use it freely: break it, reset it |
| prod | read-only: logs via `kubectl logs -n prod` | 3 | every write: show the command, wait for a yes |
Data: shared staging DB; no local seed.
```

Secrets never go in this table or anywhere tflow writes: no tokens, passwords, IPs or connection strings. Name the alias, the env var or the secret manager entry instead.
