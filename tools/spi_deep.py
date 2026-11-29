"""Deep analysis of an SPI NOR dump (offline, read only). Author: WR.

Usage: python -I tools/spi_deep.py <dump> <log_directory>
Creates: 07-spi-deep.md (uImage, FDT, boot/secure strings) and 07-fdt-<offset>.txt for each FDT.
"""
import datetime
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spi_map import SECRET_NAME, SECRET_VALUE, hx, regions, region_of  # noqa: E402

UIMAGE_MAGIC = b"\x27\x05\x19\x56"
FDT_MAGIC = b"\xd0\x0d\xfe\xed"
UBOOT_REGIONS = {"U-Boot 2012.07": (0x06C000, 0x08A000), "U-Boot 2015.07": (0x0B9000, 0x0C5000)}
BOOT_WORDS = ("Hit", "Esc", "Tab", "abort", "bootdelay", "autoboot", "console mode", "stop",
              "ctrl", "password", "Security_Code")
SECURE_WORDS = ("secure", "sys_secure_type", "RSA", "sha256", "signature", "verify", "efuse",
                "otp", "ktee", "hash")
SECURE_LIMIT = 60
# Codes from include/image.h (U-Boot); unknown ones are printed as numbers.
IH_OS = {0: "invalid", 5: "linux", 17: "u-boot", 19: "arm-trusted-firmware", 21: "tee"}
IH_ARCH = {0: "invalid", 2: "arm", 22: "arm64"}
IH_TYPE = {0: "invalid", 1: "standalone", 2: "kernel", 3: "ramdisk", 4: "multi", 5: "firmware",
           6: "script", 7: "filesystem", 8: "flat_dt"}
IH_COMP = {0: "none", 1: "gzip", 2: "bzip2", 3: "lzma", 4: "lzo", 5: "lz4"}
FDT_SECRET_PROP = re.compile(r"(?i)mac-address|serial|uuid|key")


def utc(ts: int) -> str:
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def find_all(data: bytes, pat: bytes):
    i = data.find(pat)
    while i != -1:
        yield i
        i = data.find(pat, i + 1)


def uimage(data: bytes, off: int) -> dict:
    hdr = bytearray(data[off:off + 64])
    magic, hcrc, ts, size, load, ep, dcrc, os_, arch, typ, comp = struct.unpack(">IIIIIIIBBBB", hdr[:32])
    name = "".join(chr(c) if 32 <= c < 127 and c not in b"|`" else "." for c in hdr[32:64].split(b"\0")[0])
    hdr[4:8] = b"\0\0\0\0"
    fits = off + 64 + size <= len(data)
    return {
        "off": off, "hcrc_ok": zlib.crc32(hdr) & 0xFFFFFFFF == hcrc, "hcrc": hcrc, "time": utc(ts),
        "size": size, "load": load, "ep": ep, "dcrc": dcrc, "fits": fits,
        "dcrc_ok": fits and zlib.crc32(data[off + 64:off + 64 + size]) & 0xFFFFFFFF == dcrc,
        "os": IH_OS.get(os_, os_), "arch": IH_ARCH.get(arch, arch), "type": IH_TYPE.get(typ, typ),
        "comp": IH_COMP.get(comp, comp), "name": SECRET_VALUE.sub("<REDACTED:string>", name),
    }


def fmt_value(name: str, val: bytes) -> str:
    if FDT_SECRET_PROP.search(name):
        return "<REDACTED:identifier>"
    if not val:
        return ""
    if val.endswith(b"\0") and all(32 <= c < 127 or c == 0 for c in val) and val[0] != 0:
        parts = [p.decode() for p in val[:-1].split(b"\0")]
        return ", ".join(f'"{SECRET_VALUE.sub("<REDACTED:string>", p)}"' for p in parts)
    if len(val) % 4 == 0:
        return "<" + " ".join(f"0x{w:08x}" for w in struct.unpack(f">{len(val) // 4}I", val)) + ">"
    return "[" + val.hex(" ") + "]"


def fdt(data: bytes, off: int):
    """Returns (header, DTS-like lines)."""
    f = struct.unpack_from(">10I", data, off)
    h = dict(zip(("magic", "totalsize", "off_struct", "off_strings", "off_rsvmap", "version",
                  "last_comp", "boot_cpuid", "size_strings", "size_struct"), f))
    blob = data[off:off + h["totalsize"]]
    strings = blob[h["off_strings"]:h["off_strings"] + h["size_strings"]]
    p, depth, out = h["off_struct"], 0, []
    while p < len(blob):
        tok = struct.unpack_from(">I", blob, p)[0]
        p += 4
        if tok == 1:
            end = blob.index(b"\0", p)
            name = blob[p:end].decode("ascii", "replace") or "/"
            out.append("    " * depth + name + " {")
            depth += 1
            p = (end + 4) & ~3
        elif tok == 2:
            depth -= 1
            out.append("    " * depth + "};")
        elif tok == 3:
            ln, noff = struct.unpack_from(">II", blob, p)
            p += 8
            pname = strings[noff:strings.index(b"\0", noff)].decode("ascii", "replace")
            v = fmt_value(pname, blob[p:p + ln])
            out.append("    " * depth + (f"{pname} = {v};" if v else f"{pname};"))
            p = (p + ln + 3) & ~3
        elif tok == 4:
            continue
        elif tok == 9:
            break
        else:
            out.append(f"// nieznany token {tok:#x} @ +{p - 4:#x}, przerwano")
            break
    return h, out


