import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    print("Working directory:", workdir)

    probe = workdir / "probe.txt"
    probe.write_text("temporary file")
    print("Probe file present:", probe.exists())

print("Probe file present after cleanup:", probe.exists())