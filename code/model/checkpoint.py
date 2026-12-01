"""Resumable runs (2026-10-08). Local commands stop at ~3 min, so long runners save each finished block of cells
and skip it on rerun. Usage in a runner:
    ck = Checkpoint(out_csv_path)               # '--fresh' in sys.argv discards saved progress
    for key in blocks:
        if ck.done(key): state = ck.state; continue          # state: whatever the runner saved with the block
        rows = ...; ck.save(key, rows, state)
    ck.finish()                                  # writes the CSV from all blocks, in block order
Progress goes to <out_csv>.partial.pkl as appended pickle records (append-only: works where file deletion is not
permitted; a record cut off by a kill is detected and truncated away). A block must be a deterministic function of
its key and the saved state, so a resumed run writes the same CSV as an uninterrupted one."""
import os, sys, csv, pickle

class Checkpoint:
    def __init__(self, out_csv, fresh=None):
        self.out = out_csv; self.path = out_csv + ".partial.pkl"; self.blocks = {}; self.state = None
        fresh = ("--fresh" in sys.argv) if fresh is None else fresh
        if fresh and os.path.exists(self.path): open(self.path, "wb").close()
        if os.path.exists(self.path):
            good = 0
            with open(self.path, "rb") as fh:
                while True:
                    try: key, rows, state = pickle.load(fh)
                    except EOFError: break
                    except Exception: break                      # truncated last record
                    self.blocks[key] = rows; self.state = state; good = fh.tell()
            if good < os.path.getsize(self.path):
                with open(self.path, "r+b") as fh: fh.truncate(good)
            if self.blocks: print(f"resuming {os.path.basename(out_csv)}: {len(self.blocks)} blocks done", flush=True)

    def done(self, key): return key in self.blocks

    def get(self, key): return self.blocks[key]

    def save(self, key, rows, state=None):
        with open(self.path, "ab") as fh:
            pickle.dump((key, rows, state), fh); fh.flush(); os.fsync(fh.fileno())
        self.blocks[key] = rows; self.state = state

    def finish(self, fieldnames=None):
        rows = [r for k in self.blocks for r in self.blocks[k]]
        if fieldnames is None:
            fieldnames = []
            for r in rows:
                for k in r:
                    if k not in fieldnames: fieldnames.append(k)
        with open(self.out, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
        try: os.remove(self.path)
        except OSError: open(self.path, "wb").close(); print(f"note: could not delete {self.path}; emptied it", flush=True)
        return rows
