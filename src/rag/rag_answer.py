"""Compose an answer from retrieved sources, without a generative model.

Every sentence in the answer is a quotation from a retrieved verse or report,
followed by its reference. Nothing is paraphrased into new religious content,
which is the failure mode that matters most for this corpus.
"""
import rag_config as cfg
import rag_retriever as retriever


def ask(question, limit=None):
    limit = limit or cfg.TOP_K
    results = retriever.search(question, kind="all", limit=max(4, limit // 2))
    if not results:
        return {
            "answer": "Nothing in the indexed Qur'an or hadith corpus matches that "
                      "question closely enough to quote.",
            "sources": [],
            "grounded": True,
        }

    quran = [r for r in results if r["type"] == "quran"][:3]
    hadith = [r for r in results if r["type"] == "hadith"][:2]

    parts = []
    if quran:
        parts.append("The Qur'an says:")
        for r in quran:
            parts.append(f"\u201c{r['text_en']}\u201d ({r['reference']})")
    if hadith:
        parts.append("And in the reported hadith:")
        for r in hadith:
            grade = f", graded {r['grade']}" if r.get("grade") else ""
            parts.append(f"\u201c{r['text_en'][:420]}\u201d ({r['reference']}{grade})")
    if not hadith:
        parts.append("No hadith in the local corpus matched closely, so none is quoted.")

    return {
        "answer": "\n\n".join(parts),
        "sources": results,
        "grounded": True,
        "note": "Quotations only. No interpretation has been generated.",
    }
