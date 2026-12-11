# 🛠️ SBE Local Dev

Run every datastore SBE services need, locally, with one command.
Data is seeded automatically. 🌱

## 📦 What you get

| | Service | Address | Details | 🌱 Seeding |
|---|---|---|---|---|
| 🍃 | MongoDB 8 | `localhost:27017` | User `dbadmin` / `password` · DB `mtc` | **Once**, on container creation · data survives restarts |
| 📊 | Bigtable emulator | `localhost:9986` | Project `sym-gke-emul-data-01` · Instance `sbe-instance` | **Every start** · in-memory only |
| 📨 | Pub/Sub emulator | `localhost:9985` | Project `sym-gke-emul-data-01` | **Every start** · in-memory only |
| ⚡ | Redis 7 | `localhost:6379` | No auth | None · starts empty |

🔒 Ports are bound to `127.0.0.1` only: nothing is reachable from your network.

🔁 Bigtable tables and Pub/Sub topics are re-created by the `gcloud-emulators-init` job.

## ✅ Prerequisites

- 🐳 Docker Desktop (or Docker Engine 25+)

## 🚀 Quick start

```bash
cd infrastructure
docker compose up -d
```

Wait until every service shows `(healthy)`:

```bash
docker compose ps
```

That's it. 🎉

## 🧰 Everyday commands

Run these from `infrastructure/`.

| Action | Command |
|---|---|
| ▶️ Start one service | `docker compose up -d redis` |
| ⏸️ Stop (keep data) | `docker compose stop` |
| 📜 Follow logs | `docker compose logs -f mongodb` |
| 🔄 Reset MongoDB | `docker compose rm -sfv mongodb && docker compose up -d mongodb` |
| 💣 Stop & wipe everything | `docker compose down -v` |

## ✏️ Changing the data

| To change… | Edit |
|---|---|
| Mongo users | `infrastructure/mongodb/scripts/01-createMtcDB.js` |
| Mongo seed data | `infrastructure/mongodb/data/` (mongodump, gzip) |
| Mongo schema | ⚠️ the **SBE-Mongo** repo, not here |
| Bigtable tables | `infrastructure/bigtable/scripts/setup_bigtable.py` |
| Pub/Sub topics | `infrastructure/pubsub/scripts/setup_pubsub.py` |

💡 After a Mongo change, reset MongoDB to reload it.
