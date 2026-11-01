"""
Generator for VeriCite Benchmark Ground Truth Dataset and Test PDFs.
Generates 40 controlled synthetic academic essays as real PDFs with injected
hallucinations (Type 1-4) and verified references, and records ground truth
for all test files (arXiv PDFs + 40 synthetic test essays).
"""

import json
import os
import sys
from pathlib import Path
import fitz  # PyMuPDF

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

BENCHMARK_DIR = Path(__file__).resolve().parent.parent
RAW_PDF_DIR = BENCHMARK_DIR / "raw_pdfs"
OUTPUT_JSON = BENCHMARK_DIR / "ground_truth_dataset.json"

RAW_PDF_DIR.mkdir(parents=True, exist_ok=True)

# 40 Seed Papers with real metadata
SEED_PAPERS = [
    {
        "id": "SEED_01",
        "title": "Attention Is All You Need",
        "authors": "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit",
        "year": 2017,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.1706.03762",
        "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose the Transformer, a model architecture eschewing recurrence and entirely relying on an attention mechanism.",
        "valid_claim": "The Transformer is a sequence transduction model architecture that eschews recurrent or convolutional neural networks and relies entirely on an attention mechanism.",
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
        "valid_claim": "Spanner is Google's scalable, multi-version, globally-distributed, and synchronously-replicated database that distributes data at global scale and supports externally-consistent distributed transactions.",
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
        "valid_claim": "Adam is an algorithm for first-order gradient-based optimization of stochastic objective functions based on adaptive estimates of lower-order moments.",
        "contradictory_claim": "Kingma proved that exact Hessian matrix inversion without gradient descent is required for training discrete combinatorial trees.",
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
        "valid_claim": "A large, deep convolutional neural network was trained to classify the 1.2 million high-resolution images in the ImageNet LSVRC-2010 contest into the 1000 different classes.",
        "contradictory_claim": "Krizhevsky proved that standard hand-crafted SIFT descriptors are superior to convolutional neural representations on ImageNet.",
    },
    {
        "id": "SEED_11",
        "title": "LoRA: Low-Rank Adaptation of Large Language Models",
        "authors": "Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu",
        "year": 2022,
        "venue": "ICLR",
        "doi": "10.48550/arXiv.2106.09685",
        "abstract": "An important paradigm of natural language processing consists of large-scale pre-training on general domain data and adaptation to specific tasks. We propose Low-Rank Adaptation, or LoRA, which freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture.",
        "valid_claim": "Low-Rank Adaptation, or LoRA, freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture for adaptation to specific tasks.",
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
        "valid_claim": "Scaling up language models pre-trained on a large corpus of text greatly improves task-agnostic few-shot performance across many NLP tasks and benchmarks.",
        "contradictory_claim": "Brown proved that rule-based symbolic compilers completely eliminate the need for statistical neural parameters.",
    },
    {
        "id": "SEED_14",
        "title": "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows",
        "authors": "Ze Liu, Yutong Lin, Yue Cao, Han Hu, Yixuan Wei",
        "year": 2021,
        "venue": "IEEE ICCV",
        "doi": "10.1109/ICCV48922.2021.00986",
        "abstract": "This paper presents a new vision Transformer, called Swin Transformer, that capably serves as a general-purpose backbone for computer vision. Challenges in adapting Transformer from language to vision arise from differences between the two domains, which Swin Transformer addresses using a hierarchical representation computed with shifted windows.",
        "valid_claim": "Swin Transformer serves as a general-purpose vision Transformer backbone for computer vision by computing a hierarchical representation with shifted windows.",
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
    {
        "id": "SEED_16",
        "title": "RoBERTa: A Robustly Optimized BERT Pretraining Approach",
        "authors": "Yinhan Liu, Myle Ott, Naman Goyal, Jingfei Du",
        "year": 2019,
        "venue": "arXiv Preprint",
        "doi": "10.48550/arXiv.1907.11692",
        "abstract": "Language model pretraining has led to significant performance gains. We present a replication study of BERT pretraining that carefully measures the impact of key hyperparameters and training data size, introducing RoBERTa with dynamic masking and larger batches.",
        "valid_claim": "RoBERTa improves BERT pretraining performance by training longer with larger batches, dynamic masking, and removing the next sentence prediction objective.",
        "contradictory_claim": "Yinhan Liu proved that static single-epoch masking and small mini-batches are mandatory to prevent transformer representation collapse.",
    },
    {
        "id": "SEED_17",
        "title": "Direct Preference Optimization: Your Language Model is Secretly a Reward Model",
        "authors": "Rafael Rafailov, Archit Sharma, Eric Mitchell, Stefano Ermon",
        "year": 2023,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.2305.18290",
        "abstract": "While large-scale unsupervised language models learn broad world knowledge, precise control of their behavior is difficult. Direct Preference Optimization parameterizes the reward model to optimize the policy directly using a simple binary cross-entropy classification loss.",
        "valid_claim": "Direct Preference Optimization aligns language models with human preferences directly using a binary cross-entropy loss without explicit reward model reinforcement learning.",
        "contradictory_claim": "Rafailov demonstrated that preference alignment strictly requires multi-stage actor-critic reinforcement learning with separate reward networks.",
    },
    {
        "id": "SEED_18",
        "title": "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale",
        "authors": "Alexey Dosovitskiy, Lucas Beyer, Dirk Weissenborn, Xiaohua Zhai",
        "year": 2021,
        "venue": "ICLR",
        "doi": "10.48550/arXiv.2010.11929",
        "abstract": "While the Transformer architecture has become the de-facto standard for natural language processing tasks, its applications to computer vision remain limited. Vision Transformer splits an image into fixed-size 16x16 patches and processes the sequence of linear embeddings with a standard Transformer encoder.",
        "valid_claim": "Vision Transformer divides images into fixed-size 16x16 patches and processes their linear embeddings directly through a standard Transformer encoder for image classification.",
        "contradictory_claim": "Dosovitskiy proved that patch-based Transformer encoders cannot classify images without 3D recurrent convolutional feature pyramids.",
    },
    {
        "id": "SEED_19",
        "title": "Learning Transferable Visual Models From Natural Language Supervision",
        "authors": "Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh",
        "year": 2021,
        "venue": "ICML",
        "doi": "10.48550/arXiv.2103.00020",
        "abstract": "State-of-the-art computer vision systems are trained to predict a fixed set of predetermined object categories. We demonstrate that the simple pre-training task of predicting which caption goes with which image on 400 million image-text pairs enables zero-shot transfer via natural language supervision.",
        "valid_claim": "CLIP pre-trains an image encoder and text encoder jointly on image-text pairs to enable zero-shot transfer to downstream visual classification tasks via natural language supervision.",
        "contradictory_claim": "Radford showed that contrastive image-text pre-training fails to generalize to zero-shot visual recognition without supervised bounding-box labels.",
    },
    {
        "id": "SEED_20",
        "title": "Denoising Diffusion Probabilistic Models",
        "authors": "Jonathan Ho, Ajay Jain, Pieter Abbeel",
        "year": 2020,
        "venue": "NeurIPS",
        "doi": "10.48550/arXiv.2006.11239",
        "abstract": "We present high quality image synthesis results using denoising diffusion probabilistic models, a class of latent variable models inspired by nonequilibrium thermodynamics that learn to reverse a gradual Markovian Gaussian noise diffusion process.",
        "valid_claim": "Denoising diffusion probabilistic models synthesize high-quality images by training a parameterized Markov chain to reverse a gradual Gaussian noise diffusion process.",
        "contradictory_claim": "Jonathan Ho proved that iterative Markovian denoising chains cannot synthesize coherent natural images compared to single-step autoencoders.",
    },
    {
        "id": "SEED_21",
        "title": "High-Resolution Image Synthesis with Latent Diffusion Models",
        "authors": "Robin Rombach, Andreas Blattmann, Dominik Lorenz, Patrick Esser",
        "year": 2022,
        "venue": "IEEE CVPR",
        "doi": "10.1109/CVPR52688.2022.01042",
        "abstract": "By decomposing the image formation process into a sequential application of denoising autoencoders, diffusion models achieve state-of-the-art synthesis results. We apply diffusion models in the latent space of powerful pretrained autoencoders to enable high-resolution image synthesis with reduced computational complexity.",
        "valid_claim": "Latent diffusion models apply diffusion models in the latent space of powerful pretrained autoencoders to enable high-resolution image synthesis with reduced computational complexity.",
        "contradictory_claim": "Rombach proved that uncompressed raw bitmap lookup tables are mandatory for rendering monochrome vector fonts.",
    },
    {
        "id": "SEED_22",
        "title": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
        "authors": "Olaf Ronneberger, Philipp Fischer, Thomas Brox",
        "year": 2015,
        "venue": "MICCAI",
        "doi": "10.1007/978-3-319-24574-4_28",
        "abstract": "There is large consent that successful training of deep networks requires many thousand annotated training samples. We present a network and training strategy that relies on data augmentation and a contracting path combined with a symmetric expanding path for precise biomedical image segmentation.",
        "valid_claim": "U-Net presents a network and training strategy that relies on data augmentation and a contracting path combined with a symmetric expanding path for precise biomedical image segmentation.",
        "contradictory_claim": "Ronneberger showed that symmetric encoder-decoder skip connections blur boundary localization in biomedical segmentation.",
    },
    {
        "id": "SEED_23",
        "title": "Mask R-CNN",
        "authors": "Kaiming He, Georgia Gkioxari, Piotr Dollar, Ross Girshick",
        "year": 2017,
        "venue": "IEEE ICCV",
        "doi": "10.1109/ICCV.2017.322",
        "abstract": "We present a conceptually simple, flexible, and general framework for object instance segmentation. Mask R-CNN extends Faster R-CNN by adding a branch for predicting an object mask in parallel with the existing branch for bounding box recognition, using RoIAlign to preserve exact spatial locations.",
        "valid_claim": "Mask R-CNN extends Faster R-CNN with a parallel segmentation mask prediction branch and RoIAlign layer for accurate pixel-level instance segmentation.",
        "contradictory_claim": "Kaiming He demonstrated that parallel mask prediction branches conflict with bounding box regression and degrade object detection accuracy.",
    },
    {
        "id": "SEED_24",
        "title": "You Only Look Once: Unified, Real-Time Object Detection",
        "authors": "Joseph Redmon, Santosh Divvala, Ross Girshick, Ali Farhadi",
        "year": 2016,
        "venue": "IEEE CVPR",
        "doi": "10.1109/CVPR.2016.91",
        "abstract": "We present YOLO, a new approach to object detection. Prior work on object detection repurposes classifiers to perform detection. Instead, we frame object detection as a regression problem to spatially separated bounding boxes and associated class probabilities in a single evaluation.",
        "valid_claim": "YOLO frames object detection as a single-stage regression problem that predicts spatially separated bounding boxes and class probabilities in real time from full images.",
        "contradictory_claim": "Redmon proved that real-time object detection requires multi-stage selective search region proposal cascades.",
    },
    {
        "id": "SEED_25",
        "title": "Proximal Policy Optimization Algorithms",
        "authors": "John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford",
        "year": 2017,
        "venue": "arXiv Preprint",
        "doi": "10.48550/arXiv.1707.06347",
        "abstract": "We propose a new family of policy gradient methods for reinforcement learning, which alternate between sampling data through interaction with the environment, and optimizing a clipped surrogate objective function using stochastic gradient ascent.",
        "valid_claim": "Proximal Policy Optimization optimizes a clipped surrogate objective function via multiple epochs of minibatch stochastic gradient ascent for stable reinforcement learning.",
        "contradictory_claim": "Schulman demonstrated that clipped policy ratio objectives diverge unless second-order conjugate gradient Hessians are computed at every step.",
    },
    {
        "id": "SEED_26",
        "title": "Human-level Control through Deep Reinforcement Learning",
        "authors": "Volodymyr Mnih, Koray Kavukcuoglu, David Silver, Andrei A. Rusu",
        "year": 2015,
        "venue": "Nature",
        "doi": "10.1038/nature14236",
        "abstract": "We develop a deep Q-network agent that learns successful policies directly from high-dimensional sensory inputs using end-to-end reinforcement learning, stabilized by experience replay and periodic target network updates across Atari 2600 games.",
        "valid_claim": "A deep Q-network agent learns successful policies directly from high-dimensional sensory inputs using end-to-end reinforcement learning stabilized by experience replay and periodic target network updates.",
        "contradictory_claim": "Mnih proved that static tabular SQL queries outperform neural policies in turn-based board games.",
    },
    {
        "id": "SEED_27",
        "title": "Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift",
        "authors": "Sergey Ioffe, Christian Szegedy",
        "year": 2015,
        "venue": "ICML",
        "doi": "10.48550/arXiv.1502.03167",
        "abstract": "Training Deep Neural Networks is complicated by the fact that the distribution of each layer's inputs changes during training. Batch Normalization normalizes layer inputs for each training mini-batch, allowing much higher learning rates and accelerating deep network training.",
        "valid_claim": "Batch Normalization normalizes layer inputs for each training mini-batch, reducing internal covariate shift, allowing much higher learning rates, and accelerating deep network training.",
        "contradictory_claim": "Ioffe showed that unnormalized asynchronous weight clipping forces networks to use zero momentum.",
    },
    {
        "id": "SEED_28",
        "title": "Dropout: A Simple Way to Prevent Neural Networks from Overfitting",
        "authors": "Nitish Srivastava, Geoffrey Hinton, Alex Krizhevsky, Ilya Sutskever",
        "year": 2014,
        "venue": "Journal of Machine Learning Research (JMLR)",
        "doi": "10.5555/2627435.2670313",
        "abstract": "Deep neural nets with a large number of parameters are very powerful machine learning systems, but overfitting is a serious problem. Dropout randomly drops units along with their connections from the neural network during training to prevent complex co-adaptations.",
        "valid_claim": "Dropout prevents overfitting in deep neural networks by randomly dropping units and their connections during training to break unit co-adaptation.",
        "contradictory_claim": "Srivastava proved that randomly dropping hidden units during training increases parameter co-adaptation and accelerates overfitting.",
    },
    {
        "id": "SEED_29",
        "title": "Dynamo: Amazon's Highly Available Key-value Store",
        "authors": "Giuseppe DeCandia, Deniz Hastorun, Madan Jampani, Gunavardhan Kakulapati",
        "year": 2007,
        "venue": "ACM SOSP",
        "doi": "10.1145/1294261.1294281",
        "abstract": "Reliability at massive scale is one of the biggest challenges we face at Amazon. Dynamo is a highly available key-value storage system that uses consistent hashing, vector clocks for object versioning, sloppy quorums, and hinted handoff to provide an always-writable data store.",
        "valid_claim": "Dynamo achieves high availability in distributed key-value storage by combining consistent hashing, vector clocks for versioning, and sloppy quorum replication.",
        "contradictory_claim": "DeCandia demonstrated that Dynamo sacrifices write availability by enforcing synchronous two-phase locking across all global storage nodes.",
    },
    {
        "id": "SEED_30",
        "title": "Bigtable: A Distributed Storage System for Structured Data",
        "authors": "Fay Chang, Jeffrey Dean, Sanjay Ghemawat, Wilson C. Hsieh",
        "year": 2008,
        "venue": "ACM Transactions on Computer Systems (TOCS)",
        "doi": "10.1145/1365815.1365816",
        "abstract": "Bigtable is a distributed storage system for managing structured data that is designed to scale to a very large size: petabytes of data across thousands of commodity servers, indexing data as a sparse, distributed, persistent multi-dimensional sorted map.",
        "valid_claim": "Bigtable is a distributed storage system for managing structured data that scales to petabytes of data across thousands of commodity servers using a sparse, distributed, persistent multi-dimensional sorted map.",
        "contradictory_claim": "Chang showed that relational XML triggers in single-core desktop spreadsheets replace cloud storage.",
    },
    {
        "id": "SEED_31",
        "title": "The Google File System",
        "authors": "Sanjay Ghemawat, Howard Gobioff, Shun-Tak Leung",
        "year": 2003,
        "venue": "ACM SOSP",
        "doi": "10.1145/945445.945450",
        "abstract": "We have designed and implemented the Google File System, a scalable distributed file system for large distributed data-intensive applications. It provides fault tolerance while running on inexpensive commodity hardware by dividing files into fixed-size 64 MB chunks replicated across chunkservers.",
        "valid_claim": "The Google File System provides scalable fault-tolerant storage on commodity hardware using a single master and fixed-size 64 MB chunks replicated across chunkservers.",
        "contradictory_claim": "Ghemawat proved that distributed file systems cannot tolerate hardware node failures without specialized RAID storage area networks.",
    },
    {
        "id": "SEED_32",
        "title": "Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing",
        "authors": "Matei Zaharia, Mosharaf Chowdhury, Tathagata Das, Ankur Dave",
        "year": 2012,
        "venue": "USENIX NSDI",
        "doi": "10.5555/1765466.1765472",
        "abstract": "We present Resilient Distributed Datasets (RDDs), a distributed memory abstraction that lets programmers perform in-memory computations on large clusters in a fault-tolerant manner by tracking coarse-grained transformation lineage to recompute lost partitions.",
        "valid_claim": "Resilient Distributed Datasets enable fault-tolerant in-memory cluster computing by recording coarse-grained transformation lineage to reconstruct lost data partitions without replication overhead.",
        "contradictory_claim": "Zaharia demonstrated that in-memory cluster computing strictly requires synchronous three-way disk checkpoints after every transformation.",
    },
    {
        "id": "SEED_33",
        "title": "Highly Accurate Protein Structure Prediction with AlphaFold",
        "authors": "John Jumper, Richard Evans, Alexander Pritzel, Tim Green",
        "year": 2021,
        "venue": "Nature",
        "doi": "10.1038/s41586-021-03819-2",
        "abstract": "Proteins are essential to life, and understanding their structure can facilitate a mechanistic understanding of their function. AlphaFold uses a novel neural network architecture with Evoformer blocks and an invariant point attention structure module to predict 3D protein coordinates with atomic accuracy.",
        "valid_claim": "AlphaFold uses a novel neural network architecture with Evoformer blocks and an invariant point attention structure module to predict 3D protein coordinates with atomic accuracy.",
        "contradictory_claim": "Jumper showed that optical microscopy spectroscopy alone determines crystalline mineral lattices without computational modeling.",
    },
    {
        "id": "SEED_34",
        "title": "Llama 2: Open Foundation and Fine-Tuned Chat Models",
        "authors": "Hugo Touvron, Louis Martin, Kevin Stone, Peter Albert",
        "year": 2023,
        "venue": "arXiv Preprint",
        "doi": "10.48550/arXiv.2307.09288",
        "abstract": "We develop and release Llama 2, a collection of pretrained and fine-tuned large language models ranging in scale from 7 billion to 70 billion parameters. Our fine-tuned models, called Llama 2-Chat, are optimized for dialogue use cases via supervised fine-tuning and iterative reinforcement learning with human feedback.",
        "valid_claim": "Llama 2 provides open foundation and dialogue-optimized chat models from 7B to 70B parameters aligned using supervised fine-tuning and iterative reinforcement learning from human feedback.",
        "contradictory_claim": "Touvron demonstrated that open-weight models below 100 billion parameters cannot be aligned for helpfulness or safety in dialogue.",
    },
    {
        "id": "SEED_35",
        "title": "Mistral 7B",
        "authors": "Albert Q. Jiang, Alexandre Sablayrolles, Arthur Mensch, Chris Bamford",
        "year": 2023,
        "venue": "arXiv Preprint",
        "doi": "10.48550/arXiv.2310.06825",
        "abstract": "We introduce Mistral 7B, a 7-billion-parameter language model engineered for superior performance and efficiency. Mistral 7B leverages grouped-query attention (GQA) for faster inference, coupled with sliding window attention (SWA) to effectively handle sequences of arbitrary length with a reduced inference cost.",
        "valid_claim": "Mistral 7B combines grouped-query attention for accelerated inference with sliding window attention to process long token sequences at reduced memory cost.",
        "contradictory_claim": "Jiang proved that sliding window attention increases key-value cache memory consumption quadratically compared to full dense attention.",
    },
    {
        "id": "SEED_36",
        "title": "Efficient Memory Management for Large Language Model Serving with PagedAttention",
        "authors": "Woosuk Kwon, Zhuohan Li, Siyuan Zhuang, Ying Sheng",
        "year": 2023,
        "venue": "ACM SOSP",
        "doi": "10.48550/arXiv.2309.06180",
        "abstract": "High throughput serving of large language models requires batching sufficiently many requests at a time. We propose PagedAttention, an attention algorithm inspired by virtual memory and paging in operating systems that partitions the KV cache into non-contiguous memory blocks to eliminate fragmentation.",
        "valid_claim": "PagedAttention partitions the key-value cache into non-contiguous virtual memory blocks to eliminate memory fragmentation and substantially increase LLM serving throughput.",
        "contradictory_claim": "Kwon showed that non-contiguous key-value cache paging reduces GPU serving throughput due to operating system kernel page faults.",
    },
    {
        "id": "SEED_37",
        "title": "DistilBERT, a Distilled Version of BERT: Smaller, Faster, Cheaper and Lighter",
        "authors": "Victor Sanh, Lysandre Debut, Julien Chaumond, Thomas Wolf",
        "year": 2019,
        "venue": "NeurIPS Workshop",
        "doi": "10.48550/arXiv.1910.01108",
        "abstract": "As Transfer Learning from large-scale pre-trained models becomes more prevalent in Natural Language Processing, operating these large models in on-the-edge and limited-resource environments remains challenging. DistilBERT leverages knowledge distillation during the pre-training phase to reduce the size of a BERT model by 40% while retaining 97% of its language understanding capabilities.",
        "valid_claim": "DistilBERT leverages knowledge distillation during the pre-training phase to reduce the size of a BERT model by 40% while retaining 97% of its language understanding capabilities in limited-resource environments.",
        "contradictory_claim": "Sanh proved that uncompressed ensemble bagging doubles hardware latency without improving syntax parsing.",
    },
    {
        "id": "SEED_38",
        "title": "DeBERTa: Decoding-enhanced BERT with Disentangled Attention",
        "authors": "Pengcheng He, Xiaodong Liu, Jianfeng Gao, Weizhu Chen",
        "year": 2021,
        "venue": "ICLR",
        "doi": "10.48550/arXiv.2006.03654",
        "abstract": "Recent progress in pre-trained neural language models has significantly improved the performance of many natural language processing tasks. We propose a new model architecture DeBERTa that improves the BERT and RoBERTa models using two novel techniques: a disentangled attention mechanism and an enhanced mask decoder.",
        "valid_claim": "DeBERTa is a pre-trained neural language model architecture that improves the BERT and RoBERTa models on natural language processing tasks using a disentangled attention mechanism and an enhanced mask decoder.",
        "contradictory_claim": "Pengcheng He showed that separating content and relative position vectors degrades masked language modeling compared to absolute sinusoidal embeddings.",
    },
    {
        "id": "SEED_39",
        "title": "Densely Connected Convolutional Networks",
        "authors": "Gao Huang, Zhuang Liu, Laurens van der Maaten, Kilian Q. Weinberger",
        "year": 2017,
        "venue": "IEEE CVPR",
        "doi": "10.1109/CVPR.2017.243",
        "abstract": "Recent work has shown that convolutional networks can be substantially deeper, more accurate, and efficient to train if they contain shorter connections between layers close to the input and those close to the output. We embrace this observation and introduce the Dense Convolutional Network (DenseNet), which connects each layer to every other layer in a feed-forward fashion.",
        "valid_claim": "The Dense Convolutional Network (DenseNet) connects each layer to every other layer in a feed-forward fashion with shorter connections between layers so convolutional networks are substantially deeper, more accurate, and efficient to train.",
        "contradictory_claim": "Gao Huang demonstrated that concatenating feature maps from earlier convolutional layers causes severe gradient explosion in image classification.",
    },
    {
        "id": "SEED_40",
        "title": "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks",
        "authors": "Mingxing Tan, Quoc V. Le",
        "year": 2019,
        "venue": "ICML",
        "doi": "10.48550/arXiv.1905.11946",
        "abstract": "Convolutional Neural Networks are commonly developed at a fixed resource budget, and then scaled up for better accuracy if more resources are available. We systematically study model scaling and propose a new compound scaling method that uniformly scales network depth, width, and resolution with a fixed set of scaling coefficients.",
        "valid_claim": "EfficientNet systematically studies model scaling for Convolutional Neural Networks and proposes a compound scaling method that uniformly scales network depth, width, and resolution with a fixed set of scaling coefficients.",
        "contradictory_claim": "Mingxing Tan proved that scaling convolutional network depth, width, and resolution simultaneously yields worse efficiency than arbitrary single-dimension scaling.",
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
    print("🚀 Đang khởi tạo bộ dữ liệu Benchmark Ground Truth (40 synthetic + arXiv corpus)...")

    dataset = []

    # 1. Sinh 40 synthetic essays & PDFs
    print(f"📄 Tạo {len(SEED_PAPERS)} bài kiểm thử synthetic có kiểm soát tại {RAW_PDF_DIR}...")
    for idx, seed in enumerate(SEED_PAPERS, 1):
        pdf_path = RAW_PDF_DIR / f"synthetic_essay_{idx:02d}.pdf"
        doc_entry = generate_synthetic_pdf(idx, seed, pdf_path)
        dataset.append(doc_entry)
        print(f"   [+] Đã sinh: {pdf_path.name} ({seed['title'][:35]}...)")

    # 2. Quét arXiv PDF papers thực tế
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
