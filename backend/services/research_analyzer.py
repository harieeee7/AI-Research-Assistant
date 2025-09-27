import openai
from typing import List, Dict, Any, Optional, Tuple
import logging
import os
from datetime import datetime
import json
from models.paper import ResearchPaper, ResearchGap
from models.repository import ResearchGapRepository

class ResearchGapAnalyzer:
    """Analyzes papers to identify research gaps using OpenAI API directly"""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        self.model_name = model_name
        self.client = None
        self.gap_repo = ResearchGapRepository()
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the OpenAI client"""
        try:
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                logging.warning("OpenAI API key not found in environment variables")
                return
            
            self.client = openai.OpenAI(api_key=api_key)
            logging.info(f"Initialized OpenAI client with model: {self.model_name}")
            
        except Exception as e:
            logging.error(f"Error initializing OpenAI client: {e}")
    
    def _call_llm(self, prompt: str, temperature: float = 0.3) -> str:
        """Make a call to the LLM"""
        if not self.client:
            logging.warning("OpenAI client not initialized, returning mock response")
            return "OpenAI client not available. Mock analysis response."
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a research expert who analyzes academic papers to identify research gaps and opportunities."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logging.error(f"Error calling OpenAI API: {e}")
            return f"Error calling OpenAI API: {str(e)}"
    
    def analyze_research_gaps(self, 
                            papers: List[ResearchPaper],
                            query: str,
                            query_id: str) -> List[ResearchGap]:
        """
        Analyze a set of papers to identify research gaps
        
        Args:
            papers: List of research papers to analyze
            query: Original search query
            query_id: Unique identifier for the query
            
        Returns:
            List of identified research gaps
        """
        if not papers:
            logging.warning("No papers provided for gap analysis")
            return []
        
        try:
            # Group papers by themes for better analysis
            paper_groups = self._group_papers_by_theme(papers, query)
            
            research_gaps = []
            
            for theme, theme_papers in paper_groups.items():
                logging.info(f"Analyzing research gaps for theme: {theme}")
                
                # Analyze gaps within this theme
                theme_gaps = self._analyze_theme_gaps(theme_papers, query, query_id, theme)
                research_gaps.extend(theme_gaps)
            
            # Analyze cross-theme gaps if multiple themes exist
            if len(paper_groups) > 1:
                cross_theme_gaps = self._analyze_cross_theme_gaps(paper_groups, query, query_id)
                research_gaps.extend(cross_theme_gaps)
            
            # Save gaps to database
            for gap in research_gaps:
                try:
                    self.gap_repo.save_research_gap(gap)
                except Exception as e:
                    logging.error(f"Error saving research gap: {e}")
            
            logging.info(f"Identified {len(research_gaps)} research gaps")
            return research_gaps
            
        except Exception as e:
            logging.error(f"Error in gap analysis: {e}")
            return []
    
    def _group_papers_by_theme(self, papers: List[ResearchPaper], query: str) -> Dict[str, List[ResearchPaper]]:
        """Group papers by research themes"""
        try:
            # For simplicity, limit to first 15 papers for theme analysis
            sample_papers = papers[:15]
            
            # Create paper summaries
            paper_summaries = []
            for i, paper in enumerate(sample_papers):
                summary = f"Paper {i+1}: {paper.title}\nAbstract: {paper.abstract[:300]}...\nYear: {paper.publication_date.year}"
                paper_summaries.append(summary)
            
            combined_summaries = "\n\n".join(paper_summaries)
            
            # Theme identification prompt
            prompt = f"""
            Analyze the following research papers related to the query "{query}" and identify 2-4 main research themes or topics.
            For each theme, provide a brief name and list the paper numbers that belong to that theme.
            
            Papers:
            {combined_summaries}
            
            Please respond in the following format:
            Theme 1: [Theme Name]
            Papers: 1,3,5
            
            Theme 2: [Theme Name]
            Papers: 2,4,6
            
            Be concise and accurate in your grouping.
            """
            
            response = self._call_llm(prompt)
            
            # Parse response to group papers
            themes = self._parse_theme_response(response, sample_papers)
            
            # If we have more papers than analyzed, add them to the largest group
            if len(papers) > len(sample_papers):
                remaining_papers = papers[len(sample_papers):]
                if themes:
                    largest_theme = max(themes.keys(), key=lambda k: len(themes[k]))
                    themes[largest_theme].extend(remaining_papers)
            
            return themes
            
        except Exception as e:
            logging.error(f"Error grouping papers by theme: {e}")
            # Fallback: group all papers under one theme
            return {"General Research": papers}
    
    def _parse_theme_response(self, response: str, papers: List[ResearchPaper]) -> Dict[str, List[ResearchPaper]]:
        """Parse LLM response to extract theme groupings"""
        themes = {}
        current_theme = None
        
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('Theme') and ':' in line:
                # Extract theme name
                theme_part = line.split(':', 1)[1].strip()
                current_theme = theme_part
                themes[current_theme] = []
            elif line.startswith('Papers:') and current_theme:
                # Extract paper numbers
                paper_nums_str = line.replace('Papers:', '').strip()
                try:
                    # Parse comma-separated numbers
                    import re
                    numbers = re.findall(r'\d+', paper_nums_str)
                    for num_str in numbers:
                        paper_idx = int(num_str) - 1  # Convert to 0-based index
                        if 0 <= paper_idx < len(papers):
                            themes[current_theme].append(papers[paper_idx])
                except Exception as e:
                    logging.warning(f"Error parsing paper numbers: {e}")
                    continue
        
        # If parsing failed or no papers assigned, create a single group
        if not themes or not any(themes.values()):
            themes = {"General Research": papers}
        
        return themes
    
    def _analyze_theme_gaps(self, 
                           papers: List[ResearchPaper],
                           original_query: str,
                           query_id: str,
                           theme: str) -> List[ResearchGap]:
        """Analyze research gaps within a specific theme"""
        try:
            # Limit papers for analysis to control API costs
            analysis_papers = papers[:8]
            
            # Create paper summaries
            paper_summaries = []
            paper_ids = []
            
            for paper in analysis_papers:
                summary = f"Title: {paper.title}\nAbstract: {paper.abstract[:400]}...\nYear: {paper.publication_date.year}"
                paper_summaries.append(summary)
                paper_ids.append(str(paper._id))
            
            combined_papers = "\n\n---\n\n".join(paper_summaries)
            
            # Gap analysis prompt
            prompt = f"""
            You are analyzing research papers in the theme: "{theme}"
            Original research query: "{original_query}"
            
            Papers in this theme:
            {combined_papers}
            
            Based on these papers, identify 1-3 specific research gaps or unexplored areas within this theme.
            For each gap, provide:
            1. A clear description of what is missing or unexplored
            2. Why this gap is important for the field
            3. 2-3 specific research directions to address the gap
            4. A confidence score between 0.0 and 1.0 for how certain you are this is a genuine gap
            
            Please format your response as valid JSON:
            {{
                "gaps": [
                    {{
                        "description": "Clear description of the research gap",
                        "importance": "Why this gap matters for the field",
                        "suggestions": ["specific direction 1", "specific direction 2", "specific direction 3"],
                        "confidence": 0.85
                    }}
                ]
            }}
            
            Ensure the JSON is properly formatted and valid.
            """
            
            response = self._call_llm(prompt, temperature=0.2)
            
            # Parse response and create ResearchGap objects
            gaps = self._parse_gap_analysis(response, query_id, paper_ids, theme)
            
            return gaps
            
        except Exception as e:
            logging.error(f"Error analyzing theme gaps for {theme}: {e}")
            return []
    
    def _analyze_cross_theme_gaps(self, 
                                 paper_groups: Dict[str, List[ResearchPaper]],
                                 original_query: str,
                                 query_id: str) -> List[ResearchGap]:
        """Analyze gaps that exist between different themes"""
        try:
            # Create theme summaries
            theme_summaries = []
            all_paper_ids = []
            
            for theme, papers in paper_groups.items():
                if papers:
                    # Take representative papers from each theme
                    sample_papers = papers[:3]
                    theme_desc = f"Theme: {theme}\nRepresentative papers:\n"
                    for paper in sample_papers:
                        theme_desc += f"- {paper.title} ({paper.publication_date.year})\n"
                        all_paper_ids.append(str(paper._id))
                    theme_summaries.append(theme_desc)
            
            combined_themes = "\n\n".join(theme_summaries)
            
            # Cross-theme gap analysis prompt
            prompt = f"""
            You are analyzing research themes to identify gaps that exist between different areas of study.
            Original research query: "{original_query}"
            
            Research themes identified:
            {combined_themes}
            
            Identify 1-2 research gaps that exist at the intersection of these themes or areas that are missing entirely.
            Focus on:
            1. Interdisciplinary opportunities that are unexplored
            2. Connections between themes that haven't been established
            3. Methodological gaps that span multiple themes
            4. Integration challenges that haven't been addressed
            
            Format your response as valid JSON:
            {{
                "gaps": [
                    {{
                        "description": "Description of the cross-theme research gap",
                        "importance": "Why this interdisciplinary gap matters",
                        "suggestions": ["interdisciplinary direction 1", "integration approach 2"],
                        "confidence": 0.75
                    }}
                ]
            }}
            
            Ensure the JSON is properly formatted and valid.
            """
            
            response = self._call_llm(prompt, temperature=0.2)
            
            # Parse response
            gaps = self._parse_gap_analysis(response, query_id, all_paper_ids, "Cross-theme Analysis")
            
            return gaps
            
        except Exception as e:
            logging.error(f"Error analyzing cross-theme gaps: {e}")
            return []
    
    def _parse_gap_analysis(self, 
                           response: str,
                           query_id: str,
                           paper_ids: List[str],
                           context: str = "") -> List[ResearchGap]:
        """Parse LLM response to extract research gaps"""
        gaps = []
        
        try:
            # Clean the response to extract JSON
            response_clean = response.strip()
            
            # Find JSON content
            json_start = response_clean.find('{')
            json_end = response_clean.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_content = response_clean[json_start:json_end]
                data = json.loads(json_content)
                
                if 'gaps' in data and isinstance(data['gaps'], list):
                    for gap_data in data['gaps']:
                        if isinstance(gap_data, dict):
                            description = gap_data.get('description', 'No description provided')
                            if context:
                                description = f"[{context}] {description}"
                            
                            gap = ResearchGap(
                                query_id=query_id,
                                gap_description=description,
                                confidence_score=float(gap_data.get('confidence', 0.5)),
                                supporting_papers=paper_ids,
                                suggested_directions=gap_data.get('suggestions', [])
                            )
                            gaps.append(gap)
            
        except json.JSONDecodeError as e:
            logging.warning(f"Could not parse gap analysis as JSON: {e}")
            # Fallback: create a simple gap from the response
            if len(response) > 50:  # If we have substantial content
                gap = ResearchGap(
                    query_id=query_id,
                    gap_description=f"Research gap identified: {response[:200]}...",
                    confidence_score=0.5,
                    supporting_papers=paper_ids,
                    suggested_directions=["Further analysis needed"]
                )
                gaps.append(gap)
        except Exception as e:
            logging.error(f"Error parsing gap analysis: {e}")
        
        return gaps
    
    def summarize_papers(self, papers: List[ResearchPaper], max_papers: int = 10) -> str:
        """Generate a concise summary of multiple papers"""
        try:
            # Select representative papers
            selected_papers = papers[:max_papers]
            
            # Create paper summaries
            paper_texts = []
            for i, paper in enumerate(selected_papers):
                text = f"Paper {i+1}:\nTitle: {paper.title}\nAbstract: {paper.abstract[:300]}...\nYear: {paper.publication_date.year}"
                paper_texts.append(text)
            
            combined_text = "\n\n".join(paper_texts)
            
            # Summary prompt
            prompt = f"""
            Provide a concise summary of the following research papers, highlighting:
            1. Main research themes and trends
            2. Key methodologies being used
            3. Important findings or conclusions
            4. Potential future research directions
            
            Papers:
            {combined_text}
            
            Please provide a comprehensive summary in 250-300 words:
            """
            
            summary = self._call_llm(prompt, temperature=0.3)
            return summary
            
        except Exception as e:
            logging.error(f"Error generating paper summary: {e}")
            return f"Error generating summary: {str(e)}"
    
    def extract_key_insights(self, papers: List[ResearchPaper], focus_area: str = "") -> Dict[str, List[str]]:
        """Extract key insights from papers"""
        try:
            # Prepare paper content
            paper_content = []
            for paper in papers[:8]:  # Limit for API cost
                content = f"Title: {paper.title}\nAbstract: {paper.abstract[:300]}..."
                paper_content.append(content)
            
            combined_content = "\n\n---\n\n".join(paper_content)
            
            # Insight extraction prompt
            focus_clause = f" with particular focus on {focus_area}" if focus_area else ""
            
            prompt = f"""
            Analyze the following research papers{focus_clause} and extract key information:
            
            Papers:
            {combined_content}
            
            Please provide your analysis in the following JSON format:
            {{
                "insights": ["key insight 1", "key insight 2", "key insight 3"],
                "methods": ["methodology 1", "methodology 2", "methodology 3"],
                "findings": ["important finding 1", "important finding 2", "important finding 3"]
            }}
            
            Focus on the most significant and novel aspects from the papers.
            """
            
            response = self._call_llm(prompt, temperature=0.2)
            
            # Parse response
            try:
                # Extract JSON from response
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_content = response[json_start:json_end]
                    insights = json.loads(json_content)
                    return insights
                else:
                    return {"insights": [response], "methods": [], "findings": []}
                    
            except json.JSONDecodeError:
                return {"insights": [response], "methods": [], "findings": []}
                
        except Exception as e:
            logging.error(f"Error extracting insights: {e}")
            return {"insights": [], "methods": [], "findings": []}