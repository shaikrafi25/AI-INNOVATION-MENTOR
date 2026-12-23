import asyncio
from collections import OrderedDict
from typing import Optional, Union, List

from app.vector_db.chroma_db import collection
from app.services.embedding_service import embedding_service


class VectorService:
    """
    Service for interacting with ChromaDB.

    Supports:
    - Adding/updating documents
    - Semantic search
    - Filtering by document type
    - Optional filtering by domain
    - LRU query embedding cache for faster repeated searches
    """

    def __init__(self):
        # LRU cache of query embeddings during the lifetime of the API process.
        self._query_embedding_cache: OrderedDict[str, list] = OrderedDict()

        # Keep cache reasonably small.
        self._max_cache_size = 200

    async def add_document(
        self,
        document_id: str,
        text: str,
        metadata: dict
    ):
        """
        Add or update a document in ChromaDB.

        Uses upsert so the same document can be safely
        indexed multiple times.
        """

        embedding = await embedding_service.generate_embedding(
            text
        )

        await asyncio.to_thread(
            collection.upsert,
            ids=[document_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata]
        )

    async def _get_query_embedding(self, query: str):
        """
        Generate an embedding for a query.

        Uses an in-memory LRU cache so identical queries do not
        repeatedly call the Gemini embedding API.
        """

        cache_key = query.strip().lower()

        if cache_key in self._query_embedding_cache:
            self._query_embedding_cache.move_to_end(cache_key)
            return self._query_embedding_cache[cache_key]

        embedding = await embedding_service.generate_embedding(
            query
        )

        # Prevent unlimited cache growth (evict least recently used).
        if len(self._query_embedding_cache) >= self._max_cache_size:
            self._query_embedding_cache.popitem(last=False)

        self._query_embedding_cache[cache_key] = embedding

        return embedding

    async def search(
        self,
        query: str,
        n_results: int = 5,
        document_type: Optional[str] = None,
        domain: Optional[Union[str, List[str]]] = None
    ):
        """
        Perform semantic search in ChromaDB.

        Optional filters:
        - document_type
        - domain (single string or list of domain aliases)

        Query embeddings are cached to reduce repeated
        Gemini embedding API calls.
        """

        empty_result = {
            "ids": [[]],
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]],
        }

        if not query or not query.strip() or n_results <= 0:
            return empty_result

        total_count = await asyncio.to_thread(collection.count)
        if total_count == 0:
            return empty_result

        embedding = await self._get_query_embedding(query)

        query_kwargs = {
            "query_embeddings": [embedding],
            "n_results": min(n_results, total_count)
        }

        conditions = []

        if document_type:
            conditions.append({
                "type": document_type
            })

        if domain:
            if isinstance(domain, list):
                if len(domain) == 1:
                    conditions.append({
                        "domain": domain[0]
                    })
                elif len(domain) > 1:
                    conditions.append({
                        "domain": {
                            "$in": domain
                        }
                    })
            else:
                conditions.append({
                    "domain": domain
                })

        if len(conditions) == 1:
            query_kwargs["where"] = conditions[0]

        elif len(conditions) > 1:
            query_kwargs["where"] = {
                "$and": conditions
            }

        results = await asyncio.to_thread(
            collection.query,
            **query_kwargs
        )

        return results


vector_service = VectorService()