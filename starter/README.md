# Starter project

This directory contains a complete beginner walkthrough:

- `maintenance.logos`: observe, recall, and reconcile
- `restore.logos`: register a bounded reactive job
- `world.json`: created by the CLI when you follow the steps below

From the repository root:

```powershell
python -m logos init --world starter/world.json
python -m logos check starter/maintenance.logos --world starter/world.json
python -m logos run starter/maintenance.logos --world starter/world.json
python -m logos step 1 --world starter/world.json
python -m logos status --world starter/world.json
```

Then try the reactive file:

```powershell
python -m logos run starter/restore.logos --world starter/world.json
python -m logos step 5 --world starter/world.json
python -m logos status --world starter/world.json
```

If `world.json` already exists, choose another path or delete it intentionally.
See [GETTING_STARTED.md](../docs/GETTING_STARTED.md) for the full explanation.
