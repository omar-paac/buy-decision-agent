"""BM25 and hybrid retrieval. No API key: dense is replaced by a fixed ranking."""

from app.retriever import build_bm25, build_hybrid, tokenize


def test_tokenize_keeps_part_numbers_apart():
    assert tokenize("AN6289-4A nut") == ["an6289-4a", "an6289", "4a", "nut"]
    assert "an6289-4" in tokenize("AN6289-4") and "an6289-4" not in tokenize("AN6289-4A")


def test_bm25_matches_part_and_vendor():
    bm25 = build_bm25()
    assert bm25("Meridian Aero MS28775-010 resells Atlas", 2)[0]["id"] == "BN-003"
    assert bm25("Quillon Aviation Parts late shipments", 2)[0]["id"] in {"BN-007", "BN-008"}


def test_replay_scoring():
    from evals.retrieval import score

    labelled = {"S09": {"BN-002", "SOP-2.8", "BN-012"}}
    row = score(build_bm25(), labelled, {"S09": ["AN6289-4 quote far below the others different part number"]})[0]
    assert row["recall"] == 1.0 and row["precision"] == 0.75 and row["mrr"] == 1.0  # BN-002, SOP-2.8, SOP-2.1, BN-012
    assert score(build_bm25(), labelled, {})[0]["recall"] == 0.0  # no search: nothing found


def test_hybrid_fuses_by_rank():
    corpus = {i: {"id": i, "text": i} for i in ("A", "B", "C")}
    dense = lambda q, k: [corpus["A"], corpus["B"], corpus["C"]][:k]  # noqa: E731
    bm25 = lambda q, k: [corpus["B"], corpus["A"], corpus["C"]][:k]  # noqa: E731
    hits = build_hybrid(dense, bm25, pool=3)("q", 3)
    assert [h["id"] for h in hits][2] == "C"
    assert abs(hits[0]["score"] - (1 / 61 + 1 / 62)) < 1e-12  # rank 1 in one list, rank 2 in the other
