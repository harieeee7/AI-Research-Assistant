from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import logging
import os
from typing import Dict, Any, List
import uuid

# Import our services and models
from config.database import db_config
from services.ingestion_manager import DataIngestionManager
from services.embedding_service import EmbeddingService
from services.vector_processor import VectorProcessor
from services.research_analyzer import ResearchGapAnalyzer
from models.repository import PaperRepository, QueryRepository, ResearchGapRepository
from models.paper import SearchQuery

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize services
paper_repo = None
query_repo = None
gap_repo = None
ingestion_manager = None
embedding_service = None
vector_processor = None
research_analyzer = None

try:
    # Database connection
    db_config.connect()
    db_config.create_indexes()
    
    # Initialize services
    paper_repo = PaperRepository()
    query_repo = QueryRepository()
    gap_repo = ResearchGapRepository()
    
    ingestion_manager = DataIngestionManager()
    embedding_service = EmbeddingService()
    vector_processor = VectorProcessor(embedding_service)
    research_analyzer = ResearchGapAnalyzer()
    
    logging.info("All services initialized successfully")
    
except Exception as e:
    logging.error(f"Error initializing services: {e}")
    # Initialize minimal services for basic functionality
    if embedding_service is None:
        embedding_service = EmbeddingService()
    if vector_processor is None:
        try:
            vector_processor = VectorProcessor(embedding_service)
        except Exception as ve:
            logging.warning(f"Could not initialize vector processor: {ve}")
            vector_processor = None

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        paper_count = paper_repo.count_papers()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database_connected': True,
            'total_papers': paper_count,
            'services': {
                'embedding_service': embedding_service is not None,
                'vector_processor': vector_processor is not None,
                'research_analyzer': research_analyzer is not None
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Search endpoints
@app.route('/api/search', methods=['POST'])
def search_papers():
    """Search for papers using semantic and hybrid search"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query parameter is required'}), 400
        
        query_text = data['query']
        max_results = data.get('max_results', 20)
        search_type = data.get('search_type', 'hybrid')  # 'semantic', 'keyword', 'hybrid'
        
        # Create search query record
        search_query = SearchQuery(
            query_text=query_text,
            max_results=max_results
        )
        
        query_id = query_repo.save_query(search_query)
        
        # Perform search based on type
        start_time = datetime.utcnow()
        
        if search_type == 'semantic':
            results = vector_processor.semantic_search(query_text, max_results)
        elif search_type == 'keyword':
            papers = paper_repo.search_papers_text(query_text, max_results)
            results = [(paper, 1.0) for paper in papers]  # Default score for keyword search
        else:  # hybrid
            results = vector_processor.hybrid_search(query_text, max_results)
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Format results
        formatted_results = []
        for paper, score in results:
            paper_dict = {
                'id': str(paper._id),
                'title': paper.title,
                'authors': paper.authors,
                'abstract': paper.abstract,
                'publication_date': paper.publication_date.isoformat(),
                'source': paper.source,
                'doi': paper.doi,
                'categories': paper.categories,
                'keywords': paper.keywords,
                'journal': paper.journal,
                'similarity_score': float(score)
            }
            formatted_results.append(paper_dict)
        
        return jsonify({
            'query_id': query_id,
            'query': query_text,
            'search_type': search_type,
            'results': formatted_results,
            'total_results': len(formatted_results),
            'processing_time_seconds': processing_time,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error in search: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/search/diverse', methods=['POST'])
def search_diverse_papers():
    """Search for diverse papers to avoid similar results"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query parameter is required'}), 400
        
        query_text = data['query']
        max_results = data.get('max_results', 20)
        diversity_factor = data.get('diversity_factor', 0.5)
        
        start_time = datetime.utcnow()
        
        # Perform diverse search
        results = vector_processor.find_diverse_papers(
            query_text, 
            max_results, 
            diversity_factor
        )
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds()
        
        # Format results
        formatted_results = []
        for paper, score in results:
            paper_dict = {
                'id': str(paper._id),
                'title': paper.title,
                'authors': paper.authors,
                'abstract': paper.abstract,
                'publication_date': paper.publication_date.isoformat(),
                'source': paper.source,
                'similarity_score': float(score)
            }
            formatted_results.append(paper_dict)
        
        return jsonify({
            'query': query_text,
            'results': formatted_results,
            'total_results': len(formatted_results),
            'diversity_factor': diversity_factor,
            'processing_time_seconds': processing_time
        })
        
    except Exception as e:
        logging.error(f"Error in diverse search: {e}")
        return jsonify({'error': str(e)}), 500

# Research analysis endpoints
@app.route('/api/analyze/gaps', methods=['POST'])
def analyze_research_gaps():
    """Analyze papers to identify research gaps"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query parameter is required'}), 400
        
        query_text = data['query']
        max_papers = data.get('max_papers', 50)
        
        # First, search for relevant papers
        results = vector_processor.semantic_search(query_text, max_papers)
        papers = [paper for paper, _ in results]
        
        if not papers:
            return jsonify({
                'error': 'No papers found for the given query',
                'query': query_text
            }), 404
        
        # Generate unique query ID for this analysis
        query_id = str(uuid.uuid4())
        
        # Analyze research gaps
        start_time = datetime.utcnow()
        research_gaps = research_analyzer.analyze_research_gaps(papers, query_text, query_id)
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # Format gaps
        formatted_gaps = []
        for gap in research_gaps:
            gap_dict = {
                'id': str(gap._id),
                'description': gap.gap_description,
                'confidence_score': gap.confidence_score,
                'suggested_directions': gap.suggested_directions,
                'supporting_papers_count': len(gap.supporting_papers)
            }
            formatted_gaps.append(gap_dict)
        
        return jsonify({
            'query_id': query_id,
            'query': query_text,
            'research_gaps': formatted_gaps,
            'total_gaps': len(formatted_gaps),
            'papers_analyzed': len(papers),
            'processing_time_seconds': processing_time,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error in gap analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/summary', methods=['POST'])
def analyze_paper_summary():
    """Generate summary of research papers"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query parameter is required'}), 400
        
        query_text = data['query']
        max_papers = data.get('max_papers', 20)
        
        # Search for relevant papers
        results = vector_processor.semantic_search(query_text, max_papers)
        papers = [paper for paper, _ in results]
        
        if not papers:
            return jsonify({
                'error': 'No papers found for the given query',
                'query': query_text
            }), 404
        
        # Generate summary
        start_time = datetime.utcnow()
        summary = research_analyzer.summarize_papers(papers, max_papers)
        insights = research_analyzer.extract_key_insights(papers)
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        return jsonify({
            'query': query_text,
            'summary': summary,
            'insights': insights,
            'papers_analyzed': len(papers),
            'processing_time_seconds': processing_time,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error generating summary: {e}")
        return jsonify({'error': str(e)}), 500

# Data ingestion endpoints
@app.route('/api/ingest/status', methods=['GET'])
def get_ingestion_status():
    """Get current status of data ingestion"""
    try:
        summary = ingestion_manager.get_ingestion_summary()
        return jsonify(summary)
        
    except Exception as e:
        logging.error(f"Error getting ingestion status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/ingest/papers', methods=['POST'])
def ingest_papers():
    """Trigger paper ingestion for specific domains"""
    try:
        data = request.get_json()
        
        if not data or 'domains' not in data:
            return jsonify({'error': 'Domains parameter is required'}), 400
        
        domains = data['domains']
        max_papers_per_domain = data.get('max_papers_per_domain', 100)
        days_back = data.get('days_back', 30)
        
        if not isinstance(domains, list):
            return jsonify({'error': 'Domains must be a list'}), 400
        
        # Start ingestion process
        start_time = datetime.utcnow()
        stats = ingestion_manager.ingest_from_all_sources(
            domains, 
            max_papers_per_domain, 
            days_back
        )
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        return jsonify({
            'status': 'completed',
            'ingestion_stats': stats,
            'processing_time_seconds': processing_time,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error in paper ingestion: {e}")
        return jsonify({'error': str(e)}), 500

# Embedding endpoints
@app.route('/api/embeddings/update', methods=['POST'])
def update_embeddings():
    """Update embeddings for papers in the database"""
    try:
        data = request.get_json()
        
        limit = data.get('limit', 1000) if data else 1000
        batch_size = data.get('batch_size', 32) if data else 32
        
        # Update embeddings
        start_time = datetime.utcnow()
        updated_count = embedding_service.update_paper_embeddings(limit, batch_size)
        end_time = datetime.utcnow()
        
        processing_time = (end_time - start_time).total_seconds()
        
        # Initialize vector index after updating embeddings
        vector_processor.initialize_vector_index()
        
        return jsonify({
            'status': 'completed',
            'papers_updated': updated_count,
            'processing_time_seconds': processing_time,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error updating embeddings: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/embeddings/stats', methods=['GET'])
def get_embedding_stats():
    """Get statistics about embeddings and vector index"""
    try:
        model_info = embedding_service.get_model_info()
        vector_stats = vector_processor.get_vector_stats()
        
        return jsonify({
            'model_info': model_info,
            'vector_stats': vector_stats,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error getting embedding stats: {e}")
        return jsonify({'error': str(e)}), 500

# Paper management endpoints
@app.route('/api/papers/<paper_id>', methods=['GET'])
def get_paper(paper_id):
    """Get a specific paper by ID"""
    try:
        paper = paper_repo.get_paper_by_id(paper_id)
        
        if not paper:
            return jsonify({'error': 'Paper not found'}), 404
        
        paper_dict = {
            'id': str(paper._id),
            'title': paper.title,
            'authors': paper.authors,
            'abstract': paper.abstract,
            'publication_date': paper.publication_date.isoformat(),
            'source': paper.source,
            'arxiv_id': paper.arxiv_id,
            'pubmed_id': paper.pubmed_id,
            'doi': paper.doi,
            'categories': paper.categories,
            'keywords': paper.keywords,
            'full_text': paper.full_text,
            'pdf_url': paper.pdf_url,
            'journal': paper.journal,
            'volume': paper.volume,
            'issue': paper.issue,
            'pages': paper.pages
        }
        
        return jsonify(paper_dict)
        
    except Exception as e:
        logging.error(f"Error getting paper: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/papers/recent', methods=['GET'])
def get_recent_papers():
    """Get recently added papers"""
    try:
        days = request.args.get('days', 7, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        papers = paper_repo.get_recent_papers(days, limit)
        
        formatted_papers = []
        for paper in papers:
            paper_dict = {
                'id': str(paper._id),
                'title': paper.title,
                'authors': paper.authors,
                'abstract': paper.abstract[:200] + '...' if len(paper.abstract) > 200 else paper.abstract,
                'publication_date': paper.publication_date.isoformat(),
                'source': paper.source,
                'categories': paper.categories
            }
            formatted_papers.append(paper_dict)
        
        return jsonify({
            'papers': formatted_papers,
            'total': len(formatted_papers),
            'days': days,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"Error getting recent papers: {e}")
        return jsonify({'error': str(e)}), 500

# Query history endpoints
@app.route('/api/queries/<query_id>/gaps', methods=['GET'])
def get_query_gaps(query_id):
    """Get research gaps for a specific query"""
    try:
        gaps = gap_repo.get_gaps_by_query(query_id)
        
        formatted_gaps = []
        for gap in gaps:
            gap_dict = {
                'id': str(gap._id),
                'description': gap.gap_description,
                'confidence_score': gap.confidence_score,
                'suggested_directions': gap.suggested_directions,
                'supporting_papers_count': len(gap.supporting_papers),
                'created_at': gap.created_at.isoformat()
            }
            formatted_gaps.append(gap_dict)
        
        return jsonify({
            'query_id': query_id,
            'research_gaps': formatted_gaps,
            'total_gaps': len(formatted_gaps)
        })
        
    except Exception as e:
        logging.error(f"Error getting query gaps: {e}")
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Get configuration from environment
    host = os.getenv('HOST', 'localhost')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Initialize vector index on startup
    try:
        vector_processor.initialize_vector_index()
        logging.info("Vector index initialized successfully")
    except Exception as e:
        logging.warning(f"Could not initialize vector index: {e}")
    
    app.run(host=host, port=port, debug=debug)