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
  Chip,
  Divider,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Insights as InsightsIcon,
  Policy,
  Lightbulb,
  Assessment,
} from '@mui/icons-material';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

function Results() {
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchInsights();
  }, []);

  const fetchInsights = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/insights`);
      setInsights(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load insights. Make sure the backend server is running.');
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

  if (!insights || insights.error) {
    return (
      <Container>
        <Alert severity="warning" sx={{ mt: 2 }}>
          {insights?.error || 'No insights available'}
        </Alert>
      </Container>
    );
  }

  const getTrendIcon = (direction) => {
    return direction === 'increasing' ? (
      <TrendingUp color="error" />
    ) : (
      <TrendingDown color="success" />
    );
  };

  const getCorrelationColor = (value) => {
    if (Math.abs(value) > 0.7) return 'error';
    if (Math.abs(value) > 0.4) return 'warning';
    return 'info';
  };

  return (
    <Container maxWidth="xl">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom sx={{ fontWeight: 600 }}>
          Data Insights & Interpretations
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Comprehensive analysis and interpretation of Canadian housing affordability data
        </Typography>
      </Box>

      {insights.key_findings && insights.key_findings.length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            <Assessment sx={{ mr: 1, verticalAlign: 'middle' }} />
            Key Findings
          </Typography>
          <Grid container spacing={3}>
            {insights.key_findings.map((finding, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <Card elevation={3}>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom variant="subtitle2">
                      {finding.title}
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 600, mb: 1 }}>
                      {finding.value}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {finding.description}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {insights.trends && Object.keys(insights.trends).length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            <TrendingUp sx={{ mr: 1, verticalAlign: 'middle' }} />
            Market Trends
          </Typography>
          <Grid container spacing={3}>
            {insights.trends.price_trend && (
              <Grid item xs={12} md={6}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Box display="flex" alignItems="center" mb={2}>
                    {getTrendIcon(insights.trends.price_trend.direction)}
                    <Typography variant="h6" sx={{ ml: 1, fontWeight: 600 }}>
                      Housing Price Trend
                    </Typography>
                  </Box>
                  <List>
                    <ListItem>
                      <ListItemText
                        primary="Direction"
                        secondary={
                          <Chip
                            label={insights.trends.price_trend.direction}
                            color={insights.trends.price_trend.direction === 'increasing' ? 'error' : 'success'}
                            size="small"
                          />
                        }
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText
                        primary="Growth Magnitude"
                        secondary={`${insights.trends.price_trend.magnitude.toFixed(1)}%`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText
                        primary="Average Price"
                        secondary={`$${insights.trends.price_trend.average.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
                      />
                    </ListItem>
                    {insights.trends.price_trend.peak_year && (
                      <ListItem>
                        <ListItemText
                          primary="Peak Year"
                          secondary={insights.trends.price_trend.peak_year}
                        />
                      </ListItem>
                    )}
                    {insights.trends.price_trend.low_year && (
                      <ListItem>
                        <ListItemText
                          primary="Low Year"
                          secondary={insights.trends.price_trend.low_year}
                        />
                      </ListItem>
                    )}
                  </List>
                </Paper>
              </Grid>
            )}

            {insights.trends.interest_rate_trend && (
              <Grid item xs={12} md={6}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                    Interest Rate Trend
                  </Typography>
                  <List>
                    <ListItem>
                      <ListItemText
                        primary="Current Rate"
                        secondary={`${insights.trends.interest_rate_trend.current.toFixed(2)}%`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText
                        primary="Range"
                        secondary={`${insights.trends.interest_rate_trend.minimum.toFixed(2)}% - ${insights.trends.interest_rate_trend.maximum.toFixed(2)}%`}
                      />
                    </ListItem>
                    {insights.trends.interest_rate_trend.peak_year && (
                      <ListItem>
                        <ListItemText
                          primary="Peak Year"
                          secondary={insights.trends.interest_rate_trend.peak_year}
                        />
                      </ListItem>
                    )}
                    {insights.trends.interest_rate_trend.low_year && (
                      <ListItem>
                        <ListItemText
                          primary="Low Year"
                          secondary={insights.trends.interest_rate_trend.low_year}
                        />
                      </ListItem>
                    )}
                  </List>
                </Paper>
              </Grid>
            )}
          </Grid>
        </Box>
      )}

      {insights.market_dynamics && Object.keys(insights.market_dynamics).length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            <InsightsIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Market Dynamics
          </Typography>
          <Grid container spacing={3}>
            {insights.market_dynamics.price_interest_correlation && (
              <Grid item xs={12} md={6}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                    Price-Interest Rate Relationship
                  </Typography>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Correlation Coefficient
                    </Typography>
                    <Chip
                      label={insights.market_dynamics.price_interest_correlation.value.toFixed(3)}
                      color={getCorrelationColor(insights.market_dynamics.price_interest_correlation.value)}
                      sx={{ fontSize: '1.1rem', fontWeight: 600, mb: 1 }}
                    />
                  </Box>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    <strong>Interpretation:</strong>{' '}
                    {insights.market_dynamics.price_interest_correlation.interpretation}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {insights.market_dynamics.price_interest_correlation.description}
                  </Typography>
                </Paper>
              </Grid>
            )}

            {insights.market_dynamics.price_volatility && (
              <Grid item xs={12} md={6}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                    Price Volatility
                  </Typography>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Coefficient of Variation
                    </Typography>
                    <Typography variant="h5" sx={{ fontWeight: 600 }}>
                      {insights.market_dynamics.price_volatility.coefficient_of_variation.toFixed(2)}%
                    </Typography>
                  </Box>
                  <Chip
                    label={insights.market_dynamics.price_volatility.interpretation}
                    color={
                      insights.market_dynamics.price_volatility.interpretation.includes('high')
                        ? 'error'
                        : insights.market_dynamics.price_volatility.interpretation.includes('moderate')
                        ? 'warning'
                        : 'success'
                    }
                  />
                </Paper>
              </Grid>
            )}
          </Grid>
        </Box>
      )}

      {insights.affordability && Object.keys(insights.affordability).length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            Affordability Analysis
          </Typography>
          <Grid container spacing={3}>
            {insights.affordability.rental_market && (
              <Grid item xs={12} md={6}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                    Rental Market Conditions
                  </Typography>
                  <List>
                    <ListItem>
                      <ListItemText
                        primary="Average Vacancy Rate"
                        secondary={`${insights.affordability.rental_market.average_vacancy.toFixed(2)}%`}
                      />
                    </ListItem>
                    {insights.affordability.rental_market.current_vacancy && (
                      <ListItem>
                        <ListItemText
                          primary="Current Vacancy Rate"
                          secondary={`${insights.affordability.rental_market.current_vacancy.toFixed(2)}%`}
                        />
                      </ListItem>
                    )}
                    <ListItem>
                      <ListItemText
                        primary="Market Condition"
                        secondary={
                          <Chip
                            label={insights.affordability.rental_market.interpretation}
                            color={
                              insights.affordability.rental_market.interpretation.includes('tight')
                                ? 'error'
                                : insights.affordability.rental_market.interpretation.includes('balanced')
                                ? 'success'
                                : 'info'
                            }
                            size="small"
                          />
                        }
                      />
                    </ListItem>
                  </List>
                </Paper>
              </Grid>
            )}
          </Grid>
        </Box>
      )}

      {insights.policy_implications && insights.policy_implications.length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            <Policy sx={{ mr: 1, verticalAlign: 'middle' }} />
            Policy Implications
          </Typography>
          <Grid container spacing={2}>
            {insights.policy_implications.map((implication, index) => (
              <Grid item xs={12} key={index}>
                <Paper elevation={2} sx={{ p: 2 }}>
                  <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>
                    {implication.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {implication.description}
                  </Typography>
                </Paper>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {insights.recommendations && insights.recommendations.length > 0 && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
            <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
            Recommendations
          </Typography>
          <Grid container spacing={2}>
            {insights.recommendations.map((rec, index) => (
              <Grid item xs={12} md={6} key={index}>
                <Card elevation={2}>
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                        {rec.title}
                      </Typography>
                      <Chip label={rec.category} color="primary" size="small" />
                    </Box>
                    <Divider sx={{ my: 1 }} />
                    <Typography variant="body2" color="text.secondary">
                      {rec.description}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}
    </Container>
  );
}

export default Results;

