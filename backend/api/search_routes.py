from flask import Blueprint, request, jsonify
from datetime import datetime
import logging
from typing import List, Dict, Any
import uuid

# This will be imported when the blueprint is registered
search_bp = Blueprint('search', __name__, url_prefix='/api/search')

def init_search_routes(vector_processor, paper_repo, query_repo):
    """Initialize search routes with dependencies"""
    
    @search_bp.route('/', methods=['POST'])
    def search_papers():
        """Search for papers using semantic and hybrid search"""
        try:
            data = request.get_json()
            
            if not data or 'query' not in data:
                return jsonify({'error': 'Query parameter is required'}), 400
            
            query_text = data['query']
            max_results = data.get('max_results', 20)
            search_type = data.get('search_type', 'hybrid')
            
            # Perform search based on type
            start_time = datetime.utcnow()
            
            if search_type == 'semantic':
                results = vector_processor.semantic_search(query_text, max_results)
            elif search_type == 'keyword':
                papers = paper_repo.search_papers_text(query_text, max_results)
                results = [(paper, 1.0) for paper in papers]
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
    
    @search_bp.route('/diverse', methods=['POST'])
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