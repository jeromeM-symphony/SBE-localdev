# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, Copilot, etc.) working in this repository.

## What this repo is

**SBE-localdev** is the local development environment for Symphony Backend Ecosystem (SBE) services. Everything lives in `infrastructure/`: a Docker Compose stack that runs the datastores and GCP emulators SBE services depend on (MongoDB, Bigtable, Pub/Sub, Redis), and seeds them automatically.

## Layout

```
infrastructure/
  docker-compose.yaml            # the whole stack
  init_datastores.sh             # LEGACY manual init: superseded by compose, see below
  mongodb/
    data/mtc/                    # seed data: gzip mongodump of the `mtc` database (311 files)
    scripts/01-createMtcDB.js    # creates the `dbadmin` users (runs on first container creation)
    scripts/02-restore.sh        # mongorestore of data/ (runs on first container creation)
  bigtable/scripts/setup_bigtable.py   # creates 45+ tables, column families, GC rules
  pubsub/scripts/setup_pubsub.py       # creates topics and subscriptions
```

## Infrastructure

Run all compose commands from `infrastructure/`. The Compose project name comes from that folder, so the network is `infrastructure_default`.

```bash
cd infrastructure
docker compose up -d                 # start everything; seeding is automatic
docker compose up -d redis           # start a single service
docker compose ps                    # STATUS should show (healthy) for each service
docker compose logs -f gcloud-emulators-init
docker compose down -v               # stop and DELETE all data
docker compose config                # validate the file after editing it
```

### Services

| Service | Host port → container | Image | Notes |
|---|---|---|---|
| `mongodb` | `127.0.0.1:27017` → 27017 | `mongo:8` | root `root`/`example`; app user `dbadmin`/`password`; DB `mtc` |
| `bigtable` | `127.0.0.1:9986` → 8086 | `google/cloud-sdk:emulators` (amd64) | project `sym-gke-emul-data-01`, instance `sbe-instance` |
| `pubsub` | `127.0.0.1:9985` → 8085 | `google/cloud-sdk:emulators` (amd64) | project `sym-gke-emul-data-01` |
| `redis` | `127.0.0.1:6379` → 6379 | `redis:7` | no auth |
| `gcloud-emulators-init` | none | `python:3.12-slim` | one-shot job that seeds Bigtable and Pub/Sub, then exits |

From the host, connect with `BIGTABLE_EMULATOR_HOST=localhost:9986` and `PUBSUB_EMULATOR_HOST=localhost:9985`. Inside the compose network, use `bigtable:8086` and `pubsub:8085`.

### How seeding works

The datastores don't all keep data the same way, so each is seeded differently:

| Store | Data survives stop/start? | Seeded when | Mechanism |
|---|---|---|---|
| MongoDB | Yes (anonymous volume on `/data/db`) | Only when `/data/db` is empty, i.e. on container creation | Official image's `/docker-entrypoint-initdb.d` runs `01-*.js` then `02-*.sh` |
| Bigtable | **No**, the emulator keeps data in memory | Every `docker compose up` / `start` | `gcloud-emulators-init` runs once both emulators are healthy |
| Pub/Sub | **No**, the emulator keeps data in memory | Every `docker compose up` / `start` | same one-shot job |

`setup_bigtable.py` and `setup_pubsub.py` are **idempotent**: they skip resources that already exist. Keep them that way, because they run on every start. Both accept `--host`, `--project` and `--dry-run`, and read `BIGTABLE_EMULATOR_HOST` / `PUBSUB_EMULATOR_HOST` from the environment.

To re-seed MongoDB from scratch, which **destroys local Mongo data**:
```bash
docker compose rm -sfv mongodb && docker compose up -d mongodb
```

### Healthchecks

Every long-running service has a healthcheck. `gcloud-emulators-init` waits on `service_healthy`, and app containers should do the same. The checks are deliberately chosen; don't "simplify" them:

- **MongoDB** pings via `$(hostname -i)`, not localhost. While the init scripts run, the entrypoint starts a temporary mongod bound to `127.0.0.1` only. A localhost ping would report healthy before the users and data exist.
- **Pub/Sub** uses a bare TCP connect (`: > /dev/tcp/127.0.0.1/8085`). An HTTP/1.1 probe such as `curl` makes the emulator log `Detected non-HTTP/2 connection` on every check.
- **Bigtable** uses a TCP connect, because it speaks gRPC only.
- **Redis** runs `redis-cli ping | grep -q PONG`. `redis-cli` can exit 0 even when Redis returns an error, so the check greps for `PONG`.
- The emulators run under amd64 emulation on Apple Silicon and take several seconds to start. Use `start_interval` / `start_period`, not `service_started`.

### Rules and gotchas

- **Never expose ports beyond localhost.** Publish every port as `"127.0.0.1:<host>:<container>"`; a bare `"<host>:<container>"` binds all interfaces. Inside a container, an emulator listening on `0.0.0.0` is fine.
- **Bind-mount sources must exist.** If a host path in `volumes:` is missing, Docker silently creates an empty directory there and the mount does nothing. After renaming a script, update `docker-compose.yaml`, then delete any empty directories Docker created.
- **Mongo init `.js` files run as script files**, not as interactive shell input. The `use <db>` helper doesn't work there; use `db.getSiblingDB("<db>")`.
- **Escape `$` as `$$`** in compose `CMD-SHELL` strings that need shell expansion.
- **MongoDB schema changes** belong in the **SBE-Mongo** repository and its localdev migration tooling, not here. This repo only holds the seed dump in `mongodb/data/`.
- Bigtable tables and Pub/Sub topics/subscriptions are defined entirely in their setup scripts. Edit those scripts to add or change one.
- `init_datastores.sh` is **legacy**. It still references the old layout (`createMtcDB.js`, network `sbe-localdev_default`) and duplicates what compose now does automatically. Don't extend it or point users to it.

## Verifying changes

- Compose edits: run `docker compose config`, then `docker compose up -d` and `docker compose ps`. All services should be `(healthy)` and `gcloud-emulators-init` should show `Exited (0)`.
- Seed changes: check `docker compose logs mongodb` and `docker compose logs gcloud-emulators-init`.
