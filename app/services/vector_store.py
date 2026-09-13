import json
from pathlib import Path

import numpy as np


# ============================================================
# Base directory
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INDEX_DIR = BASE_DIR / "data" / "vector_index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# Vector index files
# ============================================================

VECTORS_FILE = INDEX_DIR / "vectors.npy"
META_FILE = INDEX_DIR / "metadata.json"


# ============================================================
# Load vector index
# ============================================================

def load_index():
    """
    Load stored vectors and metadata.

    If the index does not exist, return an empty index.
    """

    if not VECTORS_FILE.exists() or not META_FILE.exists():
        return np.empty((0, 384), dtype=np.float32), []

    try:
        vectors = np.load(VECTORS_FILE)

        metadata = json.loads(
            META_FILE.read_text(
                encoding="utf-8"
            )
        )

        return vectors, metadata

    except Exception:
        return np.empty((0, 384), dtype=np.float32), []


# ============================================================
# Save vector index
# ============================================================

def save_index(vectors, metadata):
    """
    Save vectors and metadata to disk.
    """

    np.save(
        VECTORS_FILE,
        np.asarray(
            vectors,
            dtype=np.float32
        )
    )

    META_FILE.write_text(
        json.dumps(
            metadata,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


# ============================================================
# Load metadata only
# ============================================================

def load_metadata():
    """
    Load metadata from the vector index.
    """

    if not META_FILE.exists():
        return []

    try:
        with open(
            META_FILE,
            "r",
            encoding="utf-8"
        ) as f:
            return json.load(f)

    except Exception:
        return []


# ============================================================
# Add document chunks
# ============================================================

def add_chunks(vectors, metadata):
    """
    Add new document embeddings and metadata
    to the existing vector index.

    If the same document source already exists,
    its old chunks are removed before adding
    the new version.

    This prevents duplicate document indexing.
    """

    old_vectors, old_metadata = load_index()

    new_vectors = np.asarray(
        vectors,
        dtype=np.float32
    )

    # --------------------------------------------------------
    # If there is no existing data
    # --------------------------------------------------------

    if old_vectors.size == 0 or not old_metadata:

        save_index(
            new_vectors,
            metadata
        )

        return

    # --------------------------------------------------------
    # Identify sources being added
    # --------------------------------------------------------

    new_sources = {
        item.get("source")
        for item in metadata
        if isinstance(item, dict)
    }

    # --------------------------------------------------------
    # Keep only old records whose source is NOT
    # being uploaded again
    # --------------------------------------------------------

    keep_indices = []

    for i, item in enumerate(old_metadata):

        source = item.get("source")

        if source not in new_sources:
            keep_indices.append(i)

    # --------------------------------------------------------
    # Keep old vectors
    # --------------------------------------------------------

    if keep_indices:

        kept_vectors = old_vectors[keep_indices]

        kept_metadata = [
            old_metadata[i]
            for i in keep_indices
        ]

    else:

        kept_vectors = np.empty(
            (0, new_vectors.shape[1]),
            dtype=np.float32
        )

        kept_metadata = []

    # --------------------------------------------------------
    # Combine old + new
    # --------------------------------------------------------

    if kept_vectors.size == 0:

        combined_vectors = new_vectors

    else:

        combined_vectors = np.vstack(
            [
                kept_vectors,
                new_vectors
            ]
        )

    combined_metadata = (
        kept_metadata
        + metadata
    )

    # --------------------------------------------------------
    # Save final index
    # --------------------------------------------------------

    save_index(
        combined_vectors,
        combined_metadata
    )


# ============================================================
# Semantic search
# ============================================================

def search(
    query_vector,
    top_k=4,
    min_score=0.20
):
    """
    Search the vector index using cosine-style
    similarity (dot product).

    Only results with a similarity score greater
    than or equal to min_score are returned.
    """

    vectors, metadata = load_index()

    # --------------------------------------------------------
    # No documents available
    # --------------------------------------------------------

    if vectors.size == 0 or not metadata:
        return []

    # --------------------------------------------------------
    # Convert query to numpy array
    # --------------------------------------------------------

    query = np.asarray(
        query_vector,
        dtype=np.float32
    )

    # --------------------------------------------------------
    # Calculate similarity scores
    # --------------------------------------------------------

    scores = vectors @ query

    # --------------------------------------------------------
    # Get highest scoring results
    # --------------------------------------------------------

    indices = np.argsort(scores)[::-1][:top_k]

    results = []

    # --------------------------------------------------------
    # Build search results
    # --------------------------------------------------------

    for i in indices:

        score = float(
            scores[int(i)]
        )

        # Ignore low-relevance results
        if score < min_score:
            continue

        results.append(
            {
                **metadata[int(i)],
                "score": score
            }
        )

    return results