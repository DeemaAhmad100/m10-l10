import re
from typing import Tuple

PROMPT_TEMPLATE = """\
You are answering a recipe question. Use ONLY the numbered sources below.
Cite each claim with the source number in square brackets, e.g. [1].
If the sources do not contain the answer, say: I cannot answer this from the available sources.

Sources:
{sources}

Question: {question}
Answer:"""

SENTINEL = "I cannot answer this from the available sources"
CITATION_PATTERN = re.compile(r"\[(\d+)\]")


def assemble_prompt(question: str, chunks: list[dict]) -> Tuple[str, dict[int, dict]]:
    """Number the retrieved chunks 1..k and substitute into the prompt template."""
    numbered = {}
    source_lines = []

    for idx, chunk in enumerate(chunks, start=1):
        numbered[idx] = chunk
        source_lines.append(f"[{idx}] {chunk['text']}")

    prompt = PROMPT_TEMPLATE.format(
        sources="\n".join(source_lines),
        question=question,
    )

    return prompt, numbered


def extract_citations(answer: str, numbered: dict[int, dict]) -> list[dict]:
    """Pull [N]-style markers from `answer` and resolve to retrieved chunks."""
    citations = []
    seen = set()

    for match in CITATION_PATTERN.finditer(answer):
        idx = int(match.group(1))

        if idx in seen:
            continue

        if idx not in numbered:
            continue

        seen.add(idx)
        chunk = numbered[idx]

        citations.append(
            {
                "chunk_id": chunk["chunk_id"],
                "score": float(chunk.get("score", 1.0)),
            }
        )

    return citations


def compose_rag(question: str, embedder, weaviate_client, generator, k: int = 4) -> dict:
    """Run the four-stage RAG pipeline."""

    vector = embedder.encode(question).tolist()

    response = (
        weaviate_client.query
        .get("Chunk", ["chunk_id", "text"])
        .with_near_vector({"vector": vector})
        .with_additional(["certainty"])
        .with_limit(k)
        .do()
    )

    retrieved_objects = (
        response.get("data", {})
        .get("Get", {})
        .get("Chunk", [])
    )

    retrieved = []

    for obj in retrieved_objects:
        retrieved.append(
            {
                "chunk_id": obj["chunk_id"],
                "text": obj["text"],
                "score": float(obj["_additional"].get("certainty", 0.0)),
            }
        )

    if not retrieved:
        return {
            "answer": SENTINEL,
            "citations": [],
            "confidence": 0.0,
        }

    prompt, numbered = assemble_prompt(question, retrieved)

    raw = generator(
        prompt,
        max_new_tokens=256,
        do_sample=False,
    )[0]["generated_text"]

    citations = extract_citations(raw, numbered)

    if not citations:
        return {
            "answer": SENTINEL,
            "citations": [],
            "confidence": 0.0,
        }

    confidence = sum(c["score"] for c in citations) / len(citations)
    confidence = max(0.0, min(1.0, confidence))

    return {
        "answer": raw,
        "citations": citations,
        "confidence": confidence,
    }