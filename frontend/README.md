# AI Research Assistant - React Frontend

This is the React frontend for the AI-powered research assistant application.

## Features

- **Modern React Interface**: Built with React 18, Material-UI, and React Router
- **Intelligent Search**: Multiple search modes (semantic, keyword, hybrid)
- **Research Analysis**: AI-powered research gap analysis and literature summarization
- **Interactive Dashboard**: Real-time statistics and system health monitoring
- **Paper Management**: Browse, filter, and manage research papers
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Technologies Used

- **React 18** - Modern React with hooks and concurrent features
- **Material-UI (MUI)** - Comprehensive React component library
- **React Router** - Client-side routing
- **Recharts** - Beautiful and composable charts
- **Axios** - HTTP client for API communication
- **Styled Components** - CSS-in-JS styling
- **React Markdown** - Markdown rendering

## Getting Started

### Prerequisites

- Node.js 16+ and npm
- Backend API server running on port 5000

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
# Copy .env file and adjust if needed
# REACT_APP_API_URL=http://localhost:5000/api
```

3. Start the development server:
```bash
npm start
```

The application will open at `http://localhost:3000`.

## Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm eject` - Eject from Create React App (not recommended)

## Project Structure

```
src/
├── components/          # Reusable React components
│   └── layout/         # Layout components (Navbar, etc.)
├── pages/              # Page components
│   ├── Home.js         # Landing page
│   ├── Search.js       # Search interface
│   ├── Analysis.js     # Research analysis tools
│   ├── Dashboard.js    # Statistics dashboard
│   └── Papers.js       # Paper management
├── services/           # API services
│   └── apiService.js   # Centralized API communication
├── App.js              # Main app component
├── index.js            # Application entry point
└── index.css           # Global styles
```

## Key Components

### Search Page
- Multi-mode search (semantic, keyword, hybrid)
- Advanced search options
- Real-time results with relevance scoring
- Search history and bookmarking

### Analysis Page
- Research gap identification
- Literature summarization
- Paper collection management
- Export functionality

### Dashboard
- System health monitoring
- Paper ingestion statistics
- Search trends and analytics
- Recent activity tracking

### Papers Page
- Browse paper collection
- Filter and sort options
- Bulk operations
- Paper ingestion interface

## API Integration

The frontend communicates with the Flask backend through a centralized API service (`apiService.js`) that handles:

- Authentication and error handling
- Request/response transformation
- Mock data fallback for development
- Loading states and error management

## Responsive Design

The interface adapts to different screen sizes:
- **Desktop**: Full feature set with side-by-side layouts
- **Tablet**: Adjusted layouts with stacked components
- **Mobile**: Collapsible navigation and single-column layouts

## Development Notes

### Mock Data
The application includes comprehensive mock data for development and demonstration purposes. This allows the frontend to function even when the backend API is not available.

### Error Handling
Robust error handling with user-friendly messages and graceful degradation to mock data when API endpoints are unavailable.

### Performance
- Lazy loading for large datasets
- Pagination for paper lists
- Debounced search inputs
- Optimized re-renders with React hooks

## Building for Production

```bash
npm run build
```

This creates an optimized production build in the `build/` directory.

## Environment Variables

- `REACT_APP_API_URL` - Backend API base URL
- `REACT_APP_ENABLE_MOCK_DATA` - Enable mock data fallback
- `REACT_APP_DEFAULT_SEARCH_LIMIT` - Default search result limit

## Contributing

1. Follow React best practices and hooks patterns
2. Use Material-UI components consistently
3. Maintain responsive design principles
4. Add proper error handling and loading states
5. Update mock data when adding new features