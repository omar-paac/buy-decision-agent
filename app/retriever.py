"""Dense retrieval over the corpus: embeddings in an in-memory Qdrant collection, built once at startup."""

from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient, models

from app.corpus import load_corpus

EMBED_MODEL = "text-embedding-3-small"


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
