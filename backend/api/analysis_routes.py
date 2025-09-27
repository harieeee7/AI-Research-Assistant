from flask import Blueprint, request, jsonify
from datetime import datetime
import logging
import uuid

# This will be imported when the blueprint is registered
analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analyze')

def init_analysis_routes(vector_processor, research_analyzer):
    """Initialize analysis routes with dependencies"""
    
    @analysis_bp.route('/gaps', methods=['POST'])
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
    
    @analysis_bp.route('/summary', methods=['POST'])
    def analyze_paper_summary():
        """Generate summary of research papers"""
        try:
            data = request.get_json()
            
            if not data or 'query' not in data:
                return jsonify({'error': 'Query parameter is required'}), 400
            
            query_text = data['query']
            max_papers = data.get('max_papers', 20)
            focus_area = data.get('focus_area', '')
            
            # Search for relevant papers
            results = vector_processor.semantic_search(query_text, max_papers)
            papers = [paper for paper, _ in results]
            
            if not papers:
                return jsonify({
                    'error': 'No papers found for the given query',
                    'query': query_text
                }), 404
            
            # Generate summary and insights
            start_time = datetime.utcnow()
            summary = research_analyzer.summarize_papers(papers, max_papers)
            insights = research_analyzer.extract_key_insights(papers, focus_area)
            end_time = datetime.utcnow()
            
            processing_time = (end_time - start_time).total_seconds()
            
            return jsonify({
                'query': query_text,
                'summary': summary,
                'insights': insights,
                'papers_analyzed': len(papers),
                'focus_area': focus_area if focus_area else None,
                'processing_time_seconds': processing_time,
                'timestamp': datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            logging.error(f"Error generating summary: {e}")
            return jsonify({'error': str(e)}), 500
    
    @analysis_bp.route('/insights', methods=['POST'])
    def extract_insights():
        """Extract key insights from papers"""
        try:
            data = request.get_json()
            
            if not data or 'query' not in data:
                return jsonify({'error': 'Query parameter is required'}), 400
            
            query_text = data['query']
            max_papers = data.get('max_papers', 15)
            focus_area = data.get('focus_area', '')
            
            # Search for relevant papers
            results = vector_processor.semantic_search(query_text, max_papers)
            papers = [paper for paper, _ in results]
            
            if not papers:
                return jsonify({
                    'error': 'No papers found for the given query',
                    'query': query_text
                }), 404
            
            # Extract insights
            start_time = datetime.utcnow()
            insights = research_analyzer.extract_key_insights(papers, focus_area)
            end_time = datetime.utcnow()
            
            processing_time = (end_time - start_time).total_seconds()
            
            return jsonify({
                'query': query_text,
                'insights': insights,
                'papers_analyzed': len(papers),
                'focus_area': focus_area if focus_area else None,
                'processing_time_seconds': processing_time,
                'timestamp': datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            logging.error(f"Error extracting insights: {e}")
            return jsonify({'error': str(e)}), 500