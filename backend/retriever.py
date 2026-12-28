
import numpy as np
from functools import lru_cache
from sentence_transformers import SentenceTransformer
import os
from backend.database import get_connection


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(
        MODEL_NAME,
        token = os.environ.get("HF_TOKEN")
    )


def get_reading_position(book, chapter_no, series="stormlight"):

    with get_connection() as conn:
        result = conn.execute("""
            SELECT MAX(pos)
            FROM chapters
            WHERE series = ?
              AND book = ?
              AND chapter_no = ?
        """, (series, book, chapter_no)).fetchone()

    if result is None or result[0] is None:
        raise ValueError(
            f"Book {book}, chapter {chapter_no} not found."
        )

    return result[0]


def search_events(
    question,
    cutoff,
    series="stormlight",
    top_k=5
):

    model = get_embedding_model()

    question_embedding = model.encode(
        question,
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype(np.float32)

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                event_id,
                chapter_id,
                pos,
                seq,
                summary,
                embedding
            FROM events
            WHERE series = ?
              AND pos <= ?
              AND embedding IS NOT NULL
            ORDER BY pos, seq
        """, (series, cutoff)).fetchall()

    results = []

    for event_id, chapter_id, pos, seq, summary, blob in rows:

        event_embedding = np.frombuffer(
            blob,
            dtype=np.float32
        )

        if event_embedding.shape != question_embedding.shape:
            continue

        similarity = float(
            np.dot(question_embedding, event_embedding)
        )

        results.append({
            "event_id": event_id,
            "chapter_id": chapter_id,
            "pos": pos,
            "seq": seq,
            "summary": summary,
            "similarity": similarity
        })

    results.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return results[:top_k]


def get_event_chunks(
    event_ids,
    cutoff,
    series="stormlight"
):

    if not event_ids:
        return []

    placeholders = ",".join("?" for _ in event_ids)

    query = f"""
        SELECT
            chunk_id,
            event_id,
            pos,
            seq,
            text
        FROM chunks
        WHERE event_id IN ({placeholders})
          AND series = ?
          AND pos <= ?
        ORDER BY pos, seq
    """

    params = (*event_ids, series, cutoff)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [
        {
            "chunk_id": row[0],
            "event_id": row[1],
            "pos": row[2],
            "seq": row[3],
            "text": row[4]
        }
        for row in rows
    ]


def get_event_characters(event_ids):

    if not event_ids:
        return []

    placeholders = ",".join("?" for _ in event_ids)

    query = f"""
        SELECT DISTINCT character
        FROM event_characters
        WHERE event_id IN ({placeholders})
        ORDER BY character
    """

    with get_connection() as conn:
        rows = conn.execute(query, event_ids).fetchall()

    return [row[0] for row in rows]


def get_character_notes(
    characters,
    cutoff,
    series="stormlight",
    max_notes_per_character=5
):

    if not characters:
        return []

    placeholders = ",".join("?" for _ in characters)

    query = f"""
        SELECT
            note_id,
            character,
            pos,
            note
        FROM character_notes
        WHERE series = ?
          AND pos <= ?
          AND character IN ({placeholders})
        ORDER BY character, pos DESC, note_id DESC
    """

    params = (series, cutoff, *characters)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    notes = []
    counts = {}

    for note_id, character, pos, note in rows:

        counts.setdefault(character, 0)

        if counts[character] >= max_notes_per_character:
            continue

        notes.append({
            "note_id": note_id,
            "character": character,
            "pos": pos,
            "note": note
        })

        counts[character] += 1

    return notes


def retrieve_context(
    question,
    book,
    chapter_no,
    series="stormlight",
    top_k=5,
    max_notes_per_character=5
):

    cutoff = get_reading_position(
        book=book,
        chapter_no=chapter_no,
        series=series
    )

    events = search_events(
        question=question,
        cutoff=cutoff,
        series=series,
        top_k=top_k
    )

    event_ids = [
        event["event_id"] for event in events
    ]

    chunks = get_event_chunks(
        event_ids=event_ids,
        cutoff=cutoff,
        series=series
    )

    characters = get_event_characters(event_ids)

    character_notes = get_character_notes(
        characters=characters,
        cutoff=cutoff,
        series=series,
        max_notes_per_character=max_notes_per_character
    )

    return {
        "cutoff": cutoff,
        "events": events,
        "chunks": chunks,
        "characters": characters,
        "character_notes": character_notes
    }
