import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Card,
  CardContent,
  Grid,
  Button,
  Alert,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  Chip,
  Divider,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Analytics as AnalyticsIcon,
  TrendingUp as TrendingUpIcon,
  Lightbulb as LightbulbIcon,
  Assessment as AssessmentIcon,
  Add as AddIcon,
  Clear as ClearIcon,
  Download as DownloadIcon,
} from '@mui/icons-material';
import ReactMarkdown from 'react-markdown';
import { apiService, handleApiError } from '../services/apiService';

const Analysis = () => {
  const [papers, setPapers] = useState([]);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [summaryResults, setSummaryResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [addPaperDialog, setAddPaperDialog] = useState(false);
  const [newPaperUrl, setNewPaperUrl] = useState('');

  // Demo papers for analysis
  const demoPapers = [
    {
      _id: 'demo1',
      title: 'Machine Learning Approaches for Healthcare Diagnosis',
      abstract: 'This paper explores various machine learning techniques applied to medical diagnosis, focusing on deep learning models for image analysis and natural language processing for clinical notes.',
      authors: ['John Smith', 'Jane Doe'],
      publication_date: '2023-01-15',
      source: 'arXiv',
      url: 'https://arxiv.org/abs/2301.12345',
    },
    {
      _id: 'demo2',
      title: 'Federated Learning in Healthcare: Privacy-Preserving Machine Learning',
      abstract: 'An investigation into federated learning approaches that enable collaborative machine learning in healthcare while preserving patient privacy and data security.',
      authors: ['Alice Johnson', 'Bob Wilson'],
      publication_date: '2023-02-20',
      source: 'PubMed',
      url: 'https://pubmed.ncbi.nlm.nih.gov/12345678',
    },
    {
      _id: 'demo3',
      title: 'Explainable AI for Medical Decision Support Systems',
      abstract: 'This study presents methods for creating interpretable AI systems in healthcare, focusing on explainability techniques that help clinicians understand and trust AI-driven recommendations.',
      authors: ['Carol Brown', 'David Lee'],
      publication_date: '2023-03-10',
      source: 'arXiv',
      url: 'https://arxiv.org/abs/2303.54321',
    },
  ];

  useEffect(() => {
    // Initialize with demo papers
    setPapers(demoPapers);
  }, []);

  const analyzeResearchGaps = async () => {
    if (papers.length === 0) {
      setError('Please add papers to analyze');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiService.analysis.gaps(papers);
      setAnalysisResults(response.data);
    } catch (err) {
      setError(handleApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const generateSummary = async () => {
    if (papers.length === 0) {
      setError('Please add papers to summarize');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await apiService.analysis.summary(papers);
      setSummaryResults(response.data);
    } catch (err) {
      setError(handleApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleAddPaper = () => {
    if (!newPaperUrl.trim()) return;

    // For demo purposes, create a mock paper
    const newPaper = {
      _id: `user-${Date.now()}`,
      title: 'User Added Paper',
      abstract: 'Abstract for user-added paper...',
      authors: ['User Author'],
      publication_date: new Date().toISOString(),
      source: 'User',
      url: newPaperUrl,
    };

    setPapers([...papers, newPaper]);
    setNewPaperUrl('');
    setAddPaperDialog(false);
  };

  const removePaper = (paperId) => {
    setPapers(papers.filter(paper => paper._id !== paperId));
  };

  const exportResults = () => {
    const results = {
      analysis_date: new Date().toISOString(),
      papers_analyzed: papers.length,
      research_gaps: analysisResults,
      summary: summaryResults,
    };

    const dataStr = JSON.stringify(results, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = `research_analysis_${new Date().toISOString().split('T')[0]}.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  return (
    <Box>
      <Typography variant="h2" component="h1" sx={{ mb: 4, textAlign: 'center' }}>
        Research Analysis
      </Typography>

      {/* Papers Section */}
      <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" component="h2">
            Papers for Analysis ({papers.length})
          </Typography>
          <Button
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setAddPaperDialog(true)}
          >
            Add Paper
          </Button>
        </Box>

        <Grid container spacing={2}>
          {papers.map((paper) => (
            <Grid item xs={12} md={6} key={paper._id}>
              <Card variant="outlined" sx={{ height: '100%' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 1 }}>
                    <Typography variant="h6" component="h3" sx={{ flexGrow: 1, pr: 1 }}>
                      {paper.title}
                    </Typography>
                    <IconButton
                      size="small"
                      onClick={() => removePaper(paper._id)}
                      color="error"
                    >
                      <ClearIcon />
                    </IconButton>
                  </Box>
                  
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                    {Array.isArray(paper.authors) ? paper.authors.join(', ') : paper.authors}
                  </Typography>
                  
                  <Typography variant="body2" sx={{ mb: 2 }}>
                    {paper.abstract.length > 150 
                      ? `${paper.abstract.substring(0, 150)}...`
                      : paper.abstract
                    }
                  </Typography>
                  
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Chip label={paper.source} size="small" color="primary" />
                    <Chip 
                      label={new Date(paper.publication_date).getFullYear()} 
                      size="small" 
                      variant="outlined" 
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {papers.length === 0 && (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography variant="body1" color="text.secondary">
              No papers added yet. Click "Add Paper" to start your analysis.
            </Typography>
          </Box>
        )}
      </Paper>

      {/* Analysis Controls */}
      <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
        <Typography variant="h4" component="h2" sx={{ mb: 3 }}>
          Analysis Tools
        </Typography>

        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card sx={{ height: '100%', textAlign: 'center', p: 3 }}>
              <AnalyticsIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
              <Typography variant="h6" sx={{ mb: 2 }}>
                Research Gaps Analysis
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                Identify unexplored research areas and potential opportunities for new investigations.
              </Typography>
              <Button
                variant="contained"
                onClick={analyzeResearchGaps}
                disabled={loading || papers.length === 0}
                fullWidth
              >
                {loading ? 'Analyzing...' : 'Analyze Research Gaps'}
              </Button>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card sx={{ height: '100%', textAlign: 'center', p: 3 }}>
              <AssessmentIcon sx={{ fontSize: 48, color: 'secondary.main', mb: 2 }} />
              <Typography variant="h6" sx={{ mb: 2 }}>
                Literature Summary
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                Generate comprehensive summaries and identify key themes across your paper collection.
              </Typography>
              <Button
                variant="contained"
                color="secondary"
                onClick={generateSummary}
                disabled={loading || papers.length === 0}
                fullWidth
              >
                {loading ? 'Generating...' : 'Generate Summary'}
              </Button>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 4 }}>
          {error}
        </Alert>
      )}

      {/* Research Gaps Results */}
      {analysisResults && (
        <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h4" component="h2">
              Research Gaps Analysis
            </Typography>
            <Button
              startIcon={<DownloadIcon />}
              onClick={exportResults}
              variant="outlined"
            >
              Export Results
            </Button>
          </Box>

          {analysisResults.gaps && analysisResults.gaps.length > 0 && (
            <Accordion defaultExpanded>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box sx={{ display: 'flex', alignItems: 'center' }}>
                  <LightbulbIcon sx={{ mr: 1, color: 'warning.main' }} />
                  <Typography variant="h6">
                    Identified Research Gaps ({analysisResults.gaps.length})
                  </Typography>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <List>
                  {analysisResults.gaps.map((gap, index) => (
                    <React.Fragment key={index}>
                      <ListItem alignItems="flex-start">
                        <ListItemText
                          primary={
                            <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                              {gap.title || `Research Gap ${index + 1}`}
                            </Typography>
                          }
                          secondary={
                            <Box sx={{ mt: 1 }}>
                              <Typography variant="body2" sx={{ mb: 2 }}>
                                {gap.description}
                              </Typography>
                              {gap.potential_impact && (
                                <Typography variant="body2" color="text.secondary">
                                  <strong>Potential Impact:</strong> {gap.potential_impact}
                                </Typography>
                              )}
                              {gap.research_direction && (
                                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                                  <strong>Suggested Direction:</strong> {gap.research_direction}
                                </Typography>
                              )}
                            </Box>
                          }
                        />
                      </ListItem>
                      {index < analysisResults.gaps.length - 1 && <Divider />}
                    </React.Fragment>
                  ))}
                </List>
              </AccordionDetails>
            </Accordion>
          )}

          {analysisResults.themes && (
            <Accordion sx={{ mt: 2 }}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box sx={{ display: 'flex', alignItems: 'center' }}>
                  <TrendingUpIcon sx={{ mr: 1, color: 'success.main' }} />
                  <Typography variant="h6">Common Themes</Typography>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  {analysisResults.themes.map((theme, index) => (
                    <Chip
                      key={index}
                      label={theme}
                      color="primary"
                      variant="outlined"
                    />
                  ))}
                </Box>
              </AccordionDetails>
            </Accordion>
          )}

          {analysisResults.summary && (
            <Accordion sx={{ mt: 2 }}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="h6">Analysis Summary</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <ReactMarkdown>{analysisResults.summary}</ReactMarkdown>
              </AccordionDetails>
            </Accordion>
          )}
        </Paper>
      )}

      {/* Literature Summary Results */}
      {summaryResults && (
        <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
          <Typography variant="h4" component="h2" sx={{ mb: 3 }}>
            Literature Summary
          </Typography>

          {summaryResults.overall_summary && (
            <Accordion defaultExpanded>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="h6">Overall Summary</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <ReactMarkdown>{summaryResults.overall_summary}</ReactMarkdown>
              </AccordionDetails>
            </Accordion>
          )}

          {summaryResults.key_findings && summaryResults.key_findings.length > 0 && (
            <Accordion sx={{ mt: 2 }}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="h6">
                  Key Findings ({summaryResults.key_findings.length})
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <List>
                  {summaryResults.key_findings.map((finding, index) => (
                    <ListItem key={index}>
                      <ListItemText primary={finding} />
                    </ListItem>
                  ))}
                </List>
              </AccordionDetails>
            </Accordion>
          )}

          {summaryResults.methodologies && summaryResults.methodologies.length > 0 && (
            <Accordion sx={{ mt: 2 }}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="h6">Common Methodologies</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  {summaryResults.methodologies.map((method, index) => (
                    <Chip
                      key={index}
                      label={method}
                      color="secondary"
                      variant="outlined"
                    />
                  ))}
                </Box>
              </AccordionDetails>
            </Accordion>
          )}
        </Paper>
      )}

      {/* Loading State */}
      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', py: 4 }}>
          <CircularProgress sx={{ mr: 2 }} />
          <Typography variant="body1">
            Analyzing papers with AI... This may take a few moments.
          </Typography>
        </Box>
      )}

      {/* Add Paper Dialog */}
      <Dialog open={addPaperDialog} onClose={() => setAddPaperDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Add Research Paper</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Paper URL or DOI"
            fullWidth
            variant="outlined"
            value={newPaperUrl}
            onChange={(e) => setNewPaperUrl(e.target.value)}
            placeholder="https://arxiv.org/abs/... or https://pubmed.ncbi.nlm.nih.gov/..."
            sx={{ mt: 2 }}
          />
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            Enter a URL to a research paper from arXiv, PubMed, or other academic sources.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAddPaperDialog(false)}>Cancel</Button>
          <Button onClick={handleAddPaper} variant="contained" disabled={!newPaperUrl.trim()}>
            Add Paper
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Analysis;