import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:5000/api',
  timeout: 30000, // 30 seconds timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth tokens here if needed
    // const token = localStorage.getItem('authToken');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data);
    } else if (error.request) {
      // Request made but no response
      console.error('Network Error:', error.request);
    } else {
      // Something else happened
      console.error('Error:', error.message);
    }
    return Promise.reject(error);
  }
);

// API service functions
export const apiService = {
  // Health check
  health: () => api.get('/health'),

  // Search endpoints
  search: {
    papers: (query, max_results = 10, search_type = 'hybrid') =>
      api.post('/search', { query, max_results, search_type }),
    
    diverse: (query, max_results = 10, diversity_factor = 0.5) =>
      api.post('/search/diverse', { query, max_results, diversity_factor }),
  },

  // Analysis endpoints
  analysis: {
    gaps: (query, max_papers = 50) => api.post('/analyze/gaps', { query, max_papers }),
    
    summary: (query, max_papers = 20) => api.post('/analyze/summary', { query, max_papers }),
  },

  // Ingestion endpoints
  ingestion: {
    status: () => api.get('/ingest/status'),
    
    ingestPapers: (domains, max_papers_per_domain = 100, days_back = 30) =>
      api.post('/ingest/papers', { domains, max_papers_per_domain, days_back }),
  },

  // Embedding endpoints
  embeddings: {
    update: (limit = 1000, batch_size = 32) => 
      api.post('/embeddings/update', { limit, batch_size }),
    
    stats: () => api.get('/embeddings/stats'),
  },

  // Paper management endpoints
  papers: {
    get: (paper_id) => api.get(`/papers/${paper_id}`),
    
    recent: (days = 7, limit = 50) => 
      api.get(`/papers/recent?days=${days}&limit=${limit}`),
  },
  
  // Query management endpoints
  queries: {
    gaps: (query_id) => api.get(`/queries/${query_id}/gaps`),
  },
};

// Utility functions
export const handleApiError = (error) => {
  if (error.response) {
    const { status, data } = error.response;
    switch (status) {
      case 400:
        return `Bad Request: ${data.error || 'Invalid request'}`;
      case 404:
        return `Not Found: ${data.error || 'Resource not found'}`;
      case 500:
        return `Server Error: ${data.error || 'Internal server error'}`;
      default:
        return `Error (${status}): ${data.error || 'Unknown error'}`;
    }
  } else if (error.request) {
    return 'Network Error: Unable to connect to the server';
  } else {
    return `Error: ${error.message}`;
  }
};

export const formatSearchResults = (results) => {
  return results.map(paper => ({
    ...paper,
    // Format publication date
    formatted_date: paper.publication_date 
      ? new Date(paper.publication_date).toLocaleDateString()
      : 'Unknown',
    
    // Truncate abstract for display
    short_abstract: paper.abstract 
      ? paper.abstract.length > 300 
        ? paper.abstract.substring(0, 300) + '...'
        : paper.abstract
      : 'No abstract available',
    
    // Format authors
    formatted_authors: paper.authors 
      ? Array.isArray(paper.authors) 
        ? paper.authors.join(', ')
        : paper.authors
      : 'Unknown authors',
  }));
};

export const validateSearchQuery = (query) => {
  if (!query || query.trim().length === 0) {
    return 'Search query cannot be empty';
  }
  if (query.length > 500) {
    return 'Search query is too long (max 500 characters)';
  }
  return null;
};

export default api;