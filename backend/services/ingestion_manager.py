from typing import List, Dict, Any
import logging
from datetime import datetime, timedelta
from services.arxiv_ingester import ArxivIngester
from services.pubmed_ingester import PubMedIngester
from models.repository import PaperRepository

class DataIngestionManager:
    """Manages data ingestion from multiple sources"""
    
    def __init__(self):
        self.arxiv_ingester = ArxivIngester()
        self.pubmed_ingester = PubMedIngester()
        self.paper_repo = PaperRepository()
    
    def ingest_from_all_sources(self, 
                               research_domains: List[str],
                               max_papers_per_domain: int = 100,
                               days_back: int = 30) -> Dict[str, int]:
        """
        Ingest papers from all sources for specified research domains
        
        Args:
            research_domains: List of research domains/topics
            max_papers_per_domain: Maximum papers per domain per source
            days_back: Number of days to look back for recent papers
            
        Returns:
            Dictionary with ingestion statistics
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        stats = {
            'arxiv_total': 0,
            'pubmed_total': 0,
            'total_papers': 0,
            'domains_processed': 0,
            'errors': []
        }
        
        for domain in research_domains:
            logging.info(f"Processing domain: {domain}")
            
            try:
                # Ingest from arXiv
                arxiv_queries = self._generate_arxiv_queries(domain)
                arxiv_count = 0
                
                for query in arxiv_queries:
                    papers = self.arxiv_ingester.search_papers(
                        query=query,
                        max_results=max_papers_per_domain // len(arxiv_queries),
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    for paper in papers:
                        try:
                            self.paper_repo.save_paper(paper)
                            arxiv_count += 1
                        except Exception as e:
                            logging.error(f"Error saving arXiv paper: {e}")
                            stats['errors'].append(f"ArXiv save error: {e}")
                
                stats['arxiv_total'] += arxiv_count
                logging.info(f"Ingested {arxiv_count} papers from arXiv for domain: {domain}")
                
                # Ingest from PubMed
                pubmed_queries = self._generate_pubmed_queries(domain)
                pubmed_count = 0
                
                for query in pubmed_queries:
                    papers = self.pubmed_ingester.search_papers(
                        query=query,
                        max_results=max_papers_per_domain // len(pubmed_queries),
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    for paper in papers:
                        try:
                            self.paper_repo.save_paper(paper)
                            pubmed_count += 1
                        except Exception as e:
                            logging.error(f"Error saving PubMed paper: {e}")
                            stats['errors'].append(f"PubMed save error: {e}")
                
                stats['pubmed_total'] += pubmed_count
                logging.info(f"Ingested {pubmed_count} papers from PubMed for domain: {domain}")
                
                stats['domains_processed'] += 1
                
            except Exception as e:
                logging.error(f"Error processing domain {domain}: {e}")
                stats['errors'].append(f"Domain {domain} error: {e}")
        
        stats['total_papers'] = stats['arxiv_total'] + stats['pubmed_total']
        
        logging.info(f"Data ingestion completed. Total papers: {stats['total_papers']}")
        return stats
    
    def _generate_arxiv_queries(self, domain: str) -> List[str]:
        """Generate arXiv search queries for a research domain"""
        domain_lower = domain.lower()
        
        # Common AI/ML/CS queries
        base_queries = []
        
        if any(term in domain_lower for term in ['machine learning', 'ml', 'artificial intelligence', 'ai']):
            base_queries.extend([
                'cat:cs.LG',
                'cat:cs.AI',
                'cat:stat.ML',
                f'ti:"{domain}" AND cat:cs.LG',
                f'abs:"{domain}" AND cat:cs.AI'
            ])
        
        if any(term in domain_lower for term in ['computer vision', 'cv', 'image', 'visual']):
            base_queries.extend([
                'cat:cs.CV',
                f'ti:"{domain}" AND cat:cs.CV',
                f'abs:"{domain}" AND cat:cs.CV'
            ])
        
        if any(term in domain_lower for term in ['nlp', 'natural language', 'text', 'language']):
            base_queries.extend([
                'cat:cs.CL',
                f'ti:"{domain}" AND cat:cs.CL',
                f'abs:"{domain}" AND cat:cs.AI'
            ])
        
        if any(term in domain_lower for term in ['neural', 'deep learning', 'network']):
            base_queries.extend([
                'cat:cs.NE',
                f'ti:"{domain}" AND cat:cs.LG',
                f'abs:"neural network" AND abs:"{domain}"'
            ])
        
        # If no specific category matches, use general search
        if not base_queries:
            base_queries = [
                f'ti:"{domain}"',
                f'abs:"{domain}"',
                f'all:"{domain}" AND cat:cs.*'
            ]
        
        return base_queries[:3]  # Limit to 3 queries per domain
    
    def _generate_pubmed_queries(self, domain: str) -> List[str]:
        """Generate PubMed search queries for a research domain"""
        domain_lower = domain.lower()
        
        # Generate queries based on domain
        base_queries = []
        
        if any(term in domain_lower for term in ['machine learning', 'artificial intelligence', 'ai']):
            base_queries.extend([
                f'"{domain}"[Title/Abstract] AND ("machine learning"[MeSH Terms] OR "artificial intelligence"[MeSH Terms])',
                f'"{domain}"[Title] AND computational',
                f'"{domain}" AND algorithm'
            ])
        
        if any(term in domain_lower for term in ['medical', 'healthcare', 'clinical', 'diagnosis']):
            base_queries.extend([
                f'"{domain}"[Title/Abstract] AND ("diagnosis"[MeSH Terms] OR "therapy"[MeSH Terms])',
                f'"{domain}"[Title] AND clinical',
                f'"{domain}" AND medical'
            ])
        
        if any(term in domain_lower for term in ['bioinformatics', 'computational biology', 'genomics']):
            base_queries.extend([
                f'"{domain}"[Title/Abstract] AND ("computational biology"[MeSH Terms] OR "bioinformatics"[MeSH Terms])',
                f'"{domain}"[Title] AND genomics',
                f'"{domain}" AND sequencing'
            ])
        
        # General queries if no specific domain detected
        if not base_queries:
            base_queries = [
                f'"{domain}"[Title/Abstract]',
                f'"{domain}"[Title]',
                f'"{domain}" AND computational'
            ]
        
        return base_queries[:3]  # Limit to 3 queries per domain
    
    def get_ingestion_summary(self) -> Dict[str, Any]:
        """Get summary of ingested papers"""
        total_papers = self.paper_repo.count_papers()
        arxiv_papers = len(self.paper_repo.get_papers_by_source('arxiv', 1000))
        pubmed_papers = len(self.paper_repo.get_papers_by_source('pubmed', 1000))
        recent_papers = len(self.paper_repo.get_recent_papers(7, 1000))
        
        return {
            'total_papers': total_papers,
            'arxiv_papers': arxiv_papers,
            'pubmed_papers': pubmed_papers,
            'recent_papers_7_days': recent_papers,
            'last_updated': datetime.now().isoformat()
        }
    
    def schedule_ingestion(self, 
                          research_domains: List[str],
                          schedule_type: str = 'daily',
                          max_papers_per_run: int = 500) -> bool:
        """
        Schedule automatic data ingestion
        
        Args:
            research_domains: Domains to monitor
            schedule_type: 'daily', 'weekly', or 'hourly'
            max_papers_per_run: Maximum papers per scheduled run
        """
        # This is a placeholder for scheduling logic
        # In a production system, you would integrate with a task scheduler
        # like Celery, APScheduler, or cloud-based schedulers
        
        logging.info(f"Scheduling {schedule_type} ingestion for domains: {research_domains}")
        logging.info(f"Max papers per run: {max_papers_per_run}")
        
        # For now, just log the configuration
        return True