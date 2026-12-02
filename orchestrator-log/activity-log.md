# Orchestrator log

Append-only memory of the factory loop. The orchestrator-agent reads it at the start of every run and resumes the last unfinished story. Outputs of each attempt are kept in `orchestrator-log/runs/`.

| Time (UTC) | Story | Step | Attempt | Result | Evidence |
|---|---|---|---|---|---|
