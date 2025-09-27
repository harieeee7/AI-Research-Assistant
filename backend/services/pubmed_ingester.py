import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import time
import logging
from models.paper import ResearchPaper
from models.repository import PaperRepository

class PubMedIngester:
    """Data ingester for PubMed papers"""
    
    def __init__(self):
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        self.search_url = f"{self.base_url}esearch.fcgi"
        self.fetch_url = f"{self.base_url}efetch.fcgi"
        self.paper_repo = PaperRepository()
        self.rate_limit_delay = 0.4  # NCBI recommends max 3 requests per second
        self.email = "research.assistant@example.com"  # Required by NCBI
    
    def search_papers(self, 
                     query: str, 
                     max_results: int = 100,
                     start_date: Optional[datetime] = None,
                     end_date: Optional[datetime] = None) -> List[ResearchPaper]:
        """
        Search for papers on PubMed
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            start_date: Start date for date-based filtering
            end_date: End date for date-based filtering
        """
        # Step 1: Search for paper IDs
        paper_ids = self._search_paper_ids(query, max_results, start_date, end_date)
        
        if not paper_ids:
            logging.warning(f"No papers found for query: {query}")
            return []
        
        # Step 2: Fetch paper details in batches
        papers = []
        batch_size = 100  # Fetch details for up to 100 papers at once
        
        for i in range(0, len(paper_ids), batch_size):
            batch_ids = paper_ids[i:i + batch_size]
            batch_papers = self._fetch_paper_details(batch_ids)
            papers.extend(batch_papers)
            
            # Respect rate limits
            time.sleep(self.rate_limit_delay)
            
            logging.info(f"Retrieved {len(batch_papers)} papers from PubMed (total: {len(papers)})")
        
        return papers
    
    def _search_paper_ids(self, 
                         query: str, 
                         max_results: int,
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[str]:
        """Search for paper IDs using PubMed search"""
        
        # Construct date range if provided
        date_range = ""
        if start_date and end_date:
            start_str = start_date.strftime("%Y/%m/%d")
            end_str = end_date.strftime("%Y/%m/%d")
            date_range = f" AND ({start_str}[PDAT]:{end_str}[PDAT])"
        elif start_date:
            start_str = start_date.strftime("%Y/%m/%d")
            date_range = f" AND {start_str}[PDAT]:3000[PDAT]"
        elif end_date:
            end_str = end_date.strftime("%Y/%m/%d")
            date_range = f" AND 1900[PDAT]:{end_str}[PDAT]"
        
        search_query = query + date_range
        
        params = {
            'db': 'pubmed',
            'term': search_query,
            'retmax': max_results,
            'retmode': 'xml',
            'sort': 'pub_date',
            'email': self.email,
            'tool': 'research_assistant'
        }
        
        try:
            response = requests.get(self.search_url, params=params)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            id_list = root.find('IdList')
            
            if id_list is not None:
                paper_ids = [id_elem.text for id_elem in id_list.findall('Id')]
                logging.info(f"Found {len(paper_ids)} paper IDs for query: {query}")
                return paper_ids
            
        except requests.RequestException as e:
            logging.error(f"Error searching PubMed: {e}")
        except ET.ParseError as e:
            logging.error(f"Error parsing PubMed search response: {e}")
        
        return []
    
    def _fetch_paper_details(self, paper_ids: List[str]) -> List[ResearchPaper]:
        """Fetch detailed information for papers by their IDs"""
        
        params = {
            'db': 'pubmed',
            'id': ','.join(paper_ids),
            'retmode': 'xml',
            'rettype': 'abstract',
            'email': self.email,
            'tool': 'research_assistant'
        }
        
        try:
            response = requests.get(self.fetch_url, params=params)
            response.raise_for_status()
            
            return self._parse_pubmed_response(response.content)
            
        except requests.RequestException as e:
            logging.error(f"Error fetching PubMed details: {e}")
            return []
    
    def _parse_pubmed_response(self, xml_content: bytes) -> List[ResearchPaper]:
        """Parse PubMed API XML response"""
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            articles = root.findall('.//PubmedArticle')
            
            for article in articles:
                try:
                    # Extract basic information
                    medline_citation = article.find('MedlineCitation')
                    if medline_citation is None:
                        continue
                    
                    # Get PMID
                    pmid_elem = medline_citation.find('PMID')
                    pubmed_id = pmid_elem.text if pmid_elem is not None else None
                    
                    # Get article details
                    article_elem = medline_citation.find('Article')
                    if article_elem is None:
                        continue
                    
                    # Extract title
                    title_elem = article_elem.find('ArticleTitle')
                    title = title_elem.text if title_elem is not None else "No title available"
                    
                    # Extract abstract
                    abstract = self._extract_abstract(article_elem)
                    
                    # Extract authors
                    authors = self._extract_authors(article_elem)
                    
                    # Extract publication date
                    publication_date = self._extract_publication_date(article_elem)
                    
                    # Extract journal information
                    journal_info = self._extract_journal_info(article_elem)
                    
                    # Extract DOI
                    doi = self._extract_doi(article_elem)
                    
                    # Extract keywords/MeSH terms
                    keywords = self._extract_keywords(medline_citation)
                    
                    # Create ResearchPaper object
                    paper = ResearchPaper(
                        title=title.strip(),
                        authors=authors,
                        abstract=abstract,
                        publication_date=publication_date,
                        source='pubmed',
                        pubmed_id=pubmed_id,
                        doi=doi,
                        journal=journal_info['journal'],
                        volume=journal_info['volume'],
                        issue=journal_info['issue'],
                        pages=journal_info['pages'],
                        keywords=keywords
                    )
                    
                    papers.append(paper)
                    
                except Exception as e:
                    logging.error(f"Error parsing PubMed article: {e}")
                    continue
                    
        except ET.ParseError as e:
            logging.error(f"Error parsing PubMed XML response: {e}")
        
        return papers
    
    def _extract_abstract(self, article_elem) -> str:
        """Extract abstract from article element"""
        abstract_elem = article_elem.find('Abstract')
        if abstract_elem is not None:
            abstract_texts = abstract_elem.findall('AbstractText')
            if abstract_texts:
                abstract_parts = []
                for abs_text in abstract_texts:
                    label = abs_text.get('Label', '')
                    text = abs_text.text or ''
                    if label:
                        abstract_parts.append(f"{label}: {text}")
                    else:
                        abstract_parts.append(text)
                return ' '.join(abstract_parts).strip()
        return "No abstract available"
    
    def _extract_authors(self, article_elem) -> List[str]:
        """Extract authors from article element"""
        authors = []
        author_list = article_elem.find('AuthorList')
        if author_list is not None:
            author_elems = author_list.findall('Author')
            for author in author_elems:
                last_name = author.find('LastName')
                first_name = author.find('ForeName')
                
                if last_name is not None and first_name is not None:
                    full_name = f"{first_name.text} {last_name.text}"
                    authors.append(full_name.strip())
                elif last_name is not None:
                    authors.append(last_name.text.strip())
        
        return authors
    
    def _extract_publication_date(self, article_elem) -> datetime:
        """Extract publication date from article element"""
        # Try ArticleDate first
        article_date = article_elem.find('ArticleDate')
        if article_date is not None:
            year = article_date.find('Year')
            month = article_date.find('Month')
            day = article_date.find('Day')
            
            if year is not None:
                year_val = int(year.text)
                month_val = int(month.text) if month is not None else 1
                day_val = int(day.text) if day is not None else 1
                return datetime(year_val, month_val, day_val)
        
        # Fallback to Journal date
        journal = article_elem.find('Journal')
        if journal is not None:
            journal_issue = journal.find('JournalIssue')
            if journal_issue is not None:
                pub_date = journal_issue.find('PubDate')
                if pub_date is not None:
                    year = pub_date.find('Year')
                    month = pub_date.find('Month')
                    
                    if year is not None:
                        year_val = int(year.text)
                        month_val = 1
                        
                        if month is not None:
                            try:
                                month_val = int(month.text)
                            except ValueError:
                                # Handle month names
                                month_names = {
                                    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4,
                                    'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8,
                                    'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
                                }
                                month_val = month_names.get(month.text[:3], 1)
                        
                        return datetime(year_val, month_val, 1)
        
        # Default to current date if no date found
        return datetime.now()
    
    def _extract_journal_info(self, article_elem) -> Dict[str, Optional[str]]:
        """Extract journal information"""
        journal_info = {
            'journal': None,
            'volume': None,
            'issue': None,
            'pages': None
        }
        
        journal = article_elem.find('Journal')
        if journal is not None:
            # Journal title
            title_elem = journal.find('Title')
            if title_elem is not None:
                journal_info['journal'] = title_elem.text
            
            # Volume and issue
            journal_issue = journal.find('JournalIssue')
            if journal_issue is not None:
                volume = journal_issue.find('Volume')
                issue = journal_issue.find('Issue')
                
                if volume is not None:
                    journal_info['volume'] = volume.text
                if issue is not None:
                    journal_info['issue'] = issue.text
        
        # Pages
        pagination = article_elem.find('Pagination')
        if pagination is not None:
            medline_pgn = pagination.find('MedlinePgn')
            if medline_pgn is not None:
                journal_info['pages'] = medline_pgn.text
        
        return journal_info
    
    def _extract_doi(self, article_elem) -> Optional[str]:
        """Extract DOI from article element"""
        elocation_id = article_elem.find('ELocationID')
        if elocation_id is not None and elocation_id.get('EIdType') == 'doi':
            return elocation_id.text
        return None
    
    def _extract_keywords(self, medline_citation) -> List[str]:
        """Extract keywords and MeSH terms"""
        keywords = []
        
        # Extract MeSH headings
        mesh_heading_list = medline_citation.find('MeshHeadingList')
        if mesh_heading_list is not None:
            mesh_headings = mesh_heading_list.findall('MeshHeading')
            for mesh_heading in mesh_headings:
                descriptor = mesh_heading.find('DescriptorName')
                if descriptor is not None:
                    keywords.append(descriptor.text)
        
        # Extract keyword list if available
        keyword_list = medline_citation.find('KeywordList')
        if keyword_list is not None:
            keyword_elems = keyword_list.findall('Keyword')
            for keyword in keyword_elems:
                if keyword.text:
                    keywords.append(keyword.text)
        
        return keywords
    
    def ingest_papers(self, 
                     queries: List[str], 
                     max_results_per_query: int = 100) -> int:
        """
        Ingest papers from PubMed and store in database
        
        Args:
            queries: List of search queries to execute
            max_results_per_query: Maximum results per query
            
        Returns:
            Total number of papers ingested
        """
        total_ingested = 0
        
        for query in queries:
            logging.info(f"Ingesting PubMed papers for query: {query}")
            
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
        
        logging.info(f"Total PubMed papers ingested: {total_ingested}")
        return total_ingested