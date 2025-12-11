import React, { useState, useEffect, useCallback } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  CircularProgress,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Card,
  CardContent,
} from '@mui/material';
import {
  Line,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

function Analysis() {
  const [correlation, setCorrelation] = useState(null);
  const [regression, setRegression] = useState(null);
  const [pca, setPca] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [dependentVar, setDependentVar] = useState('average_price');
  const [independentVar, setIndependentVar] = useState('interest_rate');

  const fetchRegression = useCallback(async () => {
    try {
      const res = await axios.get(
        `${API_BASE_URL}/analysis/regression?dependent=${dependentVar}&independent=${independentVar}`
      );
      setRegression(res.data);
    } catch (err) {
      console.error('Regression error:', err);
    }
  }, [dependentVar, independentVar]);

  useEffect(() => {
    fetchAnalysisData();
  }, []);

  useEffect(() => {
    if (dependentVar && independentVar) {
      fetchRegression();
    }
  }, [dependentVar, independentVar, fetchRegression]);

  const fetchAnalysisData = async () => {
    try {
      setLoading(true);
      const [corrRes, pcaRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/analysis/correlation`),
        axios.get(`${API_BASE_URL}/analysis/pca?n_components=2`),
      ]);

      setCorrelation(corrRes.data);
      setPca(pcaRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to load analysis data. Make sure the backend server is running.');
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

  const regressionData = regression?.independent_values?.map((x, idx) => ({
    x,
    y: regression.actual[idx],
    predicted: regression.predictions[idx],
  })) || [];

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Box sx={{ 
        mb: 4, 
        background: 'linear-gradient(135deg, #7b1fa2 0%, #9c27b0 100%)',
        borderRadius: 3,
        p: 3,
        color: 'white',
        boxShadow: '0 8px 32px rgba(156, 39, 176, 0.3)'
      }}>
        <Typography variant="h3" component="h1" gutterBottom sx={{ fontWeight: 700 }}>
          Statistical Analysis
        </Typography>
        <Typography variant="subtitle1" sx={{ opacity: 0.9 }}>
          Advanced Analytics & Data Insights
        </Typography>
      </Box>

      <Grid container spacing={3}>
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
              Correlation Matrix
            </Typography>
            {correlation?.variables && (
              <TableContainer sx={{ mt: 2 }}>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell sx={{ fontWeight: 600, color: '#7b1fa2' }}></TableCell>
                      {correlation.variables.map((varName) => (
                        <TableCell key={varName} align="center" sx={{ fontWeight: 600, color: '#7b1fa2' }}>
                          {varName.replace(/_/g, ' ')}
                        </TableCell>
                      ))}
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {correlation.variables.map((var1) => (
                      <TableRow key={var1}>
                        <TableCell component="th" scope="row" sx={{ fontWeight: 600, color: '#7b1fa2' }}>
                          {var1.replace(/_/g, ' ')}
                        </TableCell>
                        {correlation.variables.map((var2) => {
                          const corrValue = correlation.correlation_matrix[var1]?.[var2];
                          return (
                            <TableCell
                              key={var2}
                              align="center"
                              sx={{
                                backgroundColor:
                                  corrValue > 0.7
                                    ? 'rgba(156, 39, 176, 0.2)'
                                    : corrValue < -0.7
                                    ? 'rgba(233, 30, 99, 0.2)'
                                    : 'transparent',
                                fontWeight: Math.abs(corrValue) > 0.7 ? 600 : 400,
                                borderRadius: 1
                              }}
                            >
                              {corrValue?.toFixed(3) || 'N/A'}
                            </TableCell>
                          );
                        })}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            )}
          </Paper>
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
            <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2' }}>
              Linear Regression Analysis
            </Typography>
            <Box sx={{ mb: 3, display: 'flex', gap: 2, mt: 3 }}>
              <FormControl 
                size="small" 
                sx={{ 
                  minWidth: 200,
                  '& .MuiOutlinedInput-root': {
                    '&.Mui-focused fieldset': {
                      borderColor: '#9c27b0',
                    },
                  },
                  '& .MuiInputLabel-root.Mui-focused': {
                    color: '#9c27b0',
                  }
                }}
              >
                <InputLabel>Dependent Variable</InputLabel>
                <Select
                  value={dependentVar}
                  label="Dependent Variable"
                  onChange={(e) => setDependentVar(e.target.value)}
                >
                  <MenuItem value="average_price">Average Price</MenuItem>
                  <MenuItem value="average_rent">Average Rent</MenuItem>
                  <MenuItem value="vacancy_rate">Vacancy Rate</MenuItem>
                </Select>
              </FormControl>
              <FormControl 
                size="small" 
                sx={{ 
                  minWidth: 200,
                  '& .MuiOutlinedInput-root': {
                    '&.Mui-focused fieldset': {
                      borderColor: '#9c27b0',
                    },
                  },
                  '& .MuiInputLabel-root.Mui-focused': {
                    color: '#9c27b0',
                  }
                }}
              >
                <InputLabel>Independent Variable</InputLabel>
                <Select
                  value={independentVar}
                  label="Independent Variable"
                  onChange={(e) => setIndependentVar(e.target.value)}
                >
                  <MenuItem value="interest_rate">Interest Rate</MenuItem>
                  <MenuItem value="units">Housing Units</MenuItem>
                  <MenuItem value="total_population">Population</MenuItem>
                </Select>
              </FormControl>
            </Box>
            {regression && !regression.error && (
              <>
                <Box 
                  sx={{ 
                    mb: 3, 
                    p: 2, 
                    borderRadius: 2, 
                    background: 'linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)',
                    border: '1px solid rgba(156, 39, 176, 0.2)'
                  }}
                >
                  <Typography variant="body1" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                    R² = {regression.r_squared.toFixed(4)} | 
                    Coefficient = {regression.coefficient.toFixed(2)} | 
                    P-value = {regression.p_value.toFixed(4)}
                  </Typography>
                </Box>
                <ResponsiveContainer width="100%" height={320}>
                  <ScatterChart data={regressionData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f3e5f5" />
                    <XAxis 
                      dataKey="x" 
                      name={independentVar.replace(/_/g, ' ')} 
                      stroke="#7b1fa2"
                    />
                    <YAxis 
                      dataKey="y" 
                      name={dependentVar.replace(/_/g, ' ')} 
                      stroke="#7b1fa2"
                    />
                    <Tooltip 
                      cursor={{ strokeDasharray: '3 3' }}
                      contentStyle={{ 
                        background: 'white', 
                        border: '2px solid #9c27b0',
                        borderRadius: '8px',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                      }}
                    />
                    <Legend />
                    <Scatter
                      name="Actual"
                      data={regressionData}
                      fill="#9c27b0"
                    />
                    <Line
                      type="monotone"
                      dataKey="predicted"
                      stroke="#e91e63"
                      strokeWidth={3}
                      name="Predicted"
                      dot={false}
                    />
                  </ScatterChart>
                </ResponsiveContainer>
              </>
            )}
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
              Regression Statistics
            </Typography>
            {regression && !regression.error ? (
              <Box sx={{ mt: 3 }}>
                <Box sx={{ 
                  mb: 2, 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
                }}>
                  <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                    R² Score
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                    {regression.r_squared.toFixed(4)}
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
                    Coefficient
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#9c27b0', fontWeight: 600 }}>
                    {regression.coefficient.toFixed(4)}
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
                    Intercept
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#ba68c8', fontWeight: 600 }}>
                    {regression.intercept.toFixed(2)}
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
                    P-value
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#e91e63', fontWeight: 600 }}>
                    {regression.p_value.toFixed(4)}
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
                    Std Error
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                    {regression.std_error.toFixed(4)}
                  </Typography>
                </Box>
                <Box sx={{ 
                  p: 2, 
                  borderRadius: 2, 
                  background: 'white',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
                }}>
                  <Typography variant="body2" color="textSecondary" sx={{ fontSize: '0.8rem' }}>
                    Data Points
                  </Typography>
                  <Typography variant="h6" sx={{ color: '#9c27b0', fontWeight: 600 }}>
                    {regression.data_points}
                  </Typography>
                </Box>
              </Box>
            ) : (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 2 }}>
                Select variables to see regression results
              </Typography>
            )}
          </Paper>
        </Grid>

        {pca && !pca.error && (
          <>
            <Grid item xs={12} md={6}>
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
                <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2' }}>
                  Principal Component Analysis
                </Typography>
                <Box sx={{ mt: 3 }}>
                  <Typography variant="body1" sx={{ mb: 2, fontWeight: 600, color: '#7b1fa2' }}>
                    Explained Variance:
                  </Typography>
                  {pca.explained_variance?.map((variance, idx) => (
                    <Box 
                      key={idx}
                      sx={{ 
                        mb: 1.5, 
                        p: 2, 
                        borderRadius: 2, 
                        background: 'linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)',
                        border: '1px solid rgba(156, 39, 176, 0.1)'
                      }}
                    >
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>
                        PC{idx + 1}: <span style={{ color: '#7b1fa2', fontSize: '1.1rem' }}>{(variance * 100).toFixed(2)}%</span>
                      </Typography>
                    </Box>
                  ))}
                  <Box 
                    sx={{ 
                      mt: 3, 
                      p: 2, 
                      borderRadius: 2, 
                      background: 'linear-gradient(135deg, #9c27b0 0%, #ba68c8 100%)',
                      color: 'white'
                    }}
                  >
                    <Typography variant="body1" sx={{ fontWeight: 600 }}>
                      Cumulative Variance: {(pca.cumulative_variance?.[pca.cumulative_variance.length - 1] * 100).toFixed(2)}%
                    </Typography>
                  </Box>
                </Box>
              </Paper>
            </Grid>
            <Grid item xs={12} md={6}>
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
                <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, color: '#7b1fa2' }}>
                  Component Loadings
                </Typography>
                {pca.variable_names && pca.components && (
                  <TableContainer sx={{ mt: 3 }}>
                    <Table size="small">
                      <TableHead>
                        <TableRow sx={{ background: 'linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%)' }}>
                          <TableCell sx={{ fontWeight: 600, color: '#7b1fa2' }}>Variable</TableCell>
                          <TableCell align="center" sx={{ fontWeight: 600, color: '#7b1fa2' }}>PC1</TableCell>
                          <TableCell align="center" sx={{ fontWeight: 600, color: '#7b1fa2' }}>PC2</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {pca.variable_names.map((varName, idx) => (
                          <TableRow 
                            key={varName}
                            sx={{
                              '&:hover': {
                                background: '#f3e5f5'
                              }
                            }}
                          >
                            <TableCell component="th" scope="row" sx={{ fontWeight: 600 }}>
                              {varName.replace(/_/g, ' ')}
                            </TableCell>
                            <TableCell align="center" sx={{ color: '#7b1fa2', fontWeight: 600 }}>
                              {pca.components[0]?.[idx]?.toFixed(3)}
                            </TableCell>
                            <TableCell align="center" sx={{ color: '#9c27b0', fontWeight: 600 }}>
                              {pca.components[1]?.[idx]?.toFixed(3)}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </TableContainer>
                )}
              </Paper>
            </Grid>
          </>
        )}
      </Grid>
    </Container>
  );
}

export default Analysis;

