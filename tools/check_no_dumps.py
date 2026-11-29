"""Author: WR. Check: no memory dump or disk image is tracked by git."""
import subprocess
import sys

BLOCKED_EXT = (".bin", ".img", ".gz", ".dd", ".raw", ".rom", ".dump")
MAX_BYTES = 512 * 1024


def main() -> int:
    files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    bad = []
    for name in filter(None, files.decode().split("\0")):
        if name.lower().endswith(BLOCKED_EXT) or name.startswith("zrzuty-PRYWATNE/"):
            bad.append(name)
            continue
        try:
            with open(name, "rb") as f:
                if len(f.read(MAX_BYTES + 1)) > MAX_BYTES:
                    bad.append(f"{name} (> {MAX_BYTES} B)")
        except OSError:
            pass
    for b in bad:
        print(f"FAIL: {b}")
    print("PASS" if not bad else f"FAIL: {len(bad)} file(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
