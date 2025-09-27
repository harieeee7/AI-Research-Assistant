import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
import os
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from models.repository import PaperRepository
from models.paper import ResearchPaper
import pickle
import time

# Try to import sentence_transformers, fallback to TF-IDF if not available
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    logging.warning("sentence-transformers not available, using TF-IDF as fallback")
    SENTENCE_TRANSFORMERS_AVAILABLE = False

class EmbeddingService:
    """Service for generating and managing paper embeddings"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the embedding service
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model_name = model_name
        self.model = None
        self.tfidf_vectorizer = None
        self.use_sentence_transformers = SENTENCE_TRANSFORMERS_AVAILABLE
        self.paper_repo = PaperRepository()
        self.cache_dir = "data/embeddings_cache"
        self._ensure_cache_dir()
        
        if not self.use_sentence_transformers:
            logging.info("Using TF-IDF vectorizer as embedding fallback")
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2),
                lowercase=True
            )
    
    def _ensure_cache_dir(self):
        """Ensure cache directory exists"""
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _load_model(self):
        """Lazy load the embedding model"""
        if self.use_sentence_transformers and self.model is None:
            logging.info(f"Loading embedding model: {self.model_name}")
            try:
                self.model = SentenceTransformer(self.model_name)
                logging.info("Embedding model loaded successfully")
            except Exception as e:
                logging.error(f"Error loading embedding model: {e}")
                logging.warning("Falling back to TF-IDF vectorizer")
                self.use_sentence_transformers = False
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=5000,
                    stop_words='english',
                    ngram_range=(1, 2),
                    lowercase=True
                )
    
    def generate_text_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text to embed
            
        Returns:
            List of embedding values
        """
        self._load_model()
        
        try:
            # Clean and prepare text
            cleaned_text = self._clean_text(text)
            
            if self.use_sentence_transformers and self.model:
                # Use sentence transformers
                embedding = self.model.encode([cleaned_text])
                return embedding[0].tolist()
            else:
                # Use TF-IDF as fallback
                if not hasattr(self.tfidf_vectorizer, 'vocabulary_'):
                    # Need to fit the vectorizer on some sample data first
                    sample_texts = self._get_sample_texts()
                    if sample_texts:
                        self.tfidf_vectorizer.fit(sample_texts)
                    else:
                        # Fallback to fitting on the current text
                        self.tfidf_vectorizer.fit([cleaned_text])
                
                embedding = self.tfidf_vectorizer.transform([cleaned_text])
                return embedding.toarray()[0].tolist()
            
        except Exception as e:
            logging.error(f"Error generating embedding: {e}")
            return []
    
    def generate_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        self._load_model()
        
        try:
            # Clean texts
            cleaned_texts = [self._clean_text(text) for text in texts]
            
            if self.use_sentence_transformers and self.model:
                # Generate embeddings in batch (more efficient)
                embeddings = self.model.encode(cleaned_texts, batch_size=32, show_progress_bar=True)
                return [emb.tolist() for emb in embeddings]
            else:
                # Use TF-IDF
                if not hasattr(self.tfidf_vectorizer, 'vocabulary_'):
                    self.tfidf_vectorizer.fit(cleaned_texts)
                
                embeddings = self.tfidf_vectorizer.transform(cleaned_texts)
                return embeddings.toarray().tolist()
            
        except Exception as e:
            logging.error(f"Error generating batch embeddings: {e}")
            return []
    
    def _get_sample_texts(self) -> List[str]:
        """Get sample texts from database for TF-IDF fitting"""
        try:
            papers = self.paper_repo.get_papers(limit=100)
            sample_texts = []
            for paper in papers:
                if paper.abstract:
                    sample_texts.append(paper.title + " " + paper.abstract)
                else:
                    sample_texts.append(paper.title)
            return sample_texts
        except Exception as e:
            logging.error(f"Error getting sample texts: {e}")
            return []
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text for embedding"""
        if not text:
            return ""
        
        # Remove excessive whitespace and newlines
        cleaned = ' '.join(text.split())
        
        # Truncate if too long (sentence transformers have token limits)
        max_length = 512  # Conservative limit
        if len(cleaned.split()) > max_length:
            cleaned = ' '.join(cleaned.split()[:max_length])
        
        return cleaned
    
    def generate_paper_embedding(self, paper: ResearchPaper, 
                                embedding_type: str = 'combined') -> List[float]:
        """
        Generate embedding for a research paper
        
        Args:
            paper: ResearchPaper object
            embedding_type: 'title', 'abstract', 'combined', or 'full'
            
        Returns:
            Embedding vector
        """
        if embedding_type == 'title':
            text = paper.title
        elif embedding_type == 'abstract':
            text = paper.abstract
        elif embedding_type == 'full':
            # Combine all available text
            parts = [paper.title, paper.abstract]
            if paper.full_text:
                parts.append(paper.full_text[:5000])  # Limit full text
            text = ' '.join(filter(None, parts))
        else:  # combined (default)
            # Combine title and abstract with title weighted more
            text = f"{paper.title} {paper.title} {paper.abstract}"
        
        return self.generate_text_embedding(text)
    
    def update_paper_embeddings(self, 
                               limit: int = 1000,
                               batch_size: int = 32,
                               embedding_type: str = 'combined') -> int:
        """
        Update embeddings for papers in the database
        
        Args:
            limit: Maximum number of papers to process
            batch_size: Number of papers to process in each batch
            embedding_type: Type of embedding to generate
            
        Returns:
            Number of papers updated
        """
        logging.info(f"Starting batch embedding update for {limit} papers")
        
        # Get papers without embeddings
        papers = self.paper_repo.get_papers_with_embeddings(0)  # Get all papers
        
        # Filter papers that need embedding updates
        papers_to_update = []
        for paper in papers[:limit]:
            if not paper.embedding:
                papers_to_update.append(paper)
        
        if not papers_to_update:
            logging.info("No papers need embedding updates")
            return 0
        
        logging.info(f"Found {len(papers_to_update)} papers needing embeddings")
        
        updated_count = 0
        
        # Process in batches
        for i in range(0, len(papers_to_update), batch_size):
            batch_papers = papers_to_update[i:i + batch_size]
            
            # Prepare texts for batch embedding
            texts = []
            for paper in batch_papers:
                if embedding_type == 'title':
                    text = paper.title
                elif embedding_type == 'abstract':
                    text = paper.abstract
                elif embedding_type == 'full':
                    parts = [paper.title, paper.abstract]
                    if paper.full_text:
                        parts.append(paper.full_text[:5000])
                    text = ' '.join(filter(None, parts))
                else:  # combined
                    text = f"{paper.title} {paper.title} {paper.abstract}"
                
                texts.append(text)
            
            # Generate embeddings for batch
            try:
                embeddings = self.generate_batch_embeddings(texts)
                
                # Update each paper in the database
                for paper, embedding in zip(batch_papers, embeddings):
                    if embedding:  # Only update if embedding generation succeeded
                        success = self.paper_repo.update_paper_embedding(
                            str(paper._id), embedding
                        )
                        if success:
                            updated_count += 1
                
                logging.info(f"Updated embeddings for batch {i//batch_size + 1}/{(len(papers_to_update) + batch_size - 1)//batch_size}")
                
                # Small delay between batches to avoid overwhelming the system
                time.sleep(0.1)
                
            except Exception as e:
                logging.error(f"Error processing batch {i//batch_size + 1}: {e}")
                continue
        
        logging.info(f"Completed embedding updates. Total updated: {updated_count}")
        return updated_count
    
    def find_similar_papers(self, 
                           query_embedding: List[float],
                           top_k: int = 10,
                           threshold: float = 0.1) -> List[Tuple[ResearchPaper, float]]:
        """
        Find papers similar to a query embedding
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            threshold: Minimum similarity threshold
            
        Returns:
            List of (paper, similarity_score) tuples
        """
        # Get papers with embeddings
        papers = self.paper_repo.get_papers_with_embeddings(10000)  # Adjust limit as needed
        
        if not papers:
            logging.warning("No papers with embeddings found")
            return []
        
        # Prepare embeddings matrix
        embeddings_matrix = []
        valid_papers = []
        
        for paper in papers:
            if paper.embedding and len(paper.embedding) == len(query_embedding):
                embeddings_matrix.append(paper.embedding)
                valid_papers.append(paper)
        
        if not embeddings_matrix:
            logging.warning("No valid embeddings found for similarity search")
            return []
        
        # Calculate similarities
        query_array = np.array(query_embedding).reshape(1, -1)
        embeddings_array = np.array(embeddings_matrix)
        
        similarities = cosine_similarity(query_array, embeddings_array)[0]
        
        # Get top similar papers
        similar_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in similar_indices:
            similarity_score = similarities[idx]
            if similarity_score >= threshold:
                results.append((valid_papers[idx], float(similarity_score)))
        
        logging.info(f"Found {len(results)} similar papers above threshold {threshold}")
        return results
    
    def save_embeddings_cache(self, papers_embeddings: Dict[str, List[float]], 
                             cache_name: str = "default"):
        """Save embeddings to cache file"""
        cache_file = os.path.join(self.cache_dir, f"{cache_name}_embeddings.pkl")
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(papers_embeddings, f)
            logging.info(f"Saved embeddings cache to {cache_file}")
        except Exception as e:
            logging.error(f"Error saving embeddings cache: {e}")
    
    def load_embeddings_cache(self, cache_name: str = "default") -> Dict[str, List[float]]:
        """Load embeddings from cache file"""
        cache_file = os.path.join(self.cache_dir, f"{cache_name}_embeddings.pkl")
        
        try:
            with open(cache_file, 'rb') as f:
                embeddings = pickle.load(f)
            logging.info(f"Loaded embeddings cache from {cache_file}")
            return embeddings
        except FileNotFoundError:
            logging.info(f"No cache file found at {cache_file}")
            return {}
        except Exception as e:
            logging.error(f"Error loading embeddings cache: {e}")
            return {}
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current embedding model"""
        self._load_model()
        
        return {
            'model_name': self.model_name,
            'max_seq_length': getattr(self.model, 'max_seq_length', 'Unknown'),
            'embedding_dimension': self.model.get_sentence_embedding_dimension(),
            'device': str(self.model.device) if hasattr(self.model, 'device') else 'CPU'
        }
    
    def benchmark_model(self, sample_texts: List[str]) -> Dict[str, float]:
        """Benchmark the embedding model performance"""
        self._load_model()
        
        if not sample_texts:
            sample_texts = [
                "Machine learning algorithms for natural language processing",
                "Deep neural networks in computer vision applications",
                "Reinforcement learning for autonomous systems"
            ]
        
        start_time = time.time()
        embeddings = self.generate_batch_embeddings(sample_texts)
        end_time = time.time()
        
        processing_time = end_time - start_time
        texts_per_second = len(sample_texts) / processing_time if processing_time > 0 else 0
        
        return {
            'total_texts': len(sample_texts),
            'processing_time_seconds': processing_time,
            'texts_per_second': texts_per_second,
            'embedding_dimension': len(embeddings[0]) if embeddings and embeddings[0] else 0
        }