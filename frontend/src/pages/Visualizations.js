import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Tabs,
  Tab,
} from '@mui/material';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

function Visualizations() {
  const [activeTab, setActiveTab] = useState(0);
  const [regionalVariation, setRegionalVariation] = useState(null);
  const [rentVacancy, setRentVacancy] = useState(null);
  const [priceStarts, setPriceStarts] = useState(null);
  const [policyEvents, setPolicyEvents] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchVisualizationData();
  }, []);

  const fetchVisualizationData = async () => {
    try {
      setLoading(true);
      const [regionalRes, rentVacRes, priceStartsRes, policyRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/visualizations/regional-variation`),
        axios.get(`${API_BASE_URL}/visualizations/rent-vacancy`),
        axios.get(`${API_BASE_URL}/visualizations/price-starts`),
        axios.get(`${API_BASE_URL}/policy-events`),
      ]);

      setRegionalVariation(regionalRes.data);
      setRentVacancy(rentVacRes.data);
      setPriceStarts(priceStartsRes.data);
      setPolicyEvents(policyRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to load visualization data. Make sure the backend server is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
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

  
  const regionalData = regionalVariation?.regions
    ? Object.entries(regionalVariation.regions).map(([region, prices]) => ({
        region,
        min: Math.min(...prices),
        q1: prices.sort((a, b) => a - b)[Math.floor(prices.length * 0.25)],
        median: prices.sort((a, b) => a - b)[Math.floor(prices.length * 0.5)],
        q3: prices.sort((a, b) => a - b)[Math.floor(prices.length * 0.75)],
        max: Math.max(...prices),
        mean: prices.reduce((a, b) => a + b, 0) / prices.length,
      }))
    : [];

  
  const rentVacancyData = rentVacancy?.data?.map((item) => ({
    rent: item.rent || item.average_rent,
    vacancy: item.vacancy || item.vacancy_rate,
    year: item.year,
  })) || [];

  
  const priceStartsData = priceStarts?.data?.map((item) => ({
    price: item.price || item.average_price,
    units: item.units,
    year: item.year,
  })) || [];

  
  const temporalData = policyEvents?.interest_rates?.map((item) => ({
    year: item.year,
    rate: item.rate,
  })) || [];

  return (
    <Container maxWidth="xl">
      <Typography variant="h4" component="h1" gutterBottom sx={{ mb: 4, fontWeight: 600 }}>
        Data Visualizations
      </Typography>

      <Paper elevation={2} sx={{ mb: 3 }}>
        <Tabs value={activeTab} onChange={handleTabChange} variant="scrollable" scrollButtons="auto">
          <Tab label="Annual Price Variation" />
          <Tab label="Rent vs Vacancy" />
          <Tab label="Price vs Housing Starts" />
          <Tab label="Policy Events & Interest Rates" />
        </Tabs>
      </Paper>

      {activeTab === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Paper elevation={3} sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Annual Housing Price Variation (National Aggregate)
              </Typography>
              {regionalVariation?.note && (
                <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                  {regionalVariation.note}
                </Typography>
              )}
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={regionalData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="region" />
                  <YAxis />
                  <Tooltip formatter={(value) => `$${value.toLocaleString()}`} />
                  <Legend />
                  <Bar dataKey="mean" fill="#1976d2" name="Mean Price" />
                  <Bar dataKey="median" fill="#42a5f5" name="Median Price" />
                </BarChart>
              </ResponsiveContainer>
            </Paper>
          </Grid>
        </Grid>
      )}

      {activeTab === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Paper elevation={3} sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Rent vs Vacancy Rate Relationship
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                This scatter plot shows the relationship between average rent and vacancy rates.
                Higher vacancy rates typically correlate with lower rents.
              </Typography>
              <ResponsiveContainer width="100%" height={400}>
                <ScatterChart data={rentVacancyData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="vacancy" name="Vacancy Rate (%)" />
                  <YAxis dataKey="rent" name="Average Rent ($)" />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Legend />
                  <Scatter name="Rent vs Vacancy" data={rentVacancyData} fill="#1976d2" />
                </ScatterChart>
              </ResponsiveContainer>
            </Paper>
          </Grid>
        </Grid>
      )}

      {activeTab === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Paper elevation={3} sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Housing Price vs Housing Starts
              </Typography>
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                This scatter plot explores the relationship between housing prices and the number
                of housing units started. Supply constraints may affect this relationship.
              </Typography>
              <ResponsiveContainer width="100%" height={400}>
                <ScatterChart data={priceStartsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="units" name="Housing Units" />
                  <YAxis dataKey="price" name="Average Price ($)" />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Legend />
                  <Scatter name="Price vs Starts" data={priceStartsData} fill="#dc004e" />
                </ScatterChart>
              </ResponsiveContainer>
            </Paper>
          </Grid>
        </Grid>
      )}

      {activeTab === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Paper elevation={3} sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Interest Rate Trends with Policy Events
              </Typography>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={temporalData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="year" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="rate"
                    stroke="#1976d2"
                    strokeWidth={2}
                    name="Interest Rate (%)"
                  />
                  {policyEvents?.events?.map((event, idx) => (
                    <ReferenceLine
                      key={idx}
                      x={event.year}
                      stroke="#dc004e"
                      strokeDasharray="5 5"
                      label={{ value: event.event, position: 'top' }}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
              <Box sx={{ mt: 3 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Policy Events:
                </Typography>
                {policyEvents?.events?.map((event, idx) => (
                  <Typography key={idx} variant="body2" sx={{ mb: 0.5 }}>
                    <strong>{event.year}:</strong> {event.event} ({event.type})
                  </Typography>
                ))}
              </Box>
            </Paper>
          </Grid>
        </Grid>
      )}
    </Container>
  );
}

export default Visualizations;

