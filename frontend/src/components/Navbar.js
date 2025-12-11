import React from 'react';
import { AppBar, Toolbar, Typography, Tabs, Tab } from '@mui/material';
import { useNavigate, useLocation } from 'react-router-dom';
import HomeIcon from '@mui/icons-material/Home';
import AnalyticsIcon from '@mui/icons-material/Analytics';
import BarChartIcon from '@mui/icons-material/BarChart';
import InsightsIcon from '@mui/icons-material/Insights';

function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  
  const getTabValue = () => {
    if (location.pathname === '/') return 0;
    if (location.pathname === '/analysis') return 1;
    if (location.pathname === '/visualizations') return 2;
    if (location.pathname === '/results') return 3;
    return 0;
  };

  const handleTabChange = (event, newValue) => {
    if (newValue === 0) navigate('/');
    else if (newValue === 1) navigate('/analysis');
    else if (newValue === 2) navigate('/visualizations');
    else if (newValue === 3) navigate('/results');
  };

  return (
    <AppBar position="static" elevation={3} sx={{ 
      background: 'linear-gradient(135deg, #7b1fa2 0%, #9c27b0 100%)',
      boxShadow: '0 4px 20px 0 rgba(156, 39, 176, 0.3)'
    }}>
      <Toolbar>
        <Typography variant="h6" component="div" sx={{ flexGrow: 0, mr: 4, fontWeight: 700 }}>
          Canadian Housing Affordability Analysis
        </Typography>
        <Tabs
          value={getTabValue()}
          onChange={handleTabChange}
          textColor="inherit"
          indicatorColor="secondary"
          sx={{ flexGrow: 1 }}
        >
          <Tab icon={<HomeIcon />} iconPosition="start" label="Dashboard" />
          <Tab icon={<AnalyticsIcon />} iconPosition="start" label="Statistical Analysis" />
          <Tab icon={<BarChartIcon />} iconPosition="start" label="Visualizations" />
          <Tab icon={<InsightsIcon />} iconPosition="start" label="Results & Insights" />
        </Tabs>
      </Toolbar>
    </AppBar>
  );
}

export default Navbar;

