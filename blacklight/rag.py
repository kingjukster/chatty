"""RAG (Retrieval-Augmented Generation) system for Blacklight"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Any
import hashlib

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
except ImportError:
    SentenceTransformer = None
    np = None

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import (
        Distance,
        VectorParams,
        PointStruct,
        Filter,
        FieldCondition,
        MatchValue,
    )
except ImportError:
    QdrantClient = None

from blacklight.config import DATA_DIR, RAG_CONTENT_DIR, EMBEDDINGS_DIR, Mode


class RAGSystem:
    """RAG system for retrieving Blacklight context"""
    
    def __init__(
        self,
        embedding_model: str = "all-MiniLM-L6-v2",
        use_qdrant: bool = False,
        qdrant_url: Optional[str] = None,
        qdrant_api_key: Optional[str] = None,
        collection_name: str = "blacklight_rag",
    ):
        """
        Initialize RAG system.
        
        Args:
            embedding_model: Sentence transformer model name
            use_qdrant: Whether to use Qdrant for vector storage
            qdrant_url: Qdrant server URL
            qdrant_api_key: Qdrant API key
            collection_name: Qdrant collection name
        """
        if SentenceTransformer is None:
            raise ImportError(
                "sentence-transformers is required. Install with: pip install sentence-transformers"
            )
        
        self.embedding_model_name = embedding_model
        self.embedding_model = SentenceTransformer(embedding_model)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        
        self.use_qdrant = use_qdrant
        self.collection_name = collection_name
        
        if use_qdrant:
            if QdrantClient is None:
                raise ImportError(
                    "qdrant-client is required for Qdrant. Install with: pip install qdrant-client"
                )
            
            self.qdrant_client = QdrantClient(
                url=qdrant_url or "http://localhost:6333",
                api_key=qdrant_api_key,
            )
            self._ensure_collection()
        else:
            # Use in-memory storage
            self.chunks: List[Dict[str, Any]] = []
            self.embeddings: List[np.ndarray] = []
    
    def _ensure_collection(self):
        """Ensure Qdrant collection exists"""
        try:
            collections = self.qdrant_client.get_collections()
            collection_names = [c.name for c in collections.collections]
            
            if self.collection_name not in collection_names:
                self.qdrant_client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.embedding_dim,
                        distance=Distance.COSINE,
                    ),
                )
        except Exception as e:
            print(f"Warning: Could not connect to Qdrant: {e}")
            print("Falling back to in-memory storage")
            self.use_qdrant = False
    
    def _chunk_content(
        self,
        content: str,
        chunk_size: int = 300,
        overlap: int = 50,
    ) -> List[str]:
        """Split content into chunks"""
        # Simple sentence-based chunking
        sentences = content.split(". ")
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            if current_length + sentence_length > chunk_size and current_chunk:
                chunks.append(". ".join(current_chunk) + ".")
                # Start new chunk with overlap
                overlap_sentences = current_chunk[-overlap//20:] if len(current_chunk) > overlap//20 else current_chunk
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        if current_chunk:
            chunks.append(". ".join(current_chunk) + ".")
        
        return chunks
    
    def add_content(
        self,
        content: str,
        source: str = "unknown",
        mood: Optional[str] = None,
        intensity: Optional[str] = None,
        motifs: Optional[List[str]] = None,
        rhyme_density: int = 0,
        explicit: bool = True,
        era: Optional[str] = None,
    ):
        """
        Add content to the RAG system.
        
        Args:
            content: Text content to add
            source: Source type (lyrics, lore, notes, analysis)
            mood: Mood tag (introspective, confrontational, calm, ominous)
            intensity: Intensity level (low, medium, high)
            motifs: List of motifs present
            rhyme_density: Rhyme density (0-3)
            explicit: Whether content is explicit
            era: Era tag (early, current, experimental)
        """
        chunks = self._chunk_content(content)
        motifs = motifs or []
        
        for chunk_text in chunks:
            # Create metadata
            chunk_id = hashlib.md5(chunk_text.encode()).hexdigest()
            metadata = {
                "source": source,
                "mood": mood,
                "intensity": intensity,
                "motifs": motifs,
                "rhyme_density": rhyme_density,
                "explicit": explicit,
                "era": era,
                "content": chunk_text,
            }
            
            # Generate embedding
            embedding = self.embedding_model.encode(chunk_text).tolist()
            
            if self.use_qdrant:
                try:
                    self.qdrant_client.upsert(
                        collection_name=self.collection_name,
                        points=[
                            PointStruct(
                                id=chunk_id,
                                vector=embedding,
                                payload=metadata,
                            )
                        ],
                    )
                except Exception as e:
                    print(f"Warning: Failed to add to Qdrant: {e}")
            else:
                self.chunks.append(metadata)
                self.embeddings.append(np.array(embedding))
    
    def retrieve(
        self,
        query: str,
        mode: str = "chat",
        max_chunks: int = 5,
        motifs: Optional[List[str]] = None,
        intensity: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: Search query
            mode: Operational mode (chat, coach, collab)
            max_chunks: Maximum number of chunks to return
            motifs: Optional motifs to filter by
            intensity: Optional intensity filter
        
        Returns:
            List of chunk dictionaries with content and metadata
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query)
        
        if self.use_qdrant:
            try:
                # Build filter
                filter_conditions = []
                
                # Filter by explicit flag if needed
                # (could add more filters here)
                
                filter_obj = Filter(must=filter_conditions) if filter_conditions else None
                
                # Search
                results = self.qdrant_client.search(
                    collection_name=self.collection_name,
                    query_vector=query_embedding.tolist(),
                    limit=max_chunks,
                    query_filter=filter_obj,
                )
                
                chunks = []
                for result in results:
                    payload = result.payload
                    chunks.append({
                        "content": payload.get("content", ""),
                        "metadata": {k: v for k, v in payload.items() if k != "content"},
                        "score": result.score,
                    })
                
                return chunks
            
            except Exception as e:
                print(f"Warning: Qdrant retrieval failed: {e}")
                return []
        
        else:
            # In-memory search
            if not self.embeddings:
                return []
            
            # Compute similarities
            similarities = []
            query_emb = np.array(query_embedding)
            
            for i, emb in enumerate(self.embeddings):
                # Cosine similarity
                similarity = np.dot(query_emb, emb) / (
                    np.linalg.norm(query_emb) * np.linalg.norm(emb)
                )
                
                # Apply filters
                chunk = self.chunks[i]
                if intensity and chunk.get("intensity") != intensity:
                    continue
                if motifs and not any(m in chunk.get("motifs", []) for m in motifs):
                    continue
                
                similarities.append((similarity, i))
            
            # Sort by similarity
            similarities.sort(reverse=True, key=lambda x: x[0])
            
            # Return top chunks
            results = []
            for similarity, idx in similarities[:max_chunks]:
                chunk = self.chunks[idx].copy()
                results.append({
                    "content": chunk.pop("content", ""),
                    "metadata": chunk,
                    "score": float(similarity),
                })
            
            return results
    
    def load_from_directory(self, directory: Path):
        """Load content from a directory of text files"""
        if not directory.exists():
            return
        
        for file_path in directory.glob("*.txt"):
            # Try to infer metadata from filename or directory structure
            source = file_path.stem
            content = file_path.read_text(encoding="utf-8")
            
            self.add_content(
                content=content,
                source=source,
            )
    
    def export_chunks(self, output_path: Path):
        """Export all chunks to JSON for backup"""
        if self.use_qdrant:
            # Would need to scroll through Qdrant
            print("Export from Qdrant not yet implemented")
            return
        
        data = {
            "chunks": [
                {
                    **chunk,
                    "embedding": emb.tolist() if isinstance(emb, np.ndarray) else emb,
                }
                for chunk, emb in zip(self.chunks, self.embeddings)
            ]
        }
        
        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

