# ============================================================
# VeriCite - arXiv PDF Benchmark Collector
# Tải các bài báo CNTT từ arXiv để làm benchmark
# ============================================================

import os
import re
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ============================================================
# CONFIG
# ============================================================

SAVE_DIR = "benchmarks/raw_pdfs"
os.makedirs(SAVE_DIR, exist_ok=True)

# Các nhóm chủ đề CNTT
QUERIES = [
    'all:survey AND cat:cs.AI',
    'all:"large language models" AND cat:cs.CL',
    'all:"microservices architecture" AND cat:cs.SE',
    'all:"retrieval augmented generation" AND cat:cs.AI',
    'all:"blockchain security" AND cat:cs.CR',
    'all:"hallucination detection" AND cat:cs.CL',
    'all:"graph neural networks" AND cat:cs.LG',
]

MAX_PAPERS_PER_QUERY = 6

ARXIV_API = "https://export.arxiv.org/api/query"

# arXiv khuyến nghị xác định User-Agent
USER_AGENT = (
    "VeriCiteBenchmarkCollector/1.0 "
    "(academic research; contact: your-email@example.com)"
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def sanitize_filename(filename):
    """
    Loại bỏ các ký tự không hợp lệ trong tên file Windows/Linux.
    """

    # Ký tự cấm trên Windows
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)

    # Loại bỏ control characters
    filename = re.sub(r'[\x00-\x1f]', '', filename)

    # Thay nhiều khoảng trắng bằng _
    filename = re.sub(r'\s+', '_', filename)

    # Giới hạn độ dài
    filename = filename[:100]

    return filename.rstrip(" ._")


def get_arxiv_id(pdf_url):
    """
    Lấy arXiv ID từ URL PDF.
    """

    arxiv_id = pdf_url.rstrip("/").split("/")[-1]

    # Nếu URL có version, ví dụ 2401.12345v2
    return arxiv_id


def download_file(url, filepath):
    """
    Download file với timeout và User-Agent.
    """

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT
        }
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()

    with open(filepath, "wb") as f:
        f.write(data)


# ============================================================
# MAIN
# ============================================================

papers_downloaded = 0
papers_skipped = 0
papers_failed = 0

print("=" * 70)
print("🚀 VeriCite - arXiv PDF Benchmark Collector")
print("=" * 70)

for query_index, query in enumerate(QUERIES, start=1):

    print()
    print(f"🔎 Query {query_index}/{len(QUERIES)}")
    print(f"   {query}")

    # --------------------------------------------------------
    # Build API URL
    # --------------------------------------------------------

    encoded_query = urllib.parse.quote(query)

    url = (
        f"{ARXIV_API}"
        f"?search_query={encoded_query}"
        f"&start=0"
        f"&max_results={MAX_PAPERS_PER_QUERY}"
    )

    try:

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT
            }
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)

    except urllib.error.HTTPError as e:

        print(f"❌ HTTP Error: {e.code}")
        papers_failed += 1
        continue

    except urllib.error.URLError as e:

        print(f"❌ Network Error: {e.reason}")
        papers_failed += 1
        continue

    except ET.ParseError:

        print("❌ Không thể parse XML từ arXiv.")
        papers_failed += 1
        continue

    except Exception as e:

        print(f"❌ Query Error: {e}")
        papers_failed += 1
        continue

    # --------------------------------------------------------
    # Parse Atom XML
    # --------------------------------------------------------

    namespace = {
        "atom": "http://www.w3.org/2005/Atom"
    }

    entries = root.findall("atom:entry", namespace)

    print(f"   📚 Tìm thấy {len(entries)} bài.")

    # --------------------------------------------------------
    # Process papers
    # --------------------------------------------------------

    for entry in entries:

        title_element = entry.find(
            "atom:title",
            namespace
        )

        if title_element is None:
            continue

        title = " ".join(
            title_element.text.strip().split()
        )

        # ----------------------------------------------------
        # Find PDF link
        # ----------------------------------------------------

        pdf_url = None

        for link in entry.findall(
            "atom:link",
            namespace
        ):

            link_title = link.attrib.get("title")
            link_type = link.attrib.get("type")

            if (
                link_title == "pdf"
                or link_type == "application/pdf"
            ):
                pdf_url = link.attrib.get("href")
                break

        if not pdf_url:
            print(f"⚠️ Không tìm thấy PDF: {title}")
            continue

        # ----------------------------------------------------
        # Extract arXiv ID
        # ----------------------------------------------------

        arxiv_id = get_arxiv_id(pdf_url)

        # ----------------------------------------------------
        # Create safe filename
        # ----------------------------------------------------

        safe_title = sanitize_filename(title)

        filename = (
            f"arxiv_{arxiv_id}_{safe_title}.pdf"
        )

        filepath = os.path.join(
            SAVE_DIR,
            filename
        )

        # ----------------------------------------------------
        # Check duplicate
        # ----------------------------------------------------

        if os.path.exists(filepath):

            print(f"⏭️ Đã tồn tại: {filename}")

            papers_skipped += 1

            continue

        # ----------------------------------------------------
        # Download
        # ----------------------------------------------------

        print()
        print(f"📥 Đang tải:")
        print(f"   ID    : {arxiv_id}")
        print(f"   Title : {title}")
        print(f"   File  : {filename}")

        try:

            download_file(
                pdf_url,
                filepath
            )

            papers_downloaded += 1

            print("   ✅ Download thành công.")

        except urllib.error.HTTPError as e:

            print(
                f"   ❌ HTTP Error {e.code}"
            )

            papers_failed += 1

        except urllib.error.URLError as e:

            print(
                f"   ❌ Network Error: {e.reason}"
            )

            papers_failed += 1

        except Exception as e:

            print(
                f"   ❌ Error: {e}"
            )

            papers_failed += 1

        # ----------------------------------------------------
        # Avoid hitting arXiv too aggressively
        # ----------------------------------------------------

        time.sleep(2)


# ============================================================
# SUMMARY
# ============================================================

print()
print("=" * 70)
print("✅ HOÀN TẤT")
print("=" * 70)

print(f"📥 Downloaded : {papers_downloaded}")
print(f"⏭️ Skipped    : {papers_skipped}")
print(f"❌ Failed     : {papers_failed}")

print()
print(f"📂 PDF location:")
print(os.path.abspath(SAVE_DIR))
print()
