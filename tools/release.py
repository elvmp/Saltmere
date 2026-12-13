"""Assemble the private playtest and optional archives from an existing staged build."""
import argparse
import hashlib
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
COAST = ROOT / "build/Coast/Windows"
EXE = COAST / "Saltmere/Binaries/Win64/Saltmere.exe"
PACK = COAST / "Saltmere/Content/Paks/Saltmere-Windows.ucas"
PLAY = ["PLAY.md", "ASSETS.md", "play-linux.sh", "Play Saltmere.cmd", "Saltmere Lumen.cmd",
        "Saltmere DXR.cmd", "Saltmere Closeup.cmd"]
SKIP = {"Saved", "Intermediate", "DerivedDataCache", "Crashes", ".git", "node_modules"}
ALLOWED = {".exe", ".dll", ".json", ".ini", ".bin", ".cur", ".tps", ".ttf", ".html",
           ".bat", ".sh", ".ucas", ".utoc", ".pak", ".txt"}
SECRET = re.compile(rb"(?i)(?:sk-ant-[a-zA-Z0-9_-]{18}|gh[pousr]_[a-z0-9]{28}|github_pat_[a-z0-9_]{45}|-----BEGIN [A-Z ]*PRIVATE KEY|(?:[A-Z_]{1,48}_API_KEY|AZURE_SPEECH_KEY)=[^\s]{12})")


def select(group):
    if group == "Play":
        if not (EXE.exists() and PACK.exists() and (COAST / "Saltmere.exe").exists()):
            raise FileNotFoundError("Run tools/rebuild.ps1 -Package first")
        yield from (ROOT / p for p in PLAY)
        for file in sorted(COAST.rglob("*")):
            if not file.is_file() or SKIP.intersection(file.relative_to(COAST).parts):
                continue
            if file.suffix.lower() not in ALLOWED or file.name.startswith("Manifest_"):
                continue
            yield file
    elif group == "Editor":
        if not (ROOT/"Content/Coast/Saltmere.umap").is_file():
            raise FileNotFoundError("The Saltmere map has not been generated yet")
        for file in sorted((ROOT/"Content/Coast").rglob("*")):
            if file.suffix.lower() in {".uasset", ".umap", ".ubulk", ".uexp"}:
                yield file
        for layout in ("coast.bin", "botany.bin", "reach.bin"):
            yield ROOT/"Content/Layout"/layout
    elif group == "PaintKit":
        for file in sorted((ROOT / "PaintKit").rglob("*")):
            if file.suffix.lower() in {".arm", ".jpg", ".obj", ".mtl", ".c", ".png", ".md"}:
                yield file
        yield ROOT / "tools/painting.md"
        yield ROOT / "ASSETS.md"
    else:
        for file in sorted((ROOT / "Previews").rglob("*")):
            if file.suffix.lower() not in {".mp4", ".png", ".jpg", ".js", ".json", ".html"}:
                continue
            legacy = file.parent.name.startswith("Leaf-0")
            if legacy == (group == "Previous"):
                yield file


def bundle(folder, group):
    files = list(select(group))
    if not files:
        raise ValueError(f"No files for {group}")
    dest = folder / ("Saltmere-" + group + ".zip")
    tmp = dest.with_suffix(".partial")
    if dest.exists():
        raise FileExistsError(dest)
    with zipfile.ZipFile(tmp, "x", zipfile.ZIP_DEFLATED, compresslevel=2) as z:
        for file in files:
            if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to(ROOT) or SKIP.intersection(file.relative_to(ROOT).parts):
                raise ValueError(file)
            if file.suffix.lower() in {".json", ".js", ".html", ".md", ".c", ".cmd", ".sh", ".arm", ".ini", ".txt"}:
                if SECRET.search(file.read_bytes()):
                    raise ValueError("Check file before sharing " + file.name)
            if group == "Editor" and file.suffix in {".umap", ".uasset"}:
                data = file.read_bytes()
                if any(marker in data for marker in (b"sk-ant-", b"-----BEGIN " b"PRIVATE KEY", b"github_pat_", b"ghp_", b"DEEPGRAM_API_KEY" b"=")):
                    raise ValueError("Check file before sharing " + file.name)
            z.write(file, "Saltmere/" + file.relative_to(ROOT).as_posix())
    if tmp.stat().st_size >= 2**31:
        raise ValueError("Split archives into smaller files")
    with zipfile.ZipFile(tmp) as z:
        if len(z.namelist()) != len(set(z.namelist())) or z.testzip() is not None:
            raise OSError("Archive verification failed")
    tmp.rename(dest)
    print(group, len(files), dest.stat().st_size, flush=True)


def checksums(folder):
    lines = []
    for group in ("Play", "Inn", "Editor", "PaintKit", "Previews", "Previous"):
        archive = folder / ("Saltmere-" + group + ".zip")
        with archive.open('rb') as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        lines.append(digest + "  " + archive.name)
    (folder / "SHA256SUMS.txt").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("parts", nargs="+", choices=["Play", "Editor", "PaintKit", "Previews", "Previous", "checksums"])
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    for part in args.parts:
        if part == "checksums":
            checksums(args.destination)
        else:
            bundle(args.destination, part)
