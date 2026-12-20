"""Retrieval over the corpus, built once at startup. Every retriever is retrieve(query, k) -> chunks, best first.

dense: embeddings in an in-memory Qdrant collection. bm25: keyword scores. hybrid: the two fused by rank (RRF).
"""

import os
import re

from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient, models
from rank_bm25 import BM25Okapi

from app.corpus import load_corpus

EMBED_MODEL = "text-embedding-3-small"


def tokenize(text):
    """Lowercase words; a hyphenated part number counts whole and by its parts, so AN6289-4 and AN6289-4A stay apart."""
    tokens = []
    for word in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()):
        tokens.append(word)
        if "-" in word:
            tokens += word.split("-")
    return tokens


def build_bm25(corpus=None):
    corpus = corpus or load_corpus()
    index = BM25Okapi([tokenize(c["text"]) for c in corpus])

    def retrieve(query, k=4):
        scores = index.get_scores(tokenize(query))
        best = sorted(range(len(corpus)), key=lambda i: -scores[i])[:k]
        return [corpus[i] | {"score": float(scores[i])} for i in best]

    return retrieve


def build_hybrid(dense, bm25, pool=10, rrf_k=60):
    """Reciprocal rank fusion: each list adds 1 / (rrf_k + rank) to a chunk; ranks only, so the two score scales never mix."""

    def retrieve(query, k=4):
        fused, chunks = {}, {}
        for ranked in (dense(query, pool), bm25(query, pool)):
            for rank, hit in enumerate(ranked, 1):
                fused[hit["id"]] = fused.get(hit["id"], 0) + 1 / (rrf_k + rank)
                chunks.setdefault(hit["id"], hit)
        best = sorted(fused, key=lambda i: -fused[i])[:k]
        return [chunks[i] | {"score": fused[i]} for i in best]

    return retrieve


def build(name=None):
    """The retriever the app runs: RETRIEVER=dense (default), hybrid or bm25."""
    name = name or os.environ.get("RETRIEVER", "dense")
    if name == "bm25":
        return build_bm25()
    dense = build_dense()
    return build_hybrid(dense, build_bm25()) if name == "hybrid" else dense


def build_dense(corpus=None, embedder=None):
    """Return retrieve(query, k) -> chunks (id, source, title, text, score), best first."""
    corpus = corpus or load_corpus()
    embedder = embedder or OpenAIEmbeddings(model=EMBED_MODEL)
    vectors = embedder.embed_documents([c["text"] for c in corpus])
    client = QdrantClient(":memory:")
    client.create_collection("corpus", vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE))
    client.upsert("corpus", points=[models.PointStruct(id=i, vector=v, payload=c) for i, (c, v) in enumerate(zip(corpus, vectors))])

    def retrieve(query, k=4):
        hits = client.query_points("corpus", query=embedder.embed_query(query), limit=k).points
        return [h.payload | {"score": h.score} for h in hits]

    return retrieve
