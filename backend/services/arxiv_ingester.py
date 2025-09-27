import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import time
import logging
from models.paper import ResearchPaper
from models.repository import PaperRepository

class ArxivIngester:
    """Data ingester for arXiv papers"""
    
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.paper_repo = PaperRepository()
        self.rate_limit_delay = 3  # seconds between requests to respect arXiv rate limits
    
    def search_papers(self, 
                     query: str, 
                     max_results: int = 100,
                     start_date: Optional[datetime] = None,
                     end_date: Optional[datetime] = None) -> List[ResearchPaper]:
        """
        Search for papers on arXiv
        
        Args:
            query: Search query (e.g., "machine learning", "cat:cs.AI")
            max_results: Maximum number of results to return
            start_date: Start date for date-based filtering
            end_date: End date for date-based filtering
        """
        papers = []
        start_index = 0
        results_per_request = min(max_results, 100)  # arXiv max is 100 per request
        
        while len(papers) < max_results:
            remaining_results = max_results - len(papers)
            current_batch_size = min(remaining_results, results_per_request)
            
            params = {
                'search_query': query,
                'start': start_index,
                'max_results': current_batch_size,
                'sortBy': 'submittedDate',
                'sortOrder': 'descending'
            }
            
            try:
                response = requests.get(self.base_url, params=params)
                response.raise_for_status()
                
                batch_papers = self._parse_arxiv_response(response.text)
                
                # Filter by date if specified
                if start_date or end_date:
                    batch_papers = self._filter_by_date(batch_papers, start_date, end_date)
                
                if not batch_papers:
                    break
                
                papers.extend(batch_papers)
                start_index += current_batch_size
                
                # Respect rate limits
                time.sleep(self.rate_limit_delay)
                
                logging.info(f"Retrieved {len(batch_papers)} papers from arXiv (total: {len(papers)})")
                
            except requests.RequestException as e:
                logging.error(f"Error fetching from arXiv: {e}")
                break
        
        return papers[:max_results]
    
    def _parse_arxiv_response(self, xml_content: str) -> List[ResearchPaper]:
        """Parse arXiv API XML response"""
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Define namespaces
            namespaces = {
                'atom': 'http://www.w3.org/2005/Atom',
                'arxiv': 'http://arxiv.org/schemas/atom'
            }
            
            entries = root.findall('atom:entry', namespaces)
            
            for entry in entries:
                try:
                    # Extract paper information
                    title = entry.find('atom:title', namespaces).text.strip().replace('\n', ' ')
                    abstract = entry.find('atom:summary', namespaces).text.strip().replace('\n', ' ')
                    
                    # Extract authors
                    authors = []
                    author_elements = entry.findall('atom:author', namespaces)
                    for author in author_elements:
                        name = author.find('atom:name', namespaces).text.strip()
                        authors.append(name)
                    
                    # Extract arXiv ID
                    id_url = entry.find('atom:id', namespaces).text
                    arxiv_id = id_url.split('/')[-1]
                    
                    # Extract publication date
                    published_date = entry.find('atom:published', namespaces).text
                    publication_date = datetime.fromisoformat(published_date.replace('Z', '+00:00'))
                    
                    # Extract categories
                    categories = []
                    category_elements = entry.findall('atom:category', namespaces)
                    for cat in category_elements:
                        categories.append(cat.get('term'))
                    
                    # Extract PDF link
                    pdf_url = None
                    links = entry.findall('atom:link', namespaces)
                    for link in links:
                        if link.get('type') == 'application/pdf':
                            pdf_url = link.get('href')
                            break
                    
                    # Extract DOI if available
                    doi = None
                    doi_element = entry.find('arxiv:doi', namespaces)
                    if doi_element is not None:
                        doi = doi_element.text
                    
                    # Create ResearchPaper object
                    paper = ResearchPaper(
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        publication_date=publication_date,
                        source='arxiv',
                        arxiv_id=arxiv_id,
                        doi=doi,
                        categories=categories,
                        pdf_url=pdf_url
                    )
                    
                    papers.append(paper)
                    
                except Exception as e:
                    logging.error(f"Error parsing arXiv entry: {e}")
                    continue
                    
        except ET.ParseError as e:
            logging.error(f"Error parsing arXiv XML response: {e}")
        
        return papers
    
    def _filter_by_date(self, papers: List[ResearchPaper], 
                       start_date: Optional[datetime], 
                       end_date: Optional[datetime]) -> List[ResearchPaper]:
        """Filter papers by publication date"""
        filtered_papers = []
        
        for paper in papers:
            if start_date and paper.publication_date < start_date:
                continue
            if end_date and paper.publication_date > end_date:
                continue
            filtered_papers.append(paper)
        
        return filtered_papers
    
    def ingest_papers(self, 
                     queries: List[str], 
                     max_results_per_query: int = 100) -> int:
        """
        Ingest papers from arXiv and store in database
        
        Args:
            queries: List of search queries to execute
            max_results_per_query: Maximum results per query
            
        Returns:
            Total number of papers ingested
        """
        total_ingested = 0
        
        for query in queries:
            logging.info(f"Ingesting arXiv papers for query: {query}")
            
            papers = self.search_papers(query, max_results_per_query)
            
            for paper in papers:
                try:
                    paper_id = self.paper_repo.save_paper(paper)
                    total_ingested += 1
                    logging.debug(f"Saved paper: {paper.title} (ID: {paper_id})")
                    
                except Exception as e:
                    logging.error(f"Error saving paper '{paper.title}': {e}")
                    continue
            
            # Respect rate limits between queries
            time.sleep(self.rate_limit_delay)
        
        logging.info(f"Total arXiv papers ingested: {total_ingested}")
        return total_ingested
    
    def get_categories(self) -> List[str]:
        """Get common arXiv categories for computer science and related fields"""
        return [
            'cs.AI',    # Artificial Intelligence
            'cs.CL',    # Computation and Language
            'cs.CV',    # Computer Vision and Pattern Recognition
            'cs.IR',    # Information Retrieval
            'cs.LG',    # Machine Learning
            'cs.NE',    # Neural and Evolutionary Computing
            'stat.ML',  # Machine Learning (Statistics)
            'cs.DB',    # Databases
            'cs.HC',    # Human-Computer Interaction
            'cs.SI',    # Social and Information Networks
            'q-bio.QM', # Quantitative Methods
            'physics.data-an',  # Data Analysis, Statistics and Probability
        ]