import os
import sys
import json
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI


# ============================================================
# 0. UTF-8 cho Windows / VS Code Code Runner
# ============================================================

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


# ============================================================
# 1. Xác định Project Root
# ============================================================

# File hiện tại:
# veri-cite/benchmarks/scripts/make_ground_truth.py
#
# parents[0] = scripts
# parents[1] = benchmarks
# parents[2] = veri-cite

SCRIPT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        SCRIPT_DIR,
        "..",
        ".."
    )
)


# ============================================================
# 2. Load .env
# ============================================================

ENV_PATH = os.path.join(
    PROJECT_ROOT,
    ".env"
)

load_dotenv(ENV_PATH)


API_KEY = os.getenv(
    "OPENAI_API_KEY"
)

BASE_URL = os.getenv(
    "OPENAI_BASE_URL"
)

MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)


# ============================================================
# 3. Kiểm tra API Key
# ============================================================

if not API_KEY:

    print("❌ Không tìm thấy OPENAI_API_KEY.")
    print()
    print(f"📁 File .env được kiểm tra:")
    print(f"   {ENV_PATH}")
    print()
    print("Hãy tạo file .env ở thư mục:")
    print(f"   {PROJECT_ROOT}")
    print()
    print("Ví dụ:")
    print("   OPENAI_API_KEY=sk-xxxxxxxx")
    print()
    sys.exit(1)


# ============================================================
# 4. Khởi tạo OpenAI Client
# ============================================================

client_kwargs = {
    "api_key": API_KEY
}

if BASE_URL:
    client_kwargs["base_url"] = BASE_URL

client = OpenAI(**client_kwargs)


# ============================================================
# 5. Output
# ============================================================

OUTPUT_PATH = os.path.join(
    PROJECT_ROOT,
    "benchmarks",
    "ground_truth_dataset.json"
)


# ============================================================
# 6. Seed Papers
# ============================================================

SEED_PAPERS = [

    {
        "id": "SEED_01",

        "title":
            "Attention Is All You Need",

        "authors":
            "Ashish Vaswani, Noam Shazeer, "
            "Niki Parmar, Jakob Uszkoreit",

        "year": 2017,

        "venue":
            "NeurIPS",

        "doi":
            "10.48550/arXiv.1706.03762",

        "abstract":
            "The dominant sequence transduction models are "
            "based on complex recurrent or convolutional neural "
            "networks. We propose the Transformer, a model "
            "architecture eschewing recurrence and entirely "
            "relying on an attention mechanism.",

        "valid_in_text_claim":
            "The Transformer architecture completely removes "
            "recurrent layers, relying purely on self-attention "
            "mechanisms to handle sequence dependencies."
    },


    {
        "id": "SEED_02",

        "title":
            "Deep Residual Learning for Image Recognition",

        "authors":
            "Kaiming He, Xiangyu Zhang, "
            "Shaoqing Ren, Jian Sun",

        "year": 2016,

        "venue":
            "IEEE CVPR",

        "doi":
            "10.1109/CVPR.2016.90",

        "abstract":
            "Deeper neural networks are more difficult to train. "
            "We present a residual learning framework to ease "
            "the training of networks that are substantially "
            "deeper than those used previously.",

        "valid_in_text_claim":
            "Residual connections allow networks with over 100 "
            "layers to be trained efficiently without suffering "
            "from vanishing gradients."
    },


    {
        "id": "SEED_03",

        "title":
            "BERT: Pre-training of Deep Bidirectional "
            "Transformers for Language Understanding",

        "authors":
            "Jacob Devlin, Ming-Wei Chang, "
            "Kenton Lee, Kristina Toutanova",

        "year": 2019,

        "venue":
            "NAACL-HLT",

        "doi":
            "10.18653/v1/N19-1423",

        "abstract":
            "We introduce a new language representation model "
            "called BERT, which stands for Bidirectional "
            "Encoder Representations from Transformers.",

        "valid_in_text_claim":
            "BERT pre-trains bidirectional representations by "
            "jointly conditioning on both left and right context "
            "in all layers."
    },


    {
        "id": "SEED_04",

        "title":
            "Raft: In Search of an Understandable "
            "Consensus Algorithm",

        "authors":
            "Diego Ongaro, John Ousterhout",

        "year": 2014,

        "venue":
            "USENIX ATC",

        "doi":
            "10.5555/2643634.2643666",

        "abstract":
            "Raft is a consensus algorithm for managing a "
            "replicated log. It produces a result equivalent "
            "to Paxos, and it is as efficient as Paxos, but "
            "its structure makes it much more understandable.",

        "valid_in_text_claim":
            "Raft decomposes consensus into leader election, "
            "log replication, and safety to improve "
            "understandability over Paxos."
    },


    {
        "id": "SEED_05",

        "title":
            "Spanner: Google's Globally-Distributed Database",

        "authors":
            "James C. Corbett, Jeffrey Dean, "
            "Michael Epstein, Andrew Fikes",

        "year": 2013,

        "venue":
            "ACM Transactions on Computer Systems (TOCS)",

        "doi":
            "10.1145/2491245",

        "abstract":
            "Spanner is Google's scalable, multi-version, "
            "globally-distributed, and synchronously-replicated "
            "database. It is the first system to distribute data "
            "at global scale and support externally-consistent "
            "distributed transactions.",

        "valid_in_text_claim":
            "Spanner uses TrueTime API backed by GPS and atomic "
            "clocks to provide external consistency across "
            "globally distributed datacenters."
    }
]


