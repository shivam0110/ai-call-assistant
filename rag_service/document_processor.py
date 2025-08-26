"""
Document Processing for RAG System
Handles URL fetching, text chunking, and embedding generation
"""
import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import numpy as np
import hashlib

class DocumentProcessor:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """Initialize with sentence transformer model for embeddings"""
        self.model = SentenceTransformer(model_name)
        self.chunk_size = 500
        self.chunk_overlap = 50
    
    def fetch_document(self, url: str) -> str:
        """Fetch and extract text content from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except Exception as e:
            raise Exception(f"Failed to fetch document from {url}: {str(e)}")
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks for better context retention"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            if len(chunk_text.strip()) > 50:  # Skip very small chunks
                chunks.append(chunk_text.strip())
        
        return chunks
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for list of text chunks"""
        embeddings = self.model.encode(texts)
        return embeddings
    
    def process_document(self, url: str) -> List[Dict[str, Any]]:
        """Complete pipeline: fetch -> chunk -> embed"""
        # Fetch document
        text = self.fetch_document(url)
        
        # Generate document ID
        doc_id = hashlib.md5(url.encode()).hexdigest()[:8]
        
        # Chunk text
        chunks = self.chunk_text(text)
        
        # Generate embeddings
        embeddings = self.generate_embeddings(chunks)
        
        # Create document chunks with metadata
        processed_chunks = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            processed_chunks.append({
                'id': f"{doc_id}_{i}",
                'text': chunk,
                'embedding': embedding,
                'source_url': url,
                'chunk_index': i
            })
        
        return processed_chunks
    
    def generate_query_embedding(self, query: str) -> np.ndarray:
        """Generate embedding for search query"""
        return self.model.encode([query])[0] 