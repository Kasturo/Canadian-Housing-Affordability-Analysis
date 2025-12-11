import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [temporalTrends, setTemporalTrends] = useState(null);
  const [priceDistribution, setPriceDistribution] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [overviewRes, trendsRes, distRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/data/overview`),
        axios.get(`${API_BASE_URL}/visualizations/temporal-trends?metric=average_price`),
        axios.get(`${API_BASE_URL}/visualizations/price-distribution`),
      ]);

      setOverview(overviewRes.data);
      setTemporalTrends(trendsRes.data);
      setPriceDistribution(distRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to load dashboard data. Make sure the backend server is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  if (error) {
    return (
      <Container>
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      </Container>
    );
  }

  const trendsData = temporalTrends?.years?.map((year, idx) => ({
    year,
    value: temporalTrends.values[idx],
  })) || [];

  const distributionData = priceDistribution?.histogram?.bins?.slice(0, -1).map((bin, idx) => ({
    price: Math.round(bin),
    count: priceDistribution.histogram.counts[idx],
  })) || [];

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Box sx={{ 
        mb: 4, 
        background: 'linear-gradient(135deg, #9c27b0 0%, #ba68c8 100%)',
        borderRadius: 3,
        p: 3,
        color: 'white',
        boxShadow: '0 8px 32px rgba(156, 39, 176, 0.3)'
      }}>
        <Typography variant="h3" component="h1" gutterBottom sx={{ fontWeight: 700 }}>
          Dashboard Overview
        </Typography>
        <Typography variant="subtitle1" sx={{ opacity: 0.9 }}>
          Canadian Housing Market Analysis & Insights
        </Typography>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12} sm={6} md={3}>
          <Card 
            elevation={0}
            sx={{ 
              background: 'linear-gradient(135deg, #7b1fa2 0%, #9c27b0 100%)',
              color: 'white',
              borderRadius: 3,
              transition: 'transform 0.3s, box-shadow 0.3s',
              '&:hover': {
                transform: 'translateY(-8px)',
                boxShadow: '0 12px 40px rgba(156, 39, 176, 0.4)'
              }
            }}
          >
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ opacity: 0.9, fontSize: '0.9rem' }}>
                Housing Price Records
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 700 }}>
                {overview?.housing_prices_records?.toLocaleString() || 'N/A'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card 
            elevation={0}
            sx={{ 
              background: 'linear-gradient(135deg, #ba68c8 0%, #ce93d8 100%)',
              color: 'white',
              borderRadius: 3,
              transition: 'transform 0.3s, box-shadow 0.3s',
              '&:hover': {
                transform: 'translateY(-8px)',
                boxShadow: '0 12px 40px rgba(186, 104, 200, 0.4)'
              }
            }}
          >
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ opacity: 0.9, fontSize: '0.9rem' }}>
                Rental Market Records
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 700 }}>
                {overview?.rental_records?.toLocaleString() || 'N/A'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card 
            elevation={0}
            sx={{ 
              background: 'linear-gradient(135deg, #e91e63 0%, #f06292 100%)',
              color: 'white',
              borderRadius: 3,
              transition: 'transform 0.3s, box-shadow 0.3s',
              '&:hover': {
                transform: 'translateY(-8px)',
                boxShadow: '0 12px 40px rgba(233, 30, 99, 0.4)'
              }
            }}
          >
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ opacity: 0.9, fontSize: '0.9rem' }}>
                Population Records
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 700 }}>
                {overview?.population_records?.toLocaleString() || 'N/A'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card 
            elevation={0}
            sx={{ 
              background: 'linear-gradient(135deg, #ab47bc 0%, #ba68c8 100%)',
              color: 'white',
              borderRadius: 3,
              transition: 'transform 0.3s, box-shadow 0.3s',
              '&:hover': {
                transform: 'translateY(-8px)',
                boxShadow: '0 12px 40px rgba(171, 71, 188, 0.4)'
              }
            }}
          >
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ opacity: 0.9, fontSize: '0.9rem' }}>
                Years Covered
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 700 }}>
                {overview?.years_covered?.length || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={8}>
          <Paper 
            elevation={0} 
            sx={{ 
              p: 4, 
              borderRadius: 3,
              background: 'white',
              boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
              border: '1px solid rgba(156, 39, 176, 0.1)'
            }}
          >
            <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2', mb: 3 }}>
              Average Housing Price Trends (2010-2024)
            </Typography>
            <ResponsiveContainer width="100%" height={320}>
              <LineChart data={trendsData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f3e5f5" />
                <XAxis dataKey="year" stroke="#7b1fa2" />
                <YAxis stroke="#7b1fa2" />
                <Tooltip 
                  formatter={(value) => `$${value.toLocaleString()}`}
                  contentStyle={{ 
                    background: 'white', 
                    border: '2px solid #9c27b0',
                    borderRadius: '8px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="value"
                  stroke="#9c27b0"
                  strokeWidth={3}
                  name="Average Price"
                  dot={{ fill: '#9c27b0', r: 5 }}
                  activeDot={{ r: 8 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        <Grid item xs={12} md={4}>
          <Paper 
            elevation={0} 
            sx={{ 
              p: 4, 
              borderRadius: 3,
              background: 'linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)',
              boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
              border: '1px solid rgba(156, 39, 176, 0.2)'
            }}
          >
            <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2' }}>
              Price Distribution Statistics
            </Typography>
            {priceDistribution?.statistics && (
              <Box sx={{ mt: 3 }}>
                <Box sx={{ 
                  mb: 2, 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
                }}>
                  <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                    Mean Price
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                    ${priceDistribution.statistics.mean.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </Typography>
                </Box>
                <Box sx={{ 
                  mb: 2, 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
                }}>
                  <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                    Median Price
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#9c27b0', fontWeight: 600 }}>
                    ${priceDistribution.statistics.median.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </Typography>
                </Box>
                <Box sx={{ 
                  mb: 2, 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
                }}>
                  <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                    Standard Deviation
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#ba68c8', fontWeight: 600 }}>
                    ${priceDistribution.statistics.std.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                  </Typography>
                </Box>
                <Box sx={{ 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
                  display: 'flex',
                  justifyContent: 'space-between'
                }}>
                  <Box>
                    <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                      Min
                    </Typography>
                    <Typography variant="body1" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                      ${priceDistribution.statistics.min.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                    </Typography>
                  </Box>
                  <Box>
                    <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                      Max
                    </Typography>
                    <Typography variant="body1" sx={{ color: '#e91e63', fontWeight: 600 }}>
                      ${priceDistribution.statistics.max.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                    </Typography>
                  </Box>
                </Box>
              </Box>
            )}
          </Paper>
        </Grid>

        <Grid item xs={12}>
          <Paper 
            elevation={0} 
            sx={{ 
              p: 4, 
              borderRadius: 3,
              background: 'white',
              boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
              border: '1px solid rgba(156, 39, 176, 0.1)'
            }}
          >
            <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2', mb: 3 }}>
              Housing Price Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={distributionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f3e5f5" />
                <XAxis 
                  dataKey="price" 
                  stroke="#7b1fa2"
                  tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
                  label={{ value: 'Price Range', position: 'insideBottom', offset: -5, fill: '#7b1fa2' }}
                />
                <YAxis 
                  stroke="#7b1fa2"
                  label={{ value: 'Number of Properties', angle: -90, position: 'insideLeft', fill: '#7b1fa2' }}
                />
                <Tooltip 
                  formatter={(value, name) => [value, 'Properties']}
                  labelFormatter={(value) => `Price: $${value.toLocaleString()}`}
                  contentStyle={{ 
                    background: 'white', 
                    border: '2px solid #9c27b0',
                    borderRadius: '8px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                  }}
                />
                <Legend />
                <Bar 
                  dataKey="count" 
                  fill="url(#colorGradient)" 
                  name="Frequency"
                  radius={[8, 8, 0, 0]}
                />
                <defs>
                  <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#9c27b0" stopOpacity={1}/>
                    <stop offset="100%" stopColor="#ba68c8" stopOpacity={0.8}/>
                  </linearGradient>
                </defs>
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
}

export default Dashboard;

