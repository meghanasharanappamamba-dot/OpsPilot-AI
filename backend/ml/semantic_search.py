from functools import lru_cache

import numpy as np

import os

def SentenceTransformer(*args, **kwargs):
    from sentence_transformers import SentenceTransformer as Transformer

    return Transformer(*args, **kwargs)


MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)


@lru_cache(maxsize=1)
def get_embedding_model():

    if os.getenv("EMBEDDING_BACKEND", "torch").lower() == "onnx":

        from ml.onnx_embeddings import OnnxEmbeddingModel

        return OnnxEmbeddingModel(MODEL_NAME)

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu",
        trust_remote_code=False
    )


def rank_similar_incidents(

    query_text: str,

    incident_texts: list[str],

    top_k: int = 3,

    minimum_similarity: float = 0.35

):

    if not incident_texts:

        return []


    model = get_embedding_model()


    embeddings = model.encode(

        [query_text] + incident_texts,

        normalize_embeddings=True,

        convert_to_numpy=True,

        show_progress_bar=False

    )


    query_embedding = embeddings[0]

    incident_embeddings = embeddings[1:]


    similarities = np.clip(

        incident_embeddings @ query_embedding,

        -1.0,

        1.0

    )


    ranked_indices = np.argsort(
        -similarities
    )


    results = []


    for index in ranked_indices:

        score = float(
            similarities[index]
        )

        if score < minimum_similarity:

            continue

        results.append({

            "index": int(index),

            "similarity": round(score, 4)

        })


        if len(results) >= top_k:

            break


    return results

if __name__ == "__main__":

    query = (
        "Unable to sign in using valid credentials"
    )

    previous_incidents = [

        "Employee authentication failed "
        "despite entering the correct password",

        "Laptop battery is not charging",

        "The user cannot access their account "
        "after resetting credentials",

        "Database backup operation failed"

    ]


    results = rank_similar_incidents(
        query,
        previous_incidents
    )


    print("\nQuery:")
    print(query)

    print("\nSimilar incidents:")


    for result in results:

        print(

            previous_incidents[
                result["index"]
            ],

            "| Similarity:",

            result["similarity"]

        )