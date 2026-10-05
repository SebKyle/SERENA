"""Download and extract the CREMA-D audio (Kaggle dataset ejlok1/cremad)
into <project>/data/data_raw/CREMA-D/AudioWAV/."""

# imports
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

# Direct download link for https://www.kaggle.com/datasets/ejlok1/cremad. Public datasets download
# without a Kaggle login; the link redirects to the zip (~450 MB).
# Kaggle doesn't publish a checksum for the zip, so it's verified by checking every file's CRC instead,
# plus how many .wav files a complete download contains (7442 clips from 91 actors) for verification
URL = "https://www.kaggle.com/api/v1/datasets/download/ejlok1/cremad"
EXPECTED_WAVS = 7442

# This file lives in src/, so the project root is one folder up.
# CREMA-D gets its own folder in data_raw so it stays separate from the RAVDESS Actor_XX folders.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "data_raw" / "CREMA-D"


# Prints download progress as a percentage on a single line.
# urlretrieve calls this after every block it downloads.
def _progress(block_num: int, block_size: int, total_size: int) -> None:
    if total_size > 0:
        pct = min(block_num * block_size / total_size * 100, 100)
        print(f"\rDownloading... {pct:5.1f}%", end="", flush=True)


# Checks that the zip opens and every file inside matches its stored CRC checksum,
# so a truncated or corrupted download is caught before extracting
def _zip_ok(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path) as zf:
            return zf.testzip() is None
    except zipfile.BadZipFile:
        return False


# Unzips into a temporary folder, finds the AudioWAV folder wherever it sits inside the archive, and moves it into raw_dir (replacing any old copy).
# Creates a temporary folder which is deleted when the "with" block ends.
def _extract_audio(zip_path: Path, raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=raw_dir.parent) as tmp:
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp)
        audio_dirs = [p for p in Path(tmp).rglob("AudioWAV") if p.is_dir()]
        if not audio_dirs:
            raise RuntimeError("No AudioWAV folder found in the zip.")
        dest = raw_dir / "AudioWAV"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(audio_dirs[0]), str(dest))


# Counts the .wav files currently inside the AudioWAV folder
def count_wavs(raw_dir: Path = RAW_DIR) -> int:
    return sum(1 for _ in raw_dir.glob("AudioWAV/*.wav"))


# Main function: downloads, verifies and extracts the dataset.
# force=True re-downloads even if all files are already present (off by default since the zip is ~450 MB)
# keep_zip=True keeps the zip after extracting instead of deleting it
# Returns the folder the data was extracted to.
def download_crema_d(raw_dir: Path = RAW_DIR, force: bool = False,
                     keep_zip: bool = False) -> Path:
    raw_dir = Path(raw_dir)

    # Skip everything if the full dataset is already there
    if not force and count_wavs(raw_dir) >= EXPECTED_WAVS:
        print(f"Data already present in {raw_dir} ({count_wavs(raw_dir)} files). Skipping.")
        return raw_dir

    # Save the zip inside data_raw so .gitignore (/data/data_raw/) keeps it out of git
    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_path = raw_dir / "cremad.zip"

    # Download only if there is no valid zip already, then check it.
    # A corrupted download is deleted so the next run starts fresh.
    if not zip_path.exists() or not _zip_ok(zip_path):
        urllib.request.urlretrieve(URL, zip_path, reporthook=_progress)
        print()
        if not _zip_ok(zip_path):
            zip_path.unlink()
            raise RuntimeError("Zip check failed - download was corrupted. Try again.")
    print("Zip OK. Extracting...")

    # Unzip the AudioWAV folder into data_raw/CREMA-D
    _extract_audio(zip_path, raw_dir)

    # Remove the zip unless asked to keep it
    if not keep_zip:
        zip_path.unlink()

    # Report how many files ended up in place
    n = count_wavs(raw_dir)
    print(f"Done: {n} .wav files in {raw_dir}")
    if n != EXPECTED_WAVS:
        print(f"Warning: expected {EXPECTED_WAVS} files.")
    return raw_dir


# Lets the script be run directly: python src/download_data_CREMA-D.py
# (the "-" in the filename means it can't be loaded with a normal import statement)
if __name__ == "__main__":
    download_crema_d()
