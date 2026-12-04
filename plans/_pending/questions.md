# Questions: Small Shop Sales Ledger

## 1. Is boot-verifying the Windows build in a QEMU VM still wanted before a first release?

- **Why it matters:** `guidelines/delivery.md` states that the built `.exe` is
  smoke-tested before a release, and that the automated step is deferred. Today
  the only gate is a manual pass on a real Windows machine
  (`docs/dev/how-to/manual-qa.md`, "Windows build"), and the CI artifact is
  otherwise unchecked.
- **Options (optional):** (a) keep the manual pass as the gate and drop the QEMU
  idea from the delivery rules; (b) keep it deferred and pick it up before the
  first real release; (c) implement it now as a follow-up change.
- **Answer:** _(pending — to be filled in by the project owner)_
