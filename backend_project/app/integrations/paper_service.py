import logging
from typing import List, Dict, Any, Optional

from app.database import get_database
from app.services.vector_service import vector_service
from app.utils.domain_taxonomy import normalize_domain, get_chromadb_domain_filter

logger = logging.getLogger("app.integrations.paper_service")


class PaperService:
    """
    Service responsible for:

    1. Managing research papers
    2. Reading papers from MongoDB
    3. Providing fallback seed papers
    4. Adding papers to MongoDB
    5. Indexing papers into ChromaDB
    6. Searching papers using ChromaDB semantic retrieval
    """

    def __init__(self):

        # ---------------------------------------------------------
        # Default seed papers
        # ---------------------------------------------------------

        self._seed_papers = [

            {
                "id": "paper_101",
                "title": "Attention Is All You Need",
                "authors": [
                    "Ashish Vaswani",
                    "Noam Shazeer",
                    "Niki Parmar"
                ],
                "abstract": (
                    "We propose the Transformer, a model architecture "
                    "relying entirely on attention mechanisms."
                ),
                "domain": "Natural Language Processing",
                "year": 2017,
                "url": "https://arxiv.org/abs/1706.03762",
                "doi": "10.48550/arXiv.1706.03762",
                "uploaded_by": "Member 4"
            },

            {
                "id": "paper_102",
                "title": "Deep Residual Learning for Image Recognition",
                "authors": [
                    "Kaiming He",
                    "Xiangyu Zhang",
                    "Shaoqing Ren",
                    "Jian Sun"
                ],
                "abstract": (
                    "Deeper neural networks are more difficult to train. "
                    "We present a residual learning framework to ease the "
                    "training of networks that are substantially deeper."
                ),
                "domain": "Computer Vision",
                "year": 2016,
                "url": "https://arxiv.org/abs/1512.03385",
                "doi": "10.1109/CVPR.2016.90",
                "uploaded_by": "Member 4"
            },

            {
                "id": "paper_103",
                "title": (
                    "Retrieval-Augmented Generation for "
                    "Knowledge-Intensive NLP Tasks"
                ),
                "authors": [
                    "Patrick Lewis",
                    "Ethan Perez",
                    "Aleksandra Piktus"
                ],
                "abstract": (
                    "We explore Retrieval-Augmented Generation (RAG) "
                    "models which combine pre-trained parametric and "
                    "non-parametric memory for language generation."
                ),
                "domain": "Natural Language Processing",
                "year": 2020,
                "url": "https://arxiv.org/abs/2005.11401",
                "doi": "10.48550/arXiv.2005.11401",
                "uploaded_by": "Member 4"
            }
        ]

    # ============================================================
    # LIST PAPERS
    # ============================================================

    async def list_papers(
        self,
        limit: int = 20
    ) -> List[Dict[str, Any]]:

        db = get_database()

        if db is not None:

            cursor = db.research_papers.find().limit(limit)

            db_papers = []

            async for doc in cursor:

                doc["id"] = str(
                    doc.get("_id", doc.get("id"))
                )

                doc.pop("_id", None)

                db_papers.append(doc)

            if db_papers:

                logger.info(
                    "Loaded %d papers from MongoDB.",
                    len(db_papers)
                )

                return db_papers

        logger.info(
            "Using %d seed papers.",
            min(limit, len(self._seed_papers))
        )

        return self._seed_papers[:limit]

    # ============================================================
    # SEARCH PAPERS USING CHROMADB SEMANTIC RETRIEVAL
    # ============================================================

    async def search_papers(
        self,
        query: str,
        domain: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search research papers using semantic similarity in ChromaDB.

        The query is converted into an embedding and compared
        against indexed research papers.

        Args:
            query: Natural-language research query.
            domain: Optional domain filter.

        Returns:
            A list of semantically relevant research papers.
        """

        if not query or not query.strip():

            logger.warning(
                "Empty paper search query received."
            )

            return []

        try:

            # -----------------------------------------------------
            # Search ChromaDB using semantic similarity (papers only)
            # -----------------------------------------------------

            domain_filter = None
            apply_python_domain_filter = False
            if domain and domain.strip():
                normalized = normalize_domain(domain)
                if normalized:
                    domain_filter = get_chromadb_domain_filter(normalized)
                else:
                    apply_python_domain_filter = True

            results = await vector_service.search(
                query=query,
                n_results=10 if apply_python_domain_filter else 5,
                document_type="paper",
                domain=domain_filter
            )

            documents = results.get(
                "documents",
                [[]]
            )[0]

            metadatas = results.get(
                "metadatas",
                [[]]
            )[0]

            distances = results.get(
                "distances",
                [[]]
            )[0]

            ids = results.get(
                "ids",
                [[]]
            )[0]

            papers = []

            for index, document in enumerate(documents):

                metadata = (
                    metadatas[index]
                    if index < len(metadatas)
                    else {}
                )

                paper_id = (
                    ids[index]
                    if index < len(ids)
                    else f"retrieved_paper_{index}"
                )

                paper_domain = str(
                    metadata.get(
                        "domain",
                        ""
                    )
                )

                # -------------------------------------------------
                # Optional fallback domain filtering (unmapped alias)
                # -------------------------------------------------

                if apply_python_domain_filter and domain and domain.strip():

                    requested_domain = (
                        domain.strip().lower()
                    )

                    if requested_domain not in paper_domain.lower():

                        continue

                # -------------------------------------------------
                # Convert authors string into a list
                # -------------------------------------------------

                authors_value = metadata.get(
                    "authors",
                    ""
                )

                if isinstance(authors_value, str):

                    authors = [
                        author.strip()
                        for author in authors_value.split(",")
                        if author.strip()
                    ]

                elif isinstance(authors_value, list):

                    authors = authors_value

                else:

                    authors = []

                # -------------------------------------------------
                # Build API paper response
                # -------------------------------------------------

                paper = {
                    "id": paper_id,

                    "title": metadata.get(
                        "title",
                        "Unknown"
                    ),

                    "authors": authors,

                    "year": metadata.get(
                        "year",
                        "Unknown"
                    ),

                    "domain": (
                        paper_domain
                        if paper_domain
                        else "Unknown"
                    ),

                    "url": metadata.get(
                        "url",
                        ""
                    ),

                    "abstract": document,

                    "distance": (
                        distances[index]
                        if index < len(distances)
                        else None
                    )
                }

                papers.append(paper)

            logger.info(
                "Semantic search returned %d papers for query: %s",
                len(papers),
                query
            )

            return papers

        except Exception as e:

            logger.exception(
                "Semantic paper search failed: %s",
                e
            )

            return []

    # ============================================================
    # ADD PAPER
    # ============================================================

    async def add_paper(
        self,
        paper_data: Dict[str, Any]
    ) -> Dict[str, Any]:

        db = get_database()

        # ---------------------------------------------------------
        # MongoDB
        # ---------------------------------------------------------

        if db is not None:

            result = await db.research_papers.insert_one(
                paper_data
            )

            paper_data["id"] = str(
                result.inserted_id
            )

            paper_data.pop("_id", None)

        else:

            paper_data["id"] = (
                f"paper_{len(self._seed_papers) + 101}"
            )

            self._seed_papers.append(
                paper_data
            )

        # ---------------------------------------------------------
        # Prepare searchable text
        # ---------------------------------------------------------

        authors = paper_data.get(
            "authors",
            []
        )

        if isinstance(authors, list):

            authors_text = ", ".join(
                str(author)
                for author in authors
            )

        else:

            authors_text = str(
                authors
            )

        searchable_text = f"""
Title:
{paper_data.get("title", "")}

Authors:
{authors_text}

Domain:
{paper_data.get("domain", "")}

Year:
{paper_data.get("year", "")}

Abstract:
{paper_data.get("abstract", "")}
"""

        # ---------------------------------------------------------
        # ChromaDB metadata
        # ---------------------------------------------------------

        metadata = {
            "type": "paper",

            "paper_id": str(paper_data["id"]),

            "title": paper_data.get(
                "title",
                ""
            ),

            "domain": paper_data.get(
                "domain",
                ""
            ),

            "year": str(
                paper_data.get(
                    "year",
                    ""
                )
            ),

            "url": paper_data.get(
                "url",
                ""
            ),

            "authors": authors_text
        }

        # ---------------------------------------------------------
        # Add to ChromaDB
        # ---------------------------------------------------------

        try:

            await vector_service.add_document(
                document_id=paper_data["id"],
                text=searchable_text,
                metadata=metadata
            )

            logger.info(
                "Indexed paper '%s' into ChromaDB.",
                paper_data.get("title")
            )

        except Exception:

            logger.exception(
                "Failed to index paper '%s' into ChromaDB.",
                paper_data.get("title")
            )

            raise

        return paper_data


# ================================================================
# SINGLE SERVICE INSTANCE
# ================================================================

paper_service = PaperService()