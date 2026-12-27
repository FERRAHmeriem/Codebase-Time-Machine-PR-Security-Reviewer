import chromadb
import ollama

from reviewer.parser import git

EMBED_MODEL = "nomic-embed-text"
MAX_CHARS = 2000


def embed(text):
    return ollama.embed(model=EMBED_MODEL, input=text).embeddings[0]


def get_collection(base="main"):
    """Store every past Python commit of `base` that is not stored yet."""
    collection = chromadb.PersistentClient(path=".chroma").get_or_create_collection("commits")
    log = git("log", "--no-merges", "--format=%x00%H%n%s", "-p", base, "--", "*.py")
    known = set(collection.get()["ids"])
    for entry in log.split("\x00")[1:]:
        commit_id, text = entry.split("\n", 1)
        if commit_id not in known:
            text = text[:MAX_CHARS]
            collection.add(ids=[commit_id], embeddings=[embed(text)], documents=[text])
    return collection


def search_history(code, limit=2):
    """Return the past commits most similar to `code`."""
    collection = get_collection()
    if collection.count() == 0:
        return []
    result = collection.query(
        query_embeddings=[embed(code[:MAX_CHARS])],
        n_results=min(limit, collection.count()),
    )
    return result["documents"][0]
