# `data/` — datasets, weights, third-party code (all git-ignored)

Nothing in here is committed except this file. Everything is fetched locally via
`scripts/download_data.sh` (or manual download for license-gated sources). See
[`../docs/SETUP.md`](../docs/SETUP.md) for per-phase instructions.

Expected layout once populated:

```
data/
├── datasets/
│   ├── OCID-VLG/          # referring-grasp eval (P1–P2)   — manual download
│   └── graspnet/          # GraspNet-1Billion (grasp AP)   — manual download
├── checkpoints/
│   └── contact_graspnet/  # Contact-GraspNet weights (P1)
└── third_party/
    ├── contact_graspnet_pytorch/   # pip install -e .
    └── LIBERO/                     # pip install -e .  (P4)
```

Why git-ignored: these are large and/or license-gated. Committing them would bloat
the repo and violate upstream redistribution terms. The `.gitignore` rule keeps
`data/README.md` tracked but excludes everything else under `data/`.
