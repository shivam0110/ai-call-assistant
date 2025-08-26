"""
In-Memory Vector Database
Stores document embeddings and performs similarity search
"""
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.metrics.pairwise import cosine_similarity
import json

class InMemoryVectorDB:
    def __init__(self):
        """Initialize empty vector database"""
        self.documents: List[Dict[str, Any]] = []
        self.embeddings: List[np.ndarray] = []
        self.embedding_matrix: np.ndarray = None
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents with embeddings to the database"""
        for doc in documents:
            self.documents.append({
                'id': doc['id'],
                'text': doc['text'],
                'source_url': doc['source_url'],
                'chunk_index': doc['chunk_index']
            })
            self.embeddings.append(doc['embedding'])
        
        # Rebuild embedding matrix for efficient search
        self._rebuild_embedding_matrix()
    
    def _rebuild_embedding_matrix(self):
        """Rebuild the embedding matrix for vectorized operations"""
        if self.embeddings:
            self.embedding_matrix = np.vstack(self.embeddings)
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for most similar documents using cosine similarity"""
        if not self.embeddings:
            return []
        
        # Calculate cosine similarity
        query_embedding = query_embedding.reshape(1, -1)
        similarities = cosine_similarity(query_embedding, self.embedding_matrix)[0]
        
        # Get top-k most similar documents
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            doc = self.documents[idx].copy()
            doc['similarity_score'] = float(similarities[idx])
            results.append(doc)
        
        return results
    
    def get_document_count(self) -> int:
        """Get total number of documents in the database"""
        return len(self.documents)
    
    def get_sources(self) -> List[str]:
        """Get list of unique source URLs"""
        sources = set(doc['source_url'] for doc in self.documents)
        return list(sources)
    
    def delete_by_source(self, source_url: str):
        """Remove all documents from a specific source"""
        indices_to_remove = []
        for i, doc in enumerate(self.documents):
            if doc['source_url'] == source_url:
                indices_to_remove.append(i)
        
        # Remove in reverse order to maintain indices
        for idx in reversed(indices_to_remove):
            del self.documents[idx]
            del self.embeddings[idx]
        
        # Rebuild embedding matrix
        self._rebuild_embedding_matrix()
    
    def clear(self):
        """Clear all documents from the database"""
        self.documents.clear()
        self.embeddings.clear()
        self.embedding_matrix = None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        return {
            'total_documents': len(self.documents),
            'unique_sources': len(self.get_sources()),
            'embedding_dimension': len(self.embeddings[0]) if self.embeddings else 0
        } 