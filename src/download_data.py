"""Download and extract the RAVDESS speech audio (Audio_Speech_Actors_01-24.zip)
into <project>/data/data_raw/Actor_01 ... Actor_24."""

# imports
import hashlib
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import hashlib
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path
 
# Direct download link, the checksum Zenodo publishes for the zip,
# how many .wav files a complete download contains (60 per actor x 24 actors) for verification
URL = "https://zenodo.org/records/1188976/files/Audio_Speech_Actors_01-24.zip?download=1"
EXPECTED_MD5 = "bc696df654c87fed845eb13823edef8a"
EXPECTED_WAVS = 1440
 
# This file lives in src/, so the project root is one folder up.
# RAW_DIR is where the Actor_XX folders end up.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "data_raw"
 
 
# Computes the MD5 checksum of a file, reading it in 1 MB chunks
# so the whole zip never has to fit in memory at once
def _md5(path: Path, chunk_size: int = 1 << 20) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()
 
 
# Prints download progress as a percentage on a single line.
# urlretrieve calls this after every block it downloads.
def _progress(block_num: int, block_size: int, total_size: int) -> None:
    if total_size > 0:
        pct = min(block_num * block_size / total_size * 100, 100)
        print(f"\rDownloading... {pct:5.1f}%", end="", flush=True)
 
 
# Unzips into a temporary folder, finds every Actor folder wherever it sits inside the archive, and moves each one into raw_dir (replacing any old copy).
# Creates a temporary folder which is deleted when the "with" block ends.
def _extract_actors(zip_path: Path, raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=raw_dir.parent) as tmp:
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp)
        actor_dirs = sorted(p for p in Path(tmp).rglob("Actor_*") if p.is_dir())
        if not actor_dirs:
            raise RuntimeError("No Actor_XX folders found in the zip.")
        for src in actor_dirs:
            dest = raw_dir / src.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.move(str(src), str(dest))
 
 
# Counts the .wav files currently inside the Actor folders
def count_wavs(raw_dir: Path = RAW_DIR) -> int:
    return sum(1 for _ in raw_dir.glob("Actor_*/*.wav"))
 
 
# Main function: downloads, verifies and extracts the dataset.
# force=True re-downloads even if all files are already present
# keep_zip=True keeps the zip after extracting instead of deleting it
# Returns the folder the data was extracted to.
def download_ravdess_speech(raw_dir: Path = RAW_DIR, force: bool = True,
                            keep_zip: bool = False) -> Path:
    raw_dir = Path(raw_dir)
 
    # Skip everything if the full dataset is already there
    if not force and count_wavs(raw_dir) >= EXPECTED_WAVS:
        print(f"Data already present in {raw_dir} ({count_wavs(raw_dir)} files). Skipping.")
        return raw_dir
 
    # Save the zip inside data_raw so .gitignore (/data/data_raw/*) keeps it out of git
    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_path = raw_dir / "Audio_Speech_Actors_01-24.zip"
 
    # Download only if there is no valid zip already, then check the checksum.
    # A corrupted download is deleted so the next run starts fresh.
    if not zip_path.exists() or _md5(zip_path) != EXPECTED_MD5:
        urllib.request.urlretrieve(URL, zip_path, reporthook=_progress)
        print()
        if _md5(zip_path) != EXPECTED_MD5:
            zip_path.unlink()
            raise RuntimeError("Checksum mismatch - download was corrupted. Try again.")
    print("Checksum OK. Extracting...")
 
    # Unzip the Actor folders into data_raw
    _extract_actors(zip_path, raw_dir)
 
    # Remove the zip unless asked to keep it
    if not keep_zip:
        zip_path.unlink()
 
    # Report how many files ended up in place
    n = count_wavs(raw_dir)
    print(f"Done: {n} .wav files in {raw_dir}")
    if n != EXPECTED_WAVS:
        print(f"Warning: expected {EXPECTED_WAVS} files.")
    return raw_dir
 