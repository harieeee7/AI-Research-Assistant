import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  TextField,
  Button,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Tabs,
  Tab,
  Alert,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Search as SearchIcon,
  BookmarkBorder as BookmarkIcon,
  OpenInNew as OpenIcon,
  FilterList as FilterIcon,
  Clear as ClearIcon,
} from '@mui/icons-material';
import { apiService, handleApiError, formatSearchResults, validateSearchQuery } from '../services/apiService';

const Search = () => {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState(0); // 0: semantic, 1: keyword, 2: hybrid
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searchHistory, setSearchHistory] = useState([]);
  
  // Advanced search options
  const [limit, setLimit] = useState(10);
  const [semanticWeight, setSemanticWeight] = useState(0.7);
  const [searchFields, setSearchFields] = useState('all');
  const [showAdvanced, setShowAdvanced] = useState(false);

  // Search statistics
  const [searchStats, setSearchStats] = useState(null);

  useEffect(() => {
    // Load search history from localStorage
    const history = localStorage.getItem('searchHistory');
    if (history) {
      setSearchHistory(JSON.parse(history));
    }
  }, []);

  const handleSearch = async () => {
    const validationError = validateSearchQuery(query);
    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    setError(null);
    setResults([]);

    try {
      const startTime = Date.now();
      let response;
      const searchParams = {
        query: query.trim(),
        limit,
        fields: searchFields === 'all' ? null : [searchFields],
      };

      const searchTypeMap = ['semantic', 'keyword', 'hybrid'];
      response = await apiService.search.papers(
        searchParams.query,
        searchParams.limit,
        searchTypeMap[searchType]
      );

      const endTime = Date.now();
      const searchTime = (endTime - startTime) / 1000;

      const formattedResults = formatSearchResults(response.data.results || []);
      setResults(formattedResults);
      
      setSearchStats({
        count: formattedResults.length,
        time: searchTime,
        query: query,
        type: ['Semantic', 'Keyword', 'Hybrid'][searchType],
      });

      // Add to search history
      const newHistoryItem = {
        query: query.trim(),
        type: ['semantic', 'keyword', 'hybrid'][searchType],
        timestamp: new Date().toISOString(),
        resultCount: formattedResults.length,
      };

      const updatedHistory = [newHistoryItem, ...searchHistory.slice(0, 9)]; // Keep last 10 searches
      setSearchHistory(updatedHistory);
      localStorage.setItem('searchHistory', JSON.stringify(updatedHistory));

    } catch (err) {
      setError(handleApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter') {
      handleSearch();
    }
  };

  const clearSearch = () => {
    setQuery('');
    setResults([]);
    setError(null);
    setSearchStats(null);
  };

  const searchTypeLabels = ['Semantic Search', 'Keyword Search', 'Hybrid Search'];
  const searchTypeDescriptions = [
    'AI-powered semantic understanding for contextual results',
    'Traditional keyword matching for exact term searches',
    'Combined approach balancing semantic and keyword matching',
  ];

  return (
    <Box>
      <Typography variant="h2" component="h1" sx={{ mb: 4, textAlign: 'center' }}>
        Research Paper Search
      </Typography>

      {/* Search Interface */}
      <Paper elevation={3} sx={{ p: 4, mb: 4 }}>
        {/* Search Type Tabs */}
        <Tabs
          value={searchType}
          onChange={(e, newValue) => setSearchType(newValue)}
          sx={{ mb: 3 }}
          variant="fullWidth"
        >
          {searchTypeLabels.map((label, index) => (
            <Tab key={index} label={label} />
          ))}
        </Tabs>

        <Typography variant="body2" color="text.secondary" sx={{ mb: 3, textAlign: 'center' }}>
          {searchTypeDescriptions[searchType]}
        </Typography>

        {/* Main Search Bar */}
        <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
          <TextField
            fullWidth
            variant="outlined"
            placeholder="Enter your research query (e.g., 'machine learning in healthcare', 'CRISPR gene editing')"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading}
            InputProps={{
              endAdornment: query && (
                <IconButton onClick={clearSearch} size="small">
                  <ClearIcon />
                </IconButton>
              ),
            }}
          />
          <Button
            variant="contained"
            size="large"
            onClick={handleSearch}
            disabled={loading || !query.trim()}
            startIcon={loading ? <CircularProgress size={20} /> : <SearchIcon />}
            sx={{ minWidth: 120 }}
          >
            {loading ? 'Searching...' : 'Search'}
          </Button>
        </Box>

        {/* Advanced Options */}
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Button
            startIcon={<FilterIcon />}
            onClick={() => setShowAdvanced(!showAdvanced)}
            color="primary"
            variant="text"
          >
            Advanced Options
          </Button>

          {searchStats && (
            <Typography variant="body2" color="text.secondary">
              Found {searchStats.count} results in {searchStats.time.toFixed(2)}s using {searchStats.type} search
            </Typography>
          )}
        </Box>

        {/* Advanced Search Options */}
        {showAdvanced && (
          <Accordion expanded sx={{ mt: 2 }}>
            <AccordionSummary>
              <Typography variant="subtitle1">Advanced Search Settings</Typography>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12} md={4}>
                  <FormControl fullWidth>
                    <InputLabel>Search Fields</InputLabel>
                    <Select
                      value={searchFields}
                      onChange={(e) => setSearchFields(e.target.value)}
                      label="Search Fields"
                    >
                      <MenuItem value="all">All Fields</MenuItem>
                      <MenuItem value="title">Title Only</MenuItem>
                      <MenuItem value="abstract">Abstract Only</MenuItem>
                      <MenuItem value="authors">Authors Only</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12} md={4}>
                  <Typography gutterBottom>Results Limit: {limit}</Typography>
                  <Slider
                    value={limit}
                    onChange={(e, newValue) => setLimit(newValue)}
                    min={5}
                    max={50}
                    step={5}
                    marks={[
                      { value: 5, label: '5' },
                      { value: 25, label: '25' },
                      { value: 50, label: '50' },
                    ]}
                  />
                </Grid>

                {searchType === 2 && (
                  <Grid item xs={12} md={4}>
                    <Typography gutterBottom>
                      Semantic Weight: {(semanticWeight * 100).toFixed(0)}%
                    </Typography>
                    <Slider
                      value={semanticWeight}
                      onChange={(e, newValue) => setSemanticWeight(newValue)}
                      min={0}
                      max={1}
                      step={0.1}
                      marks={[
                        { value: 0, label: 'Keyword' },
                        { value: 0.5, label: '50/50' },
                        { value: 1, label: 'Semantic' },
                      ]}
                    />
                  </Grid>
                )}
              </Grid>
            </AccordionDetails>
          </Accordion>
        )}
      </Paper>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 4 }}>
          {error}
        </Alert>
      )}

      {/* Search Results */}
      {results.length > 0 && (
        <Box>
          <Typography variant="h4" component="h2" sx={{ mb: 3 }}>
            Search Results
          </Typography>

          <Grid container spacing={3}>
            {results.map((paper, index) => (
              <Grid item xs={12} key={paper._id || index}>
                <Card sx={{ '&:hover': { boxShadow: 6 } }}>
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
                      <Typography variant="h6" component="h3" sx={{ flexGrow: 1, pr: 2 }}>
                        {paper.title}
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        <Tooltip title="Bookmark paper">
                          <IconButton size="small">
                            <BookmarkIcon />
                          </IconButton>
                        </Tooltip>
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
                      </Box>
                    </Box>

                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {paper.formatted_authors} • {paper.formatted_date}
                      {paper.journal && ` • ${paper.journal}`}
                    </Typography>

                    <Typography variant="body1" sx={{ mb: 2 }}>
                      {paper.short_abstract}
                    </Typography>

                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 2 }}>
                      {paper.source && (
                        <Chip label={paper.source} size="small" color="primary" />
                      )}
                      {paper.similarity_score && (
                        <Chip
                          label={`${(paper.similarity_score * 100).toFixed(1)}% match`}
                          size="small"
                          color="secondary"
                        />
                      )}
                      {paper.citation_count && (
                        <Chip
                          label={`${paper.citation_count} citations`}
                          size="small"
                          variant="outlined"
                        />
                      )}
                    </Box>

                    {paper.keywords && paper.keywords.length > 0 && (
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          Keywords: {paper.keywords.join(', ')}
                        </Typography>
                      </Box>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {/* Search History */}
      {searchHistory.length > 0 && !loading && (
        <Paper elevation={1} sx={{ p: 3, mt: 4 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Recent Searches
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {searchHistory.slice(0, 5).map((item, index) => (
              <Chip
                key={index}
                label={`${item.query} (${item.resultCount} results)`}
                onClick={() => {
                  setQuery(item.query);
                  setSearchType(['semantic', 'keyword', 'hybrid'].indexOf(item.type));
                }}
                variant="outlined"
                size="small"
              />
            ))}
          </Box>
        </Paper>
      )}

      {/* Loading State */}
      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <CircularProgress size={40} />
        </Box>
      )}

      {/* Empty State */}
      {!loading && results.length === 0 && query && !error && (
        <Paper elevation={1} sx={{ p: 6, textAlign: 'center', mt: 4 }}>
          <SearchIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            No results found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your search query or using different search types
          </Typography>
        </Paper>
      )}
    </Box>
  );
};

export default Search;