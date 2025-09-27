import React from 'react';
import {
  Box,
  Typography,
  Button,
  Card,
  CardContent,
  Grid,
  Container,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  Search as SearchIcon,
  Analytics as AnalyticsIcon,
  AutoFixHigh as AIIcon,
  Speed as SpeedIcon,
  TrendingUp as TrendingUpIcon,
  Science as ScienceIcon,
  CheckCircle,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

const Home = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: <SearchIcon sx={{ fontSize: 40, color: 'primary.main' }} />,
      title: 'Intelligent Search',
      description: 'Search through millions of research papers using advanced semantic search powered by AI embeddings.',
      action: () => navigate('/search'),
      buttonText: 'Start Searching',
    },
    {
      icon: <AnalyticsIcon sx={{ fontSize: 40, color: 'secondary.main' }} />,
      title: 'Research Gaps Analysis',
      description: 'Discover unexplored research areas and identify gaps in current literature using LLM-powered analysis.',
      action: () => navigate('/analysis'),
      buttonText: 'Analyze Research',
    },
    {
      icon: <AIIcon sx={{ fontSize: 40, color: 'success.main' }} />,
      title: 'AI-Powered Insights',
      description: 'Get automated paper summaries, trend analysis, and research recommendations tailored to your field.',
      action: () => navigate('/dashboard'),
      buttonText: 'View Dashboard',
    },
  ];

  const benefits = [
    'Reduce manual research time by 70%',
    'Access papers from arXiv and PubMed',
    'Semantic search with AI embeddings',
    'Automated literature review generation',
    'Research gap identification',
    'Real-time paper recommendations',
  ];

  const stats = [
    { label: 'Research Papers', value: '10M+' },
    { label: 'Time Saved', value: '70%' },
    { label: 'Data Sources', value: '2+' },
    { label: 'AI Models', value: '3+' },
  ];

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
          color: 'white',
          py: 8,
          mb: 6,
          borderRadius: 3,
          textAlign: 'center',
        }}
      >
        <Container maxWidth="lg">
          <ScienceIcon sx={{ fontSize: 80, mb: 2, opacity: 0.9 }} />
          <Typography variant="h1" component="h1" gutterBottom sx={{ fontWeight: 700 }}>
            AI Research Assistant
          </Typography>
          <Typography variant="h5" component="h2" sx={{ mb: 4, opacity: 0.9, maxWidth: 800, mx: 'auto' }}>
            Automate your literature reviews and streamline your research process with AI-powered 
            paper discovery, analysis, and insight generation.
          </Typography>
          
          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap', mb: 4 }}>
            <Button
              variant="contained"
              size="large"
              onClick={() => navigate('/search')}
              sx={{
                backgroundColor: 'white',
                color: 'primary.main',
                '&:hover': { backgroundColor: 'grey.100' },
                px: 4,
                py: 1.5,
                fontSize: '1.1rem',
              }}
            >
              Start Research
            </Button>
            <Button
              variant="outlined"
              size="large"
              onClick={() => navigate('/dashboard')}
              sx={{
                borderColor: 'white',
                color: 'white',
                '&:hover': { borderColor: 'grey.200', backgroundColor: 'rgba(255,255,255,0.1)' },
                px: 4,
                py: 1.5,
                fontSize: '1.1rem',
              }}
            >
              View Dashboard
            </Button>
          </Box>

          {/* Stats */}
          <Grid container spacing={3} sx={{ mt: 2 }}>
            {stats.map((stat, index) => (
              <Grid item xs={6} md={3} key={index}>
                <Box sx={{ textAlign: 'center' }}>
                  <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                    {stat.value}
                  </Typography>
                  <Typography variant="body1" sx={{ opacity: 0.9 }}>
                    {stat.label}
                  </Typography>
                </Box>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      <Container maxWidth="lg">
        {/* Features Section */}
        <Box sx={{ mb: 8 }}>
          <Typography variant="h2" component="h2" sx={{ textAlign: 'center', mb: 6 }}>
            Powerful Research Tools
          </Typography>
          
          <Grid container spacing={4}>
            {features.map((feature, index) => (
              <Grid item xs={12} md={4} key={index}>
                <Card
                  sx={{
                    height: '100%',
                    display: 'flex',
                    flexDirection: 'column',
                    transition: 'transform 0.2s, box-shadow 0.2s',
                    '&:hover': {
                      transform: 'translateY(-4px)',
                      boxShadow: '0 8px 24px rgba(0,0,0,0.12)',
                    },
                  }}
                >
                  <CardContent sx={{ flexGrow: 1, textAlign: 'center', p: 4 }}>
                    {feature.icon}
                    <Typography variant="h5" component="h3" sx={{ mt: 2, mb: 2, fontWeight: 600 }}>
                      {feature.title}
                    </Typography>
                    <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
                      {feature.description}
                    </Typography>
                    <Button
                      variant="contained"
                      onClick={feature.action}
                      sx={{ mt: 'auto' }}
                    >
                      {feature.buttonText}
                    </Button>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* Benefits Section */}
        <Grid container spacing={6} sx={{ mb: 8 }}>
          <Grid item xs={12} md={6}>
            <Typography variant="h3" component="h3" sx={{ mb: 3, fontWeight: 600 }}>
              Why Choose Our AI Assistant?
            </Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 4, fontSize: '1.1rem' }}>
              Our advanced AI research assistant combines cutting-edge natural language processing 
              with comprehensive academic databases to revolutionize how you conduct literature reviews.
            </Typography>
            
            <List>
              {benefits.map((benefit, index) => (
                <ListItem key={index} sx={{ pl: 0 }}>
                  <ListItemIcon>
                    <CheckCircle color="success" />
                  </ListItemIcon>
                  <ListItemText 
                    primary={benefit}
                    primaryTypographyProps={{ fontSize: '1.1rem' }}
                  />
                </ListItem>
              ))}
            </List>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card sx={{ p: 4, background: 'linear-gradient(135deg, #f5f5f5 0%, #e3f2fd 100%)' }}>
              <Typography variant="h4" component="h4" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
                How It Works
              </Typography>
              
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="1" color="primary" sx={{ fontWeight: 600 }} />
                  <Typography variant="body1">
                    Enter your research query or upload existing papers
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="2" color="primary" sx={{ fontWeight: 600 }} />
                  <Typography variant="body1">
                    AI searches and analyzes millions of research papers
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="3" color="primary" sx={{ fontWeight: 600 }} />
                  <Typography variant="body1">
                    Get summaries, research gaps, and recommendations
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="4" color="primary" sx={{ fontWeight: 600 }} />
                  <Typography variant="body1">
                    Export results and continue your research efficiently
                  </Typography>
                </Box>
              </Box>
            </Card>
          </Grid>
        </Grid>

        {/* CTA Section */}
        <Box
          sx={{
            textAlign: 'center',
            py: 6,
            background: 'linear-gradient(135deg, #fff 0%, #f8f9fa 100%)',
            borderRadius: 3,
            border: '1px solid #e0e0e0',
          }}
        >
          <Typography variant="h3" component="h3" sx={{ mb: 2, fontWeight: 600 }}>
            Ready to Transform Your Research?
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ mb: 4, fontSize: '1.1rem' }}>
            Join researchers worldwide who are saving time and discovering insights with AI-powered literature reviews.
          </Typography>
          <Button
            variant="contained"
            size="large"
            onClick={() => navigate('/search')}
            sx={{ px: 4, py: 1.5, fontSize: '1.1rem' }}
          >
            Get Started Now
          </Button>
        </Box>
      </Container>
    </Box>
  );
};

export default Home;