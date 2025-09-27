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
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Chip,
  IconButton,
  Tooltip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Tabs,
  Tab,
} from '@mui/material';
import {
  Description as DescriptionIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  OpenInNew as OpenIcon,
  Download as DownloadIcon,
  CloudUpload as UploadIcon,
  Refresh as RefreshIcon,
  FilterList as FilterIcon,
} from '@mui/icons-material';
import { apiService, handleApiError, formatSearchResults } from '../services/apiService';

const Papers = () => {
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [totalCount, setTotalCount] = useState(0);
  const [tabValue, setTabValue] = useState(0);

  // Ingestion dialog state
  const [ingestionDialog, setIngestionDialog] = useState(false);
  const [ingestionSource, setIngestionSource] = useState('arxiv');
  const [ingestionQuery, setIngestionQuery] = useState('');
  const [maxPapers, setMaxPapers] = useState(100);
  const [ingestionLoading, setIngestionLoading] = useState(false);

  // Filters
  const [sourceFilter, setSourceFilter] = useState('all');
  const [yearFilter, setYearFilter] = useState('all');

  // Stats
  const [stats, setStats] = useState(null);

  useEffect(() => {
    loadPapers();
    loadStats();
  }, [page, rowsPerPage, sourceFilter, yearFilter]);

  const loadPapers = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiService.papers.getAll(rowsPerPage, page * rowsPerPage);
      const formattedPapers = formatSearchResults(response.data.papers || []);
      setPapers(formattedPapers);
      setTotalCount(response.data.total || formattedPapers.length);
    } catch (err) {
      // Use mock data if API is not available
      const mockPapers = generateMockPapers();
      setPapers(mockPapers.slice(page * rowsPerPage, (page + 1) * rowsPerPage));
      setTotalCount(mockPapers.length);
      setError('API not available, showing demo data');
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const response = await apiService.papers.getStats();
      setStats(response.data);
    } catch (err) {
      // Mock stats
      setStats({
        total_papers: 125430,
        sources: { 'arXiv': 85420, 'PubMed': 40010 },
        recent_additions: 234,
        last_updated: new Date().toISOString(),
      });
    }
  };

  const generateMockPapers = () => {
    const mockData = [];
    const sources = ['arXiv', 'PubMed'];
    const topics = [
      'Machine Learning',
      'Deep Learning',
      'Computer Vision',
      'Natural Language Processing',
      'Robotics',
      'Artificial Intelligence',
      'Data Science',
      'Neural Networks',
      'Bioinformatics',
      'Healthcare AI',
    ];

    for (let i = 0; i < 50; i++) {
      const topic = topics[Math.floor(Math.random() * topics.length)];
      const source = sources[Math.floor(Math.random() * sources.length)];
      const year = 2020 + Math.floor(Math.random() * 4);
      
      mockData.push({
        _id: `mock-${i}`,
        title: `${topic} Applications in Modern Research: A Comprehensive Study ${i + 1}`,
        abstract: `This paper presents a comprehensive analysis of ${topic.toLowerCase()} methodologies and their applications in various domains. We explore novel approaches and demonstrate significant improvements over existing methods through extensive experimentation and validation.`,
        authors: [`Author ${i + 1}`, `Co-Author ${i + 1}`],
        publication_date: `${year}-${String(Math.floor(Math.random() * 12) + 1).padStart(2, '0')}-${String(Math.floor(Math.random() * 28) + 1).padStart(2, '0')}T00:00:00Z`,
        source: source,
        url: source === 'arXiv' 
          ? `https://arxiv.org/abs/${year}.${String(i + 1).padStart(5, '0')}` 
          : `https://pubmed.ncbi.nlm.nih.gov/${12345678 + i}`,
        keywords: [topic.toLowerCase(), 'research', 'analysis'],
        citation_count: Math.floor(Math.random() * 500),
        formatted_date: new Date(`${year}-${String(Math.floor(Math.random() * 12) + 1).padStart(2, '0')}-01`).toLocaleDateString(),
        formatted_authors: [`Author ${i + 1}`, `Co-Author ${i + 1}`].join(', '),
        short_abstract: `This paper presents a comprehensive analysis of ${topic.toLowerCase()} methodologies...`,
      });
    }

    return mockData;
  };

  const handleIngestPapers = async () => {
    if (!ingestionQuery.trim()) {
      setError('Please enter a search query');
      return;
    }

    setIngestionLoading(true);
    setError(null);

    try {
      const response = await apiService.ingestion.ingestPapers(
        ingestionSource,
        ingestionQuery,
        maxPapers
      );
      
      setIngestionDialog(false);
      setIngestionQuery('');
      
      // Refresh papers list
      await loadPapers();
      await loadStats();
      
      // Show success message
      setError(null);
      // You might want to show a success snackbar here
      
    } catch (err) {
      setError(handleApiError(err));
    } finally {
      setIngestionLoading(false);
    }
  };

  const handleDeletePaper = async (paperId) => {
    try {
      await apiService.papers.delete(paperId);
      await loadPapers();
      await loadStats();
    } catch (err) {
      setError(handleApiError(err));
    }
  };

  const handleChangePage = (event, newPage) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  };

  const exportPapers = () => {
    const exportData = papers.map(paper => ({
      title: paper.title,
      authors: paper.formatted_authors,
      abstract: paper.abstract,
      publication_date: paper.publication_date,
      source: paper.source,
      url: paper.url,
      keywords: paper.keywords,
    }));

    const dataStr = JSON.stringify(exportData, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = `research_papers_${new Date().toISOString().split('T')[0]}.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h2" component="h1">
          Research Papers
        </Typography>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={loadPapers}
            disabled={loading}
          >
            Refresh
          </Button>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => setIngestionDialog(true)}
          >
            Ingest Papers
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity={error.includes('demo data') ? 'info' : 'error'} sx={{ mb: 4 }}>
          {error}
        </Alert>
      )}

      {/* Stats Cards */}
      {stats && (
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <DescriptionIcon sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                  {stats.total_papers?.toLocaleString() || '0'}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Total Papers
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'success.main' }}>
                  {stats.recent_additions || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Added Recently
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'info.main' }}>
                  {Object.keys(stats.sources || {}).length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Data Sources
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="body1" sx={{ fontWeight: 'bold' }}>
                  {stats.last_updated 
                    ? new Date(stats.last_updated).toLocaleDateString()
                    : 'Unknown'
                  }
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Last Updated
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Filters and Actions */}
      <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h6">
            Paper Collection
          </Typography>
          <Button
            startIcon={<DownloadIcon />}
            onClick={exportPapers}
            variant="outlined"
            disabled={papers.length === 0}
          >
            Export
          </Button>
        </Box>

        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Source</InputLabel>
              <Select
                value={sourceFilter}
                onChange={(e) => setSourceFilter(e.target.value)}
                label="Source"
              >
                <MenuItem value="all">All Sources</MenuItem>
                <MenuItem value="arXiv">arXiv</MenuItem>
                <MenuItem value="PubMed">PubMed</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Year</InputLabel>
              <Select
                value={yearFilter}
                onChange={(e) => setYearFilter(e.target.value)}
                label="Year"
              >
                <MenuItem value="all">All Years</MenuItem>
                <MenuItem value="2024">2024</MenuItem>
                <MenuItem value="2023">2023</MenuItem>
                <MenuItem value="2022">2022</MenuItem>
                <MenuItem value="2021">2021</MenuItem>
                <MenuItem value="2020">2020</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>

        {/* Papers Table */}
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Title</TableCell>
                <TableCell>Authors</TableCell>
                <TableCell>Source</TableCell>
                <TableCell>Date</TableCell>
                <TableCell>Citations</TableCell>
                <TableCell align="right">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={6} align="center">
                    <CircularProgress />
                  </TableCell>
                </TableRow>
              ) : papers.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} align="center">
                    <Typography variant="body1" color="text.secondary">
                      No papers found
                    </Typography>
                  </TableCell>
                </TableRow>
              ) : (
                papers.map((paper) => (
                  <TableRow key={paper._id} hover>
                    <TableCell>
                      <Box>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                          {paper.title.length > 80 
                            ? `${paper.title.substring(0, 80)}...` 
                            : paper.title
                          }
                        </Typography>
                        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                          {paper.short_abstract}
                        </Typography>
                        {paper.keywords && paper.keywords.length > 0 && (
                          <Box sx={{ mt: 1, display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                            {paper.keywords.slice(0, 3).map((keyword, index) => (
                              <Chip key={index} label={keyword} size="small" variant="outlined" />
                            ))}
                          </Box>
                        )}
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {paper.formatted_authors.length > 50
                          ? `${paper.formatted_authors.substring(0, 50)}...`
                          : paper.formatted_authors
                        }
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={paper.source} 
                        size="small" 
                        color={paper.source === 'arXiv' ? 'primary' : 'secondary'}
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {paper.formatted_date}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {paper.citation_count || 'N/A'}
                      </Typography>
                    </TableCell>
                    <TableCell align="right">
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        {paper.url && (
                          <Tooltip title="Open paper">
                            <IconButton
                              size="small"
                              onClick={() => window.open(paper.url, '_blank')}
                            >
                              <OpenIcon />
                            </IconButton>
                          </Tooltip>
                        )}
                        <Tooltip title="Delete paper">
                          <IconButton
                            size="small"
                            color="error"
                            onClick={() => handleDeletePaper(paper._id)}
                          >
                            <DeleteIcon />
                          </IconButton>
                        </Tooltip>
                      </Box>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>

        <TablePagination
          rowsPerPageOptions={[5, 10, 25, 50]}
          component="div"
          count={totalCount}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={handleChangePage}
          onRowsPerPageChange={handleChangeRowsPerPage}
        />
      </Paper>

      {/* Ingestion Dialog */}
      <Dialog open={ingestionDialog} onClose={() => setIngestionDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Ingest Research Papers</DialogTitle>
        <DialogContent>
          <Grid container spacing={3} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <FormControl fullWidth>
                <InputLabel>Data Source</InputLabel>
                <Select
                  value={ingestionSource}
                  onChange={(e) => setIngestionSource(e.target.value)}
                  label="Data Source"
                >
                  <MenuItem value="arxiv">arXiv</MenuItem>
                  <MenuItem value="pubmed">PubMed</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Search Query"
                placeholder="e.g., machine learning, healthcare AI, neural networks"
                value={ingestionQuery}
                onChange={(e) => setIngestionQuery(e.target.value)}
                multiline
                rows={2}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Maximum Papers"
                type="number"
                value={maxPapers}
                onChange={(e) => setMaxPapers(parseInt(e.target.value))}
                inputProps={{ min: 1, max: 1000 }}
              />
            </Grid>
          </Grid>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            This will search and download papers from the selected source based on your query.
            The process may take several minutes depending on the number of papers.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setIngestionDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleIngestPapers} 
            variant="contained"
            disabled={ingestionLoading || !ingestionQuery.trim()}
            startIcon={ingestionLoading ? <CircularProgress size={20} /> : <UploadIcon />}
          >
            {ingestionLoading ? 'Ingesting...' : 'Start Ingestion'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Papers;