def ascii_strings(data: bytes, minlen: int = 4):
    for m in re.finditer(rb"[\x20-\x7e]{%d,}" % minlen, data):
        yield m.start(), m.group().decode()


def where(off: int) -> str:
    return next((n for n, (a, b) in UBOOT_REGIONS.items() if a <= off < b), "outside U-Boot")


def clean(s: str) -> str:
    name, eq, _ = s.partition("=")
    if eq and SECRET_NAME.search(name):  # e.g. Security_Code=..., ethaddr=..., serial=...
        s = f"{name}=<REDACTED:identifier>"
    return SECRET_VALUE.sub("<REDACTED:string>", s[:100]).replace("|", "\\|").replace("`", "'")


def report(path: str, outdir: Path) -> str:
    data = open(path, "rb").read()
    regs = regions(data)
    L = [f"# Deep analysis of the SPI NOR dump: `{Path(path).as_posix()}`", "",
         "Author: WR. Generated by: `python -I tools/spi_deep.py <dump> <directory>`. Observations only.", "",
         "## 1. uImage headers (magic 0x27051956)", "",
         "| Offset | Name | Time (UTC) | Data size | Load | Entry | OS / Arch / Type / Comp. | "
         "Header CRC | Data CRC | Fits in the dump |", "|---|---|---|---|---|---|---|---|---|---|"]
    for off in find_all(data, UIMAGE_MAGIC):
        u = uimage(data, off)
        L.append(f"| {hx(off)} | `{u['name']}` | {u['time']} | {u['size']:#x} ({u['size']} B) | "
                 f"{u['load']:#010x} | {u['ep']:#010x} | {u['os']} / {u['arch']} / {u['type']} / {u['comp']} | "
                 f"{'OK' if u['hcrc_ok'] else 'error'} | "
                 f"{'OK' if u['dcrc_ok'] else ('error' if u['fits'] else 'n/a')} | "
                 f"{'yes' if u['fits'] else 'no'} |")

    L += ["", "## 2. Device tree (FDT)", ""]
    for off in find_all(data, FDT_MAGIC):
        f = struct.unpack_from(">10I", data, off)
        if not (40 <= f[1] <= len(data) - off and 1 <= f[5] <= 17):
            L += [f"### FDT @ {hx(off)}: header implausible", "",
                  f"- totalsize {f[1]:#x}, version {f[5]} (out of range). Bytes before magic: "
                  f"`{data[off - 8:off].hex(' ')}`; after: `{data[off + 4:off + 12].hex(' ')}`. No file created.", ""]
            continue
        h, lines = fdt(data, off)
        name = f"07-fdt-{off:#08x}.txt"
        (outdir / name).write_text(
            f"// FDT @ {hx(off)} z {Path(path).as_posix()}; Autor: WR; parser tools/spi_deep.py\n"
            f"// totalsize={h['totalsize']:#x} version={h['version']} last_comp={h['last_comp']}\n"
            + "\n".join(lines) + "\n", encoding="utf-8")
        r = region_of(regs, off)
        L += [f"### FDT @ {hx(off)} → `logs/2026-11-22/{name}`", "",
              f"- totalsize {h['totalsize']:#x}, version {h['version']}, last_comp_version {h['last_comp']}, "
              f"boot_cpuid {h['boot_cpuid']}; koniec {hx(off + h['totalsize'])}; region mapy {hx(r['start'])}.",
              f"- Nodes: {sum(1 for x in lines if x.endswith('{'))}, properties: "
              f"{sum(1 for x in lines if x.endswith(';') and not x.strip() == '};')}."]
        top = [x.strip() for x in lines if x.startswith("    ") and not x.startswith("        ")
               and (x.endswith("{") or x.strip().startswith(("compatible", "model")))]
        L += ["- Top level: " + ", ".join(f"`{clean(t.rstrip(' {;'))}`" for t in top[:40]), ""]

    strs = list(ascii_strings(data))
    L += ["## 3. Strings related to interrupting the boot", "",
          "| Word | Offset | Area | String (≤100 chars) |", "|---|---|---|---|"]
    for w in BOOT_WORDS:
        rx = re.compile(rf"(?i)\b{re.escape(w)}\b")  # whole word: "Hit" does not match "Architecture"
        hits = [(o, s) for o, s in strs if rx.search(s)]
        for o, s in hits:
            L.append(f"| {w} | {hx(o)} | {where(o)} | `{clean(s)}` |")
        if not hits:
            L.append(f"| {w} | none | | |")

    L += ["", f"## 4. Strings related to secure boot (max. {SECURE_LIMIT})", "",
          "| Offset | Area | Matching words | String (≤100 chars) |", "|---|---|---|---|"]
    hits = []
    for o, s in strs:
        ws = [w for w in SECURE_WORDS
              if re.search(rf"(?i)(?<![a-z]){w}(?![a-z])" if w == "otp" else rf"(?i){w}", s)]
        if ws:
            hits.append((o, s, ws))
    for o, s, ws in hits[:SECURE_LIMIT]:
        L.append(f"| {hx(o)} | {where(o)} | {', '.join(ws)} | `{clean(s)}` |")
    L.append(f"\nTotal matches: {len(hits)}; {min(len(hits), SECURE_LIMIT)} shown.")
    return "\n".join(L) + "\n"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    outdir = Path(sys.argv[2])
    (outdir / "07-spi-deep.md").write_text(report(sys.argv[1], outdir), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