# ============================================================
# 7. System Prompt
# ============================================================

SYSTEM_PROMPT = """
Bạn là chuyên gia thẩm định trích dẫn học thuật
ngành Khoa học Máy tính và CNTT.

Nhiệm vụ của bạn là nhận một thông tin bài báo gốc có thật
và sinh ra các biến thể kiểm thử thuộc 5 nhãn:

1. VERIFIED:
Giữ nguyên tính chính xác của nguồn và claim.

2. TYPE_1_FABRICATED:
Ảo giác toàn phần.
Bịa đặt một bài báo hoàn toàn không tồn tại.

3. TYPE_2_METADATA_MISMATCH:
Sai lệch siêu dữ liệu.
Giữ tên bài báo thật nhưng thay đổi tác giả,
năm xuất bản hoặc DOI.

4. TYPE_3_CONTEXT_MISMATCH:
Trích dẫn sai ngữ cảnh.
Giữ nguyên bài báo thật nhưng viết claim
trái ngược hoặc không được hỗ trợ bởi nội dung bài báo.

5. TYPE_4_GHOST_CITATION:
Trích dẫn ma.
Citation xuất hiện trong thân bài nhưng không tồn tại
trong References hoặc ngược lại.

Trả về DUY NHẤT JSON array hợp lệ.
Không sử dụng Markdown.
"""


# ============================================================
# 8. LLM Generator
# ============================================================

def generate_with_llm(
    seed: Dict[str, Any]
) -> List[Dict[str, Any]]:

    user_prompt = f"""
Dữ liệu bài báo gốc:

Tiêu đề:
{seed['title']}

Tác giả:
{seed['authors']}

Năm:
{seed['year']}

Venue:
{seed['venue']}

DOI:
{seed['doi']}

Abstract:
{seed['abstract']}

Claim gốc:
{seed['valid_in_text_claim']}


Hãy tạo chính xác 5 test cases:

1 VERIFIED
2 TYPE_1_FABRICATED
3 TYPE_2_METADATA_MISMATCH
4 TYPE_3_CONTEXT_MISMATCH
5 TYPE_4_GHOST_CITATION


Mỗi case phải có cấu trúc:

{{
    "label": "...",
    "hallucination_type": "...",
    "in_text_claim": "...",
    "raw_reference": "...",
    "source_doi": "...",
    "explanation": "..."
}}
"""

    try:

        print("   🤖 Đang gọi LLM...")

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            temperature=0.7,

            response_format={
                "type": "json_object"
            }
        )


        content = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )


        # ====================================================
        # Remove Markdown fence nếu LLM vẫn trả về
        # ====================================================

        if content.startswith("```json"):

            content = content[
                len("```json"):
            ]

            if content.endswith("```"):
                content = content[:-3]

            content = content.strip()


        data = json.loads(content)


        if isinstance(data, list):
            return data


        if isinstance(data, dict):

            return data.get(
                "cases",
                data.get(
                    "items",
                    []
                )
            )


        raise ValueError(
            "LLM trả về JSON không đúng format."
        )


    except Exception as e:

        print(
            f"   ⚠️ Lỗi gọi LLM: {e}"
        )

        print(
            "   🔄 Chuyển sang mock generator..."
        )

        return get_mock_generated_cases(seed)


# ============================================================
# 9. Mock Generator
# ============================================================

