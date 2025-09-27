import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import logging
from models.repository import PaperRepository
from models.paper import ResearchPaper
from services.embedding_service import EmbeddingService

class VectorProcessor:
    """Advanced vector processing and similarity search"""
    
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
        self.paper_repo = PaperRepository()
        self.tfidf_vectorizer = None
        self.paper_vectors = None
        self.paper_ids = None
    
    def initialize_vector_index(self, max_papers: int = 10000) -> bool:
        """
        Initialize vector index for fast similarity search
        
        Args:
            max_papers: Maximum number of papers to index
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logging.info("Initializing vector index...")
            
            # Get papers with embeddings
            papers = self.paper_repo.get_papers_with_embeddings(max_papers)
            
            if not papers:
                logging.warning("No papers with embeddings found")
                return False
            
            # Extract embeddings and paper IDs
            embeddings = []
            paper_ids = []
            
            for paper in papers:
                if paper.embedding:
                    embeddings.append(paper.embedding)
                    paper_ids.append(str(paper._id))
            
            if not embeddings:
                logging.warning("No valid embeddings found")
                return False
            
            # Store in memory for fast access
            self.paper_vectors = np.array(embeddings)
            self.paper_ids = paper_ids
            
            logging.info(f"Vector index initialized with {len(embeddings)} papers")
            return True
            
        except Exception as e:
            logging.error(f"Error initializing vector index: {e}")
            return False
    
    def semantic_search(self, 
                       query: str,
                       top_k: int = 20,
                       similarity_threshold: float = 0.1,
                       rerank: bool = True) -> List[Tuple[ResearchPaper, float]]:
        """
        Perform semantic search using embeddings
        
        Args:
            query: Search query text
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score
            rerank: Whether to apply reranking using additional features
            
        Returns:
            List of (paper, similarity_score) tuples
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_text_embedding(query)
            
            if not query_embedding:
                logging.error("Failed to generate query embedding")
                return []
            
            # Initialize vector index if not already done
            if self.paper_vectors is None:
                if not self.initialize_vector_index():
                    return []
            
            # Calculate similarities
            query_vector = np.array(query_embedding).reshape(1, -1)
            similarities = cosine_similarity(query_vector, self.paper_vectors)[0]
            
            # Get top similar papers
            top_indices = np.argsort(similarities)[::-1][:top_k * 2]  # Get more for reranking
            
            # Retrieve papers and filter by threshold
            results = []
            for idx in top_indices:
                similarity_score = similarities[idx]
                if similarity_score >= similarity_threshold:
                    paper_id = self.paper_ids[idx]
                    paper = self.paper_repo.get_paper_by_id(paper_id)
                    if paper:
                        results.append((paper, float(similarity_score)))
            
            # Apply reranking if requested
            if rerank and len(results) > 1:
                results = self._rerank_results(query, results)
            
            return results[:top_k]
            
        except Exception as e:
            logging.error(f"Error in semantic search: {e}")
            return []
    
    def _rerank_results(self, 
                       query: str, 
                       initial_results: List[Tuple[ResearchPaper, float]]) -> List[Tuple[ResearchPaper, float]]:
        """
        Rerank search results using additional features
        
        Args:
            query: Original search query
            initial_results: Initial search results
            
        Returns:
            Reranked results
        """
        try:
            # Extract features for reranking
            reranked_results = []
            
            for paper, similarity_score in initial_results:
                # Calculate additional features
                title_match_score = self._calculate_text_overlap(query.lower(), paper.title.lower())
                abstract_match_score = self._calculate_text_overlap(query.lower(), paper.abstract.lower())
                
                # Publication recency score (more recent papers get slight boost)
                recency_score = self._calculate_recency_score(paper.publication_date)
                
                # Category relevance score
                category_score = self._calculate_category_relevance(query, paper.categories)
                
                # Combine scores with weights
                final_score = (
                    similarity_score * 0.6 +           # Semantic similarity (primary)
                    title_match_score * 0.2 +          # Title relevance
                    abstract_match_score * 0.1 +       # Abstract relevance
                    recency_score * 0.05 +             # Recency bonus
                    category_score * 0.05              # Category relevance
                )
                
                reranked_results.append((paper, final_score))
            
            # Sort by final score
            reranked_results.sort(key=lambda x: x[1], reverse=True)
            
            logging.debug(f"Reranked {len(reranked_results)} results")
            return reranked_results
            
        except Exception as e:
            logging.error(f"Error in reranking: {e}")
            return initial_results
    
    def _calculate_text_overlap(self, query: str, text: str) -> float:
        """Calculate text overlap score between query and text"""
        query_words = set(query.split())
        text_words = set(text.split())
        
        if not query_words:
            return 0.0
        
        intersection = query_words.intersection(text_words)
        return len(intersection) / len(query_words)
    
    def _calculate_recency_score(self, publication_date) -> float:
        """Calculate recency score based on publication date"""
        from datetime import datetime, timedelta
        
        try:
            current_date = datetime.now()
            days_old = (current_date - publication_date).days
            
            # Papers less than 1 year old get full score
            if days_old <= 365:
                return 1.0
            # Papers 1-3 years old get reduced score
            elif days_old <= 1095:  # 3 years
                return 0.8
            # Papers 3-5 years old get further reduced score
            elif days_old <= 1825:  # 5 years
                return 0.6
            # Older papers get minimal score
            else:
                return 0.4
                
        except:
            return 0.5  # Default score if date calculation fails
    
    def _calculate_category_relevance(self, query: str, categories: List[str]) -> float:
        """Calculate category relevance score"""
        if not categories:
            return 0.0
        
        query_lower = query.lower()
        relevant_categories = 0
        
        # Check if query terms match category names
        for category in categories:
            category_lower = category.lower()
            # Simple keyword matching for category relevance
            if any(word in category_lower for word in query_lower.split()):
                relevant_categories += 1
        
        return min(relevant_categories / len(categories), 1.0)
    
    def hybrid_search(self, 
                     query: str,
                     top_k: int = 20,
                     semantic_weight: float = 0.7,
                     keyword_weight: float = 0.3) -> List[Tuple[ResearchPaper, float]]:
        """
        Perform hybrid search combining semantic and keyword-based approaches
        
        Args:
            query: Search query
            top_k: Number of results to return
            semantic_weight: Weight for semantic similarity
            keyword_weight: Weight for keyword matching
            
        Returns:
            Combined search results
        """
        try:
            # Perform semantic search
            semantic_results = self.semantic_search(query, top_k * 2, similarity_threshold=0.05)
            
            # Perform keyword search
            keyword_results = self.paper_repo.search_papers_text(query, top_k * 2)
            
            # Combine and score results
            combined_scores = {}
            
            # Process semantic results
            for paper, score in semantic_results:
                paper_id = str(paper._id)
                combined_scores[paper_id] = {
                    'paper': paper,
                    'semantic_score': score,
                    'keyword_score': 0.0
                }
            
            # Process keyword results and add keyword scores
            for paper in keyword_results:
                paper_id = str(paper._id)
                keyword_score = self._calculate_keyword_score(query, paper)
                
                if paper_id in combined_scores:
                    combined_scores[paper_id]['keyword_score'] = keyword_score
                else:
                    combined_scores[paper_id] = {
                        'paper': paper,
                        'semantic_score': 0.0,
                        'keyword_score': keyword_score
                    }
            
            # Calculate final combined scores
            final_results = []
            for paper_id, scores in combined_scores.items():
                final_score = (
                    scores['semantic_score'] * semantic_weight +
                    scores['keyword_score'] * keyword_weight
                )
                final_results.append((scores['paper'], final_score))
            
            # Sort by final score and return top results
            final_results.sort(key=lambda x: x[1], reverse=True)
            
            logging.info(f"Hybrid search returned {len(final_results[:top_k])} results")
            return final_results[:top_k]
            
        except Exception as e:
            logging.error(f"Error in hybrid search: {e}")
            return []
    
    def _calculate_keyword_score(self, query: str, paper: ResearchPaper) -> float:
        """Calculate keyword matching score for a paper"""
        # Combine paper text
        paper_text = f"{paper.title} {paper.abstract}".lower()
        query_lower = query.lower()
        
        # Simple TF-IDF-like scoring
        query_words = set(query_lower.split())
        paper_words = paper_text.split()
        
        score = 0.0
        for word in query_words:
            if word in paper_text:
                # Count occurrences and apply log scaling
                count = paper_text.count(word)
                score += np.log1p(count)
        
        # Normalize by query length
        return score / len(query_words) if query_words else 0.0
    
    def find_diverse_papers(self, 
                           query: str,
                           top_k: int = 20,
                           diversity_factor: float = 0.5) -> List[Tuple[ResearchPaper, float]]:
        """
        Find diverse papers to avoid returning too many similar results
        
        Args:
            query: Search query
            top_k: Number of results to return
            diversity_factor: Trade-off between relevance and diversity (0-1)
            
        Returns:
            Diverse set of relevant papers
        """
        try:
            # Get initial results (more than needed)
            initial_results = self.semantic_search(query, top_k * 3, similarity_threshold=0.05)
            
            if not initial_results:
                return []
            
            # Implement maximal marginal relevance (MMR) for diversity
            selected_papers = []
            remaining_papers = initial_results.copy()
            
            # Always select the top result first
            if remaining_papers:
                selected_papers.append(remaining_papers.pop(0))
            
            # Select remaining papers based on MMR
            while len(selected_papers) < top_k and remaining_papers:
                best_paper = None
                best_score = -1
                best_idx = -1
                
                for idx, (paper, relevance_score) in enumerate(remaining_papers):
                    # Calculate maximum similarity to already selected papers
                    max_similarity = 0.0
                    if selected_papers:
                        paper_embedding = paper.embedding
                        if paper_embedding:
                            for selected_paper, _ in selected_papers:
                                if selected_paper.embedding:
                                    sim = cosine_similarity(
                                        [paper_embedding], 
                                        [selected_paper.embedding]
                                    )[0][0]
                                    max_similarity = max(max_similarity, sim)
                    
                    # MMR score: balance relevance and diversity
                    mmr_score = (
                        diversity_factor * relevance_score - 
                        (1 - diversity_factor) * max_similarity
                    )
                    
                    if mmr_score > best_score:
                        best_score = mmr_score
                        best_paper = (paper, relevance_score)
                        best_idx = idx
                
                if best_paper:
                    selected_papers.append(best_paper)
                    remaining_papers.pop(best_idx)
                else:
                    break
            
            logging.info(f"Selected {len(selected_papers)} diverse papers")
            return selected_papers
            
        except Exception as e:
            logging.error(f"Error in diverse paper selection: {e}")
            return initial_results[:top_k] if 'initial_results' in locals() else []
    
    def get_vector_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector index"""
        if self.paper_vectors is None:
            return {"status": "not_initialized"}
        
        return {
            "status": "initialized",
            "total_papers": len(self.paper_ids),
            "embedding_dimension": self.paper_vectors.shape[1],
            "memory_usage_mb": self.paper_vectors.nbytes / (1024 * 1024)
        }