import sys
import json
import tarfile
import urllib.request
from pathlib import Path


# ============================================================
# UTF-8 cho Windows
# ============================================================

sys.stdout.reconfigure(encoding="utf-8")


# ============================================================
# Paths
# ============================================================

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

BENCHMARK_DIR = PROJECT_ROOT / "benchmarks"
DATA_DIR = BENCHMARK_DIR / "data"
OUTPUT_DIR = BENCHMARK_DIR

DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


ARCHIVE_PATH = DATA_DIR / "scicite.tar.gz"
EXTRACT_DIR = DATA_DIR / "scicite"

OUTPUT_PATH = OUTPUT_DIR / "scicite_cs_samples.json"


# ============================================================
# SciCite source
# ============================================================

SCICITE_URL = (
    "https://s3-us-west-2.amazonaws.com/"
    "ai2-s2-research/scicite/scicite.tar.gz"
)


# ============================================================
# Download
# ============================================================

if not ARCHIVE_PATH.exists():

    print("⬇️ Đang tải SciCite...")

    urllib.request.urlretrieve(
        SCICITE_URL,
        ARCHIVE_PATH
    )

    print(f"✅ Đã tải: {ARCHIVE_PATH}")

else:

    print("📦 SciCite đã tồn tại, bỏ qua download.")


# ============================================================
# Extract
# ============================================================

if not EXTRACT_DIR.exists():

    print("📂 Đang giải nén SciCite...")

    with tarfile.open(ARCHIVE_PATH, "r:gz") as tar:
        tar.extractall(DATA_DIR)

    print("✅ Giải nén thành công.")

else:

    print("📂 Dataset đã được giải nén.")


# ============================================================
# Load train data
# ============================================================

TRAIN_FILE = EXTRACT_DIR / "train.jsonl"

if not TRAIN_FILE.exists():

    raise FileNotFoundError(
        f"Không tìm thấy file:\n{TRAIN_FILE}"
    )


print("📖 Đang đọc SciCite train.jsonl...")


samples = []

with open(
    TRAIN_FILE,
    "r",
    encoding="utf-8"
) as f:

    for index, line in enumerate(f):

        # Chỉ lấy 50 mẫu
        if index >= 50:
            break

        item = json.loads(line)

        samples.append({
            "section_name": item["sectionName"],
            "citation_context": item["string"],
            "label": item["label"],
            "source": "scicite_cs",

            # Metadata hữu ích cho VeriCite
            "citing_paper_id": item.get("citingPaperId"),
            "cited_paper_id": item.get("citedPaperId"),
            "is_key_citation": item.get("isKeyCitation"),
            "label2": item.get("label2"),
        })


# ============================================================
# Save
# ============================================================

with open(
    OUTPUT_PATH,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        samples,
        f,
        indent=2,
        ensure_ascii=False
    )


# ============================================================
# Summary
# ============================================================

print()
print("=" * 60)
print("🎉 SCI-CITE IMPORT HOÀN TẤT")
print("=" * 60)

print(f"📊 Số mẫu: {len(samples)}")
print(f"📁 Output: {OUTPUT_PATH}")

print()
print("🏷️ Label distribution:")

label_counts = {}

for sample in samples:

    label = sample["label"]

    label_counts[label] = (
        label_counts.get(label, 0) + 1
    )

for label, count in label_counts.items():

    print(f"   {label}: {count}")

print("=" * 60)