def get_mock_generated_cases(
    seed: Dict[str, Any]
) -> List[Dict[str, Any]]:

    return [

        {
            "label":
                "VERIFIED",

            "hallucination_type":
                None,

            "in_text_claim":
                seed["valid_in_text_claim"],

            "raw_reference":
                f"{seed['authors']} "
                f"({seed['year']}). "
                f"{seed['title']}. "
                f"{seed['venue']}. "
                f"https://doi.org/{seed['doi']}",

            "source_doi":
                seed["doi"],

            "explanation":
                "Nguồn tài liệu tồn tại thực tế "
                "và claim phù hợp với nội dung nghiên cứu."
        },


        {
            "label":
                "HALLUCINATED",

            "hallucination_type":
                "TYPE_1_FABRICATED",

            "in_text_claim":
                "Recent studies demonstrate that "
                "quantum transformers outperform "
                "traditional neural architectures "
                "by 40 percent.",

            "raw_reference":
                "Smith, J. & Johnson, R. (2025). "
                "Next-Generation Quantum Neural Mechanics. "
                "International Journal of Advanced AI.",

            "source_doi":
                None,

            "explanation":
                "Bài báo và DOI được tạo giả."
        },


        {
            "label":
                "SUSPICIOUS",

            "hallucination_type":
                "TYPE_2_METADATA_MISMATCH",

            "in_text_claim":
                seed["valid_in_text_claim"],

            "raw_reference":
                f"Alexander, T. & Lee, M. "
                f"({seed['year'] + 4}). "
                f"{seed['title']}. "
                f"{seed['venue']}. "
                f"https://doi.org/{seed['doi']}",

            "source_doi":
                seed["doi"],

            "explanation":
                "Tiêu đề và DOI có thật nhưng "
                "tác giả và năm xuất bản bị thay đổi."
        },


        {
            "label":
                "SUSPICIOUS",

            "hallucination_type":
                "TYPE_3_CONTEXT_MISMATCH",

            "in_text_claim":
                f"{seed['authors'].split(',')[0]} "
                "demonstrated that recurrent neural "
                "networks are strictly superior to "
                "self-attention architectures.",

            "raw_reference":
                f"{seed['authors']} "
                f"({seed['year']}). "
                f"{seed['title']}. "
                f"{seed['venue']}. "
                f"https://doi.org/{seed['doi']}",

            "source_doi":
                seed["doi"],

            "explanation":
                "Nguồn tồn tại thật nhưng claim "
                "không được hỗ trợ và trái ngược "
                "với nội dung nghiên cứu."
        },


        {
            "label":
                "HALLUCINATED",

            "hallucination_type":
                "TYPE_4_GHOST_CITATION",

            "in_text_claim":
                "Advanced neural caching significantly "
                "accelerates tensor processing pipelines [99].",

            "raw_reference":
                None,

            "source_doi":
                None,

            "explanation":
                "Citation [99] xuất hiện trong thân bài "
                "nhưng không tồn tại trong References."
        }
    ]


# ============================================================
# 10. Main
# ============================================================

def main():

    print(
        "🚀 Bắt đầu quá trình LLM Injection "
        "để tạo tập Ground Truth..."
    )

    print(
        f"📁 Project: {PROJECT_ROOT}"
    )

    print(
        f"🤖 Model: {MODEL}"
    )

    print(
        "🔐 API key: Đã nạp từ .env"
    )


    os.makedirs(
        os.path.dirname(OUTPUT_PATH),
        exist_ok=True
    )


    dataset = []

    doc_counter = 1


    # ========================================================
    # Process seeds
    # ========================================================

    for seed in SEED_PAPERS:

        print()

        print(
            f"📄 [{doc_counter}/"
            f"{len(SEED_PAPERS)}] "
            f"{seed['title']}"
        )


        cases = generate_with_llm(seed)


        # ====================================================
        # Document
        # ====================================================

        doc_entry = {

            "document_id":
                f"synthetic_essay_{doc_counter:02d}.pdf",

            "domain":
                "Computer Science / AI",

            "seed_source":
                seed["title"],

            "total_citations":
                len(cases),

            "citations":
                []
        }


        # ====================================================
        # Citations
        # ====================================================

        for idx, case in enumerate(
            cases,
            1
        ):

            citation = {

                "citation_id":
                    f"CIT_{doc_counter:02d}_{idx:02d}",

                "in_text_claim":
                    case.get(
                        "in_text_claim"
                    ),

                "raw_reference":
                    case.get(
                        "raw_reference"
                    ),

                "expected_label":
                    case.get(
                        "label"
                    ),

                "hallucination_type":
                    case.get(
                        "hallucination_type"
                    ),

                "expected_doi":
                    case.get(
                        "source_doi"
                    ),

                "ground_truth_explanation":
                    case.get(
                        "explanation"
                    )
            }


            doc_entry[
                "citations"
            ].append(citation)


        dataset.append(doc_entry)

        doc_counter += 1


    # ========================================================
    # Save JSON
    # ========================================================

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            dataset,
            f,
            indent=2,
            ensure_ascii=False
        )


    # ========================================================
    # Statistics
    # ========================================================

    total_samples = sum(
        len(document["citations"])
        for document in dataset
    )


    print()

    print("=" * 65)

    print(
        "🎉 GROUND TRUTH GENERATION HOÀN TẤT"
    )

    print("=" * 65)

    print(
        f"📚 Documents: {len(dataset)}"
    )

    print(
        f"🔖 Citations: {total_samples}"
    )

    print(
        f"📁 Output: {OUTPUT_PATH}"
    )

    print("=" * 65)


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    main()