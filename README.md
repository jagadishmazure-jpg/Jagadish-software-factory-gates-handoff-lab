# Software Factory Gates and Handoff Lab

By Aventure Cloud. Fictional, offline, standard-library-only Python lab.
NorthHarvest is a fictional company used for learning examples.

## What it proves
- Gate checks: required evidence must exist and pass; missing is not passing.
- Merge gate: no merge while a required check fails or a handoff is pending/rejected.
- Human handoff: the requester can never approve their own work (**bypass rejected**).
- Every rejection is written to an audit list.

## Run
```bash
python3 demo.py
python3 -m unittest discover -s tests -v
python3 eval_gate.py
```
No network, no cloud account, no external packages. Deployment shape (shown, not run)
is described in `knowledge/notes.md`.
