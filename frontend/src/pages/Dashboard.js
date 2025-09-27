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
  LinearProgress,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  TrendingUp as TrendingUpIcon,
  Description as DescriptionIcon,
  Search as SearchIcon,
  Analytics as AnalyticsIcon,
  Update as UpdateIcon,
  CheckCircle as CheckCircleIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Area,
  AreaChart,
} from 'recharts';
import { apiService, handleApiError } from '../services/apiService';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [systemHealth, setSystemHealth] = useState(null);
  const [recentActivity, setRecentActivity] = useState([]);

  // Mock data for demonstration
  const mockStats = {
    total_papers: 125430,
    sources: {
      'arXiv': 85420,
      'PubMed': 40010,
    },
    recent_ingestion: {
      last_24h: 234,
      last_7d: 1542,
      last_30d: 6789,
    },
    top_keywords: [
      { keyword: 'machine learning', count: 15420 },
      { keyword: 'deep learning', count: 12340 },
      { keyword: 'neural networks', count: 9876 },
      { keyword: 'artificial intelligence', count: 8765 },
      { keyword: 'computer vision', count: 7654 },
      { keyword: 'natural language processing', count: 6543 },
    ],
    monthly_ingestion: [
      { month: 'Jan', papers: 4500 },
      { month: 'Feb', papers: 5200 },
      { month: 'Mar', papers: 4800 },
      { month: 'Apr', papers: 5500 },
      { month: 'May', papers: 6200 },
      { month: 'Jun', papers: 5800 },
    ],
    search_trends: [
      { date: '2024-01', searches: 1200 },
      { date: '2024-02', searches: 1450 },
      { date: '2024-03', searches: 1680 },
      { date: '2024-04', searches: 1920 },
      { date: '2024-05', searches: 2100 },
      { date: '2024-06', searches: 2350 },
    ],
  };

  const mockHealth = {
    status: 'healthy',
    database: 'connected',
    embedding_service: 'operational',
    api_response_time: 245,
    last_update: new Date().toISOString(),
  };

  const mockActivity = [
    {
      id: 1,
      type: 'search',
      description: 'Semantic search for "machine learning healthcare"',
      timestamp: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
      status: 'completed',
      results: 47,
    },
    {
      id: 2,
      type: 'analysis',
      description: 'Research gap analysis completed for 12 papers',
      timestamp: new Date(Date.now() - 1000 * 60 * 45).toISOString(),
      status: 'completed',
      results: 5,
    },
    {
      id: 3,
      type: 'ingestion',
      description: 'Ingested 150 new papers from arXiv',
      timestamp: new Date(Date.now() - 1000 * 60 * 120).toISOString(),
      status: 'completed',
      results: 150,
    },
    {
      id: 4,
      type: 'embedding',
      description: 'Updated embeddings for 1,200 papers',
      timestamp: new Date(Date.now() - 1000 * 60 * 180).toISOString(),
      status: 'completed',
      results: 1200,
    },
  ];

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    setError(null);

    try {
      // Try to fetch real data first, fallback to mock data
      try {
        const [healthResponse, statsResponse] = await Promise.all([
          apiService.health(),
          apiService.papers.getStats(),
        ]);
        
        setSystemHealth(healthResponse.data);
        setStats(statsResponse.data);
      } catch (apiError) {
        // Use mock data if API is not available
        console.warn('API not available, using mock data:', apiError.message);
        setStats(mockStats);
        setSystemHealth(mockHealth);
      }

      setRecentActivity(mockActivity);
    } catch (err) {
      setError(handleApiError(err));
      // Still show mock data even on error
      setStats(mockStats);
      setSystemHealth(mockHealth);
      setRecentActivity(mockActivity);
    } finally {
      setLoading(false);
    }
  };

  const updateEmbeddings = async () => {
    try {
      setLoading(true);
      await apiService.embeddings.update();
      // Refresh dashboard data after update
      await loadDashboardData();
    } catch (err) {
      setError(handleApiError(err));
    } finally {
      setLoading(false);
    }
  };

  const formatNumber = (num) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / (1000 * 60));
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 60) return `${diffMins} minutes ago`;
    if (diffHours < 24) return `${diffHours} hours ago`;
    return `${diffDays} days ago`;
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed': return <CheckCircleIcon color="success" />;
      case 'error': return <WarningIcon color="error" />;
      default: return <InfoIcon color="info" />;
    }
  };

  const getActivityColor = (type) => {
    switch (type) {
      case 'search': return 'primary';
      case 'analysis': return 'secondary';
      case 'ingestion': return 'success';
      case 'embedding': return 'info';
      default: return 'default';
    }
  };

  const COLORS = ['#1976d2', '#dc004e', '#2e7d32', '#ed6c02', '#9c27b0'];

  if (loading && !stats) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress size={60} />
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h2" component="h1">
          Research Dashboard
        </Typography>
        <Button
          variant="contained"
          startIcon={<UpdateIcon />}
          onClick={updateEmbeddings}
          disabled={loading}
        >
          Update Embeddings
        </Button>
      </Box>

      {error && (
        <Alert severity="warning" sx={{ mb: 4 }}>
          {error} (Showing demo data)
        </Alert>
      )}

      {/* System Health */}
      {systemHealth && (
        <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
          <Typography variant="h5" sx={{ mb: 2 }}>
            System Health
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <Typography variant="h6" color={systemHealth.status === 'healthy' ? 'success.main' : 'error.main'}>
                    {systemHealth.status.toUpperCase()}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Overall Status
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <Typography variant="h6" color="success.main">
                    {systemHealth.database.toUpperCase()}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Database
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <Typography variant="h6" color="success.main">
                    {systemHealth.embedding_service.toUpperCase()}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    AI Services
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <Typography variant="h6">
                    {systemHealth.api_response_time}ms
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Response Time
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Paper>
      )}

      {/* Key Metrics */}
      {stats && (
        <>
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <DescriptionIcon sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                    {formatNumber(stats.total_papers)}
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
                  <TrendingUpIcon sx={{ fontSize: 40, color: 'success.main', mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                    {formatNumber(stats.recent_ingestion.last_24h)}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Added Today
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <SearchIcon sx={{ fontSize: 40, color: 'info.main', mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                    2.3K
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Monthly Searches
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ textAlign: 'center' }}>
                  <AnalyticsIcon sx={{ fontSize: 40, color: 'secondary.main', mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                    {Object.keys(stats.sources).length}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Data Sources
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Charts */}
          <Grid container spacing={3} sx={{ mb: 4 }}>
            {/* Monthly Ingestion Chart */}
            <Grid item xs={12} md={8}>
              <Paper elevation={3} sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Monthly Paper Ingestion
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={stats.monthly_ingestion}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Area 
                      type="monotone" 
                      dataKey="papers" 
                      stroke="#1976d2" 
                      fill="#1976d2" 
                      fillOpacity={0.3}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>

            {/* Data Sources Distribution */}
            <Grid item xs={12} md={4}>
              <Paper elevation={3} sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Data Sources
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={Object.entries(stats.sources).map(([source, count]) => ({
                        name: source,
                        value: count,
                      }))}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      dataKey="value"
                    >
                      {Object.entries(stats.sources).map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <Box sx={{ mt: 2 }}>
                  {Object.entries(stats.sources).map(([source, count], index) => (
                    <Box key={source} sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      <Box
                        sx={{
                          width: 12,
                          height: 12,
                          backgroundColor: COLORS[index % COLORS.length],
                          mr: 1,
                          borderRadius: '50%',
                        }}
                      />
                      <Typography variant="body2">
                        {source}: {formatNumber(count)}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              </Paper>
            </Grid>

            {/* Top Keywords */}
            <Grid item xs={12} md={6}>
              <Paper elevation={3} sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Top Research Keywords
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={stats.top_keywords} layout="horizontal">
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis dataKey="keyword" type="category" width={150} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#1976d2" />
                  </BarChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>

            {/* Search Trends */}
            <Grid item xs={12} md={6}>
              <Paper elevation={3} sx={{ p: 3 }}>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Search Activity Trends
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={stats.search_trends}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Line 
                      type="monotone" 
                      dataKey="searches" 
                      stroke="#dc004e" 
                      strokeWidth={3}
                      dot={{ fill: '#dc004e', strokeWidth: 2, r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Paper>
            </Grid>
          </Grid>

          {/* Recent Activity */}
          <Paper elevation={3} sx={{ p: 3 }}>
            <Typography variant="h6" sx={{ mb: 2 }}>
              Recent Activity
            </Typography>
            <List>
              {recentActivity.map((activity, index) => (
                <React.Fragment key={activity.id}>
                  <ListItem>
                    <ListItemIcon>
                      {getStatusIcon(activity.status)}
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="body1">
                            {activity.description}
                          </Typography>
                          <Chip
                            label={activity.type}
                            size="small"
                            color={getActivityColor(activity.type)}
                            variant="outlined"
                          />
                        </Box>
                      }
                      secondary={
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                          <Typography variant="body2" color="text.secondary">
                            {formatTimestamp(activity.timestamp)}
                          </Typography>
                          {activity.results && (
                            <Typography variant="body2" color="text.secondary">
                              {activity.results} results
                            </Typography>
                          )}
                        </Box>
                      }
                    />
                  </ListItem>
                  {index < recentActivity.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </>
      )}

      {loading && (
        <Box sx={{ mt: 2 }}>
          <LinearProgress />
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1, textAlign: 'center' }}>
            Updating dashboard data...
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default Dashboard;