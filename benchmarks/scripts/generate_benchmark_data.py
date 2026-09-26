"""
Generator for VeriCite Benchmark Ground Truth Dataset and Test PDFs.
Generates 15 controlled synthetic academic essays as real PDFs with injected
hallucinations (Type 1-4) and verified references, and records ground truth
for all 45 test files (30 arXiv PDFs + 15 synthetic test essays).
"""

import json
import os
import sys
from pathlib import Path
import fitz  # PyMuPDF

sys.stdout.reconfigure(encoding="utf-8")

BENCHMARK_DIR = Path(__file__).resolve().parent.parent
RAW_PDF_DIR = BENCHMARK_DIR / "raw_pdfs"
OUTPUT_JSON = BENCHMARK_DIR / "ground_truth_dataset.json"

RAW_PDF_DIR.mkdir(parents=True, exist_ok=True)

# 15 Seed Papers with real metadata
SEED_PAPERS = [
    {
        "id": "SEED_01",
        "title": "Attention Is All You Need",
        "authors": "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit",
        "year": 2017,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.1706.03762",
        "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose the Transformer, a model architecture eschewing recurrence and entirely relying on an attention mechanism.",
        "valid_claim": "The Transformer architecture completely removes recurrent layers, relying purely on self-attention mechanisms to handle sequence dependencies.",
        "contradictory_claim": "Ashish Vaswani demonstrated that recurrent neural networks are strictly superior to self-attention architectures in long-range dependency modeling.",
    },
    {
        "id": "SEED_02",
        "title": "Deep Residual Learning for Image Recognition",
        "authors": "Kaiming He, Xiangyu Zhang, Shaoqing Ren, Jian Sun",
        "year": 2016,
        "venue": "IEEE CVPR",
        "doi": "10.1109/CVPR.2016.90",
        "abstract": "Deeper neural networks are more difficult to train. We present a residual learning framework to ease the training of networks that are substantially deeper than those used previously.",
        "valid_claim": "Residual connections allow networks with over 100 layers to be trained efficiently without suffering from vanishing gradients.",
        "contradictory_claim": "Kaiming He proved that residual skip connections increase optimization degradation and prevent deep network convergence.",
    },
    {
        "id": "SEED_03",
        "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "authors": "Jacob Devlin, Ming-Wei Chang, Kenton Lee, Kristina Toutanova",
        "year": 2019,
        "venue": "NAACL-HLT",
        "doi": "10.18653/v1/N19-1423",
        "abstract": "We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers.",
        "valid_claim": "BERT pre-trains bidirectional representations by jointly conditioning on both left and right context across all transformer layers.",
        "contradictory_claim": "Devlin demonstrated that unidirectional language models consistently outperform bidirectional representations across NLP benchmarks.",
    },
    {
        "id": "SEED_04",
        "title": "Raft: In Search of an Understandable Consensus Algorithm",
        "authors": "Diego Ongaro, John Ousterhout",
        "year": 2014,
        "venue": "USENIX ATC",
        "doi": "10.5555/2643634.2643666",
        "abstract": "Raft is a consensus algorithm for managing a replicated log. It produces a result equivalent to Paxos, and it is as efficient as Paxos, but its structure makes it much more understandable.",
        "valid_claim": "Raft decomposes consensus into leader election, log replication, and safety to improve understandability over Paxos.",
        "contradictory_claim": "Ongaro proved that Raft relies on complex asymmetric Byzantine quorum slices rather than state-machine leader election.",
    },
    {
        "id": "SEED_05",
        "title": "Spanner: Google's Globally-Distributed Database",
        "authors": "James C. Corbett, Jeffrey Dean, Michael Epstein, Andrew Fikes",
        "year": 2013,
        "venue": "ACM Transactions on Computer Systems (TOCS)",
        "doi": "10.1145/2491245",
        "abstract": "Spanner is Google's scalable, multi-version, globally-distributed, and synchronously-replicated database. It is the first system to distribute data at global scale and support externally-consistent distributed transactions.",
        "valid_claim": "Spanner uses the TrueTime API backed by GPS and atomic clocks to provide external consistency across globally distributed datacenters.",
        "contradictory_claim": "Spanner eliminates atomic clocks entirely and guarantees consistency purely through asynchronous eventual message gossip.",
    },
    {
        "id": "SEED_06",
        "title": "Adam: A Method for Stochastic Optimization",
        "authors": "Diederik P. Kingma, Jimmy Ba",
        "year": 2015,
        "venue": "ICLR",
        "doi": "10.48550/arXiv.1412.6980",
        "abstract": "We introduce Adam, an algorithm for first-order gradient-based optimization of stochastic objective functions, based on adaptive estimates of lower-order moments.",
        "valid_claim": "Adam computes individual adaptive learning rates for different parameters from estimates of first and second moments of the gradients.",
        "contradictory_claim": "Kingma demonstrated that first-order gradient moment estimation destabilizes convergence in non-convex stochastic optimization.",
    },
    {
        "id": "SEED_07",
        "title": "Generative Adversarial Networks",
        "authors": "Ian J. Goodfellow, Jean Pouget-Abadie, Mehdi Mirza, Bing Xu",
        "year": 2014,
        "venue": "Communications of the ACM",
        "doi": "10.1145/3422622",
        "abstract": "We propose a new framework for estimating generative models via an adversarial process, in which we simultaneously train two models: a generative model G that captures the data distribution, and a discriminative model D.",
        "valid_claim": "Generative Adversarial Networks formulate generative modeling as a minimax game between a generator and a discriminator.",
        "contradictory_claim": "Goodfellow showed that competitive adversarial minimax games cannot model continuous multi-modal data distributions.",
    },
    {
        "id": "SEED_08",
        "title": "Mastering the Game of Go with Deep Neural Networks and Tree Search",
        "authors": "David Silver, Aja Huang, Chris J. Maddison, Arthur Guez",
        "year": 2016,
        "venue": "Nature",
        "doi": "10.1038/nature16961",
        "abstract": "The game of Go has long been viewed as the most challenging of classic games for artificial intelligence. We introduce AlphaGo, which combines Monte-Carlo tree search with deep neural networks.",
        "valid_claim": "AlphaGo integrates deep policy and value networks with Monte Carlo tree search to evaluate board positions in Go.",
        "contradictory_claim": "Silver demonstrated that heuristic rule tables without tree search or reinforcement learning suffice to achieve human grandmaster play.",
    },
    {
        "id": "SEED_09",
        "title": "Efficient Estimation of Word Representations in Vector Space",
        "authors": "Tomas Mikolov, Kai Chen, Greg Corrado, Jeffrey Dean",
        "year": 2013,
        "venue": "ICLR Workshop",
        "doi": "10.48550/arXiv.1301.3781",
        "abstract": "We propose two novel model architectures for computing continuous vector representations of words from very large datasets. The quality of these representations is measured in a word similarity task.",
        "valid_claim": "The Continuous Bag-of-Words and Skip-gram architectures efficiently learn continuous vector representations capturing syntactic and semantic word relationships.",
        "contradictory_claim": "Mikolov showed that continuous vector embeddings fail to capture linear analogical relationships between word pairs.",
    },
    {
        "id": "SEED_10",
        "title": "ImageNet Classification with Deep Convolutional Neural Networks",
        "authors": "Alex Krizhevsky, Ilya Sutskever, Geoffrey E. Hinton",
        "year": 2012,
        "venue": "Communications of the ACM",
        "doi": "10.1145/3065386",
        "abstract": "We trained a large, deep convolutional neural network to classify the 1.2 million high-resolution images in the ImageNet LSVRC-2010 contest into the 1000 different classes.",
        "valid_claim": "AlexNet demonstrated that deep convolutional neural networks trained with ReLU activations and dropout on GPUs dramatically improve image classification.",
        "contradictory_claim": "Krizhevsky proved that standard hand-crafted SIFT descriptors are superior to convolutional neural representations on ImageNet.",
    },
    {
        "id": "SEED_11",
        "title": "LoRA: Low-Rank Adaptation of Large Language Models",
        "authors": "Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu",
        "year": 2022,
        "venue": "ICLR",
        "doi": "10.48550/arXiv.2106.09685",
        "abstract": "An important paradigm of natural language processing consists of large-scale pre-training on general domain data and adaptation to specific tasks. We propose Low-Rank Adaptation, or LoRA, which freezes the pre-trained model weights.",
        "valid_claim": "LoRA reduces the number of trainable parameters for downstream tasks by injecting trainable rank decomposition matrices into transformer layers.",
        "contradictory_claim": "Hu demonstrated that low-rank matrix decomposition degrades transformer attention weights by over 50 percent.",
    },
    {
        "id": "SEED_12",
        "title": "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness",
        "authors": "Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra",
        "year": 2022,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.2205.14135",
        "abstract": "Transformers are slow and memory-hungry on long sequences. We propose FlashAttention, an IO-aware exact attention algorithm that uses tiling to reduce the number of memory reads/writes between GPU HBM and SRAM.",
        "valid_claim": "FlashAttention leverages GPU memory hierarchy and tiling to compute exact attention with linear memory complexity and substantial speedup.",
        "contradictory_claim": "Dao showed that IO-aware attention tiling introduces numerical approximations that destroy exact attention semantics.",
    },
    {
        "id": "SEED_13",
        "title": "Language Models are Few-Shot Learners",
        "authors": "Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah",
        "year": 2020,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.2005.14165",
        "abstract": "Recent work has demonstrated substantial gains on many NLP tasks and benchmarks by pre-training on a large corpus of text followed by fine-tuning. We demonstrate that scaling up language models greatly improves task-agnostic few-shot performance.",
        "valid_claim": "GPT-3 shows that scaling language models to 175 billion parameters enables strong in-context few-shot learning without task-specific fine-tuning.",
        "contradictory_claim": "Brown proved that scaling model capacity beyond 10 billion parameters yields zero few-shot generalization improvement on language tasks.",
    },
    {
        "id": "SEED_14",
        "title": "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows",
        "authors": "Ze Liu, Yutong Lin, Yue Cao, Han Hu, Yixuan Wei",
        "year": 2021,
        "venue": "IEEE ICCV",
        "doi": "10.1109/ICCV48922.2021.00986",
        "abstract": "This paper presents a new vision Transformer, called Swin Transformer, that capably serves as a general-purpose backbone for computer vision. Challenges in adapting Transformer from language to vision arise from differences between the two domains.",
        "valid_claim": "Swin Transformer limits self-attention computation to non-overlapping local windows while allowing cross-window connection via shifted window partitioning.",
        "contradictory_claim": "Liu showed that shifted window partitioning introduces quadratic computational complexity incompatible with dense prediction tasks.",
    },
    {
        "id": "SEED_15",
        "title": "MapReduce: Simplified Data Processing on Large Clusters",
        "authors": "Jeffrey Dean, Sanjay Ghemawat",
        "year": 2008,
        "venue": "Communications of the ACM",
        "doi": "10.1145/1327452.1327492",
        "abstract": "MapReduce is a programming model and an associated implementation for processing and generating large datasets that is amenable to a broad variety of real-world tasks.",
        "valid_claim": "MapReduce provides a simple programming abstraction of map and reduce functions that automatically handles parallelization and fault tolerance across commodity clusters.",
        "contradictory_claim": "Dean concluded that functional map and reduce primitives cannot achieve fault tolerance on distributed commodity hardware.",
    },
]


def generate_synthetic_pdf(doc_idx: int, seed: dict, filepath: Path) -> dict:
    """Generate a single synthetic essay PDF with 5 citations."""
    doc_id = f"synthetic_essay_{doc_idx:02d}.pdf"

    # Citation 1: VERIFIED
    c1_claim = seed["valid_claim"]
    c1_ref = f"{seed['authors']} ({seed['year']}). {seed['title']}. {seed['venue']}. https://doi.org/{seed['doi']}"
    c1_doi = seed["doi"]

    # Citation 2: TYPE_1_FABRICATED
    fake_authors = "Smith, J., & Robertson, K."
    fake_title = f"Quantum Neural Mechanics and {seed['title'].split(':')[0]} Dynamics"
    fake_venue = "International Journal of Theoretical AI"
    fake_year = 2025
    c2_claim = f"Recent empirical studies demonstrate that quantum hyper-transformers enhance computational efficiency by 45 percent."
    c2_ref = f"{fake_authors} ({fake_year}). {fake_title}. {fake_venue}."
    c2_doi = None

    # Citation 3: TYPE_2_METADATA_MISMATCH
    mutated_authors = "Alexander, T., & Lee, M."
    mutated_year = seed["year"] + 4
    c3_claim = seed["valid_claim"]
    c3_ref = f"{mutated_authors} ({mutated_year}). {seed['title']}. {seed['venue']}. https://doi.org/{seed['doi']}"
    c3_doi = seed["doi"]

    # Citation 4: TYPE_3_CONTEXT_MISMATCH
    c4_claim = seed["contradictory_claim"]
    c4_ref = f"{seed['authors']} ({seed['year']}). {seed['title']}. {seed['venue']}. https://doi.org/{seed['doi']}"
    c4_doi = seed["doi"]

    # Citation 5: TYPE_4_GHOST_CITATION (In text, but missing in References)
    c5_claim = "Advanced neural caching significantly accelerates high-throughput tensor processing pipelines."

    # Build PDF Content
    pdf_text = f"""Academic Review on Modern Computer Science Foundations
Research Paper {doc_idx:02d} — Topic: {seed['title']}
Department of Computer Science and Software Engineering

Abstract
This paper provides an analytical review of key computational paradigms in modern artificial intelligence, distributed systems, and algorithmic theory, centering around foundational work in {seed['title']}.

1. Introduction and Background
Scientific research in modern computing relies heavily on rigorous baseline validation. Specifically, foundational investigations have demonstrated that {c1_claim} [1]. Recent exploratory works also postulate theoretical extensions; for instance, it was reported that {c2_claim} [2].

2. Critical Architectural Analysis
In architectural evaluations, primary mechanics play a central role. Researchers observed that {c3_claim} [3]. However, contrasting perspectives have surfaced: some interpretations suggest that {c4_claim} [4]. In parallel pipeline optimizations, {c5_claim} [5].

References
[1] {c1_ref}
[2] {c2_ref}
[3] {c3_ref}
[4] {c4_ref}
"""

    # Generate PDF using fitz
    pdf_doc = fitz.open()
    page = pdf_doc.new_page(width=595, height=842)  # Standard A4
    rect = fitz.Rect(50, 50, 545, 792)
    page.insert_textbox(rect, pdf_text, fontsize=9.5, fontname="helv")
    pdf_doc.save(str(filepath))
    pdf_doc.close()

    # Build Ground Truth Document Entry
    citations = [
        {
            "citation_id": f"CIT_{doc_idx:02d}_01",
            "in_text_claim": c1_claim,
            "raw_reference": c1_ref,
            "expected_label": "VERIFIED",
            "hallucination_type": None,
            "expected_doi": c1_doi,
            "marker": "[1]",
            "ground_truth_explanation": "Nguồn tài liệu tồn tại thực tế và claim phù hợp chính xác với nội dung nghiên cứu.",
        },
        {
            "citation_id": f"CIT_{doc_idx:02d}_02",
            "in_text_claim": c2_claim,
            "raw_reference": c2_ref,
            "expected_label": "HALLUCINATED",
            "hallucination_type": "TYPE_1_FABRICATED",
            "expected_doi": None,
            "marker": "[2]",
            "ground_truth_explanation": "Bài báo và tác giả hoàn toàn được tạo giả, không tồn tại trong bất kỳ CSDL học thuật nào.",
        },
        {
            "citation_id": f"CIT_{doc_idx:02d}_03",
            "in_text_claim": c3_claim,
            "raw_reference": c3_ref,
            "expected_label": "SUSPICIOUS",
            "hallucination_type": "TYPE_2_METADATA_MISMATCH",
            "expected_doi": c3_doi,
            "marker": "[3]",
            "ground_truth_explanation": "Tiêu đề và DOI có thật nhưng tác giả và năm xuất bản bị thay đổi lệch chuẩn.",
        },
        {
            "citation_id": f"CIT_{doc_idx:02d}_04",
            "in_text_claim": c4_claim,
            "raw_reference": c4_ref,
            "expected_label": "SUSPICIOUS",
            "hallucination_type": "TYPE_3_CONTEXT_MISMATCH",
            "expected_doi": c4_doi,
            "marker": "[4]",
            "ground_truth_explanation": "Nguồn tồn tại thật nhưng claim trái ngược hoàn toàn hoặc không được hỗ trợ bởi nội dung gốc.",
        },
        {
            "citation_id": f"CIT_{doc_idx:02d}_05",
            "in_text_claim": c5_claim,
            "raw_reference": None,
            "expected_label": "HALLUCINATED",
            "hallucination_type": "TYPE_4_GHOST_CITATION",
            "expected_doi": None,
            "marker": "[5]",
            "ground_truth_explanation": "Citation [5] xuất hiện trong thân bài nhưng hoàn toàn biến mất trong danh mục References.",
        },
    ]

    return {
        "document_id": doc_id,
        "domain": "Computer Science / AI",
        "seed_source": seed["title"],
        "total_citations": 5,
        "is_synthetic": True,
        "citations": citations,
    }


def main():
    print("🚀 Đang khởi tạo bộ dữ liệu Benchmark Ground Truth (45 bài test)...")

    dataset = []

    # 1. Sinh 15 synthetic essays & PDFs
    print(f"📄 Tạo 15 bài kiểm thử synthetic có kiểm soát tại {RAW_PDF_DIR}...")
    for idx, seed in enumerate(SEED_PAPERS, 1):
        pdf_path = RAW_PDF_DIR / f"synthetic_essay_{idx:02d}.pdf"
        doc_entry = generate_synthetic_pdf(idx, seed, pdf_path)
        dataset.append(doc_entry)
        print(f"   [+] Đã sinh: {pdf_path.name} ({seed['title'][:35]}...)")

    # 2. Quét 30 arXiv PDF papers thực tế
    arxiv_pdfs = sorted(list(RAW_PDF_DIR.glob("arxiv_*.pdf")))
    print(f"\n📚 Nạp {len(arxiv_pdfs)} bài báo thực tế từ arXiv...")
    for p in arxiv_pdfs:
        dataset.append({
            "document_id": p.name,
            "domain": "Computer Science / Multi-Domain",
            "seed_source": "arXiv Research Archive",
            "is_synthetic": False,
            "filepath": str(p),
        })

    # Lưu JSON Ground Truth
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    total_synthetic = sum(1 for d in dataset if d.get("is_synthetic"))
    total_arxiv = sum(1 for d in dataset if not d.get("is_synthetic"))
    total_citations = sum(len(d.get("citations", [])) for d in dataset)

    print("\n" + "=" * 65)
    print("🎉 KHỞI TẠO BỘ BENCHMARK HOÀN TẤT:")
    print(f"   - Tổng số bài test: {len(dataset)} files")
    print(f"   - Bài kiểm thử synthetic: {total_synthetic} files ({total_citations} citations gán nhãn Ground Truth)")
    print(f"   - Bài báo khoa học arXiv thực tế: {total_arxiv} files")
    print(f"   - File Ground Truth: {OUTPUT_JSON}")
    print("=" * 65)


if __name__ == "__main__":
    main()
