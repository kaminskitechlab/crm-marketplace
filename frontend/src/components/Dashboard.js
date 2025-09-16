import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  Paper,
  List,
  ListItem,
  ListItemText,
  Chip
} from '@mui/material';
import {
  Home,
  DirectionsCar,
  People,
  Store,
  TrendingUp,
  Assignment
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { crmService, marketplaceService } from '../services/api';

const Dashboard = ({ user }) => {
  const navigate = useNavigate();
  const [analytics, setAnalytics] = useState(null);
  const [marketplaceStats, setMarketplaceStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [analyticsData, statsData] = await Promise.all([
          crmService.getDashboardAnalytics(),
          marketplaceService.getStats()
        ]);
        setAnalytics(analyticsData);
        setMarketplaceStats(statsData);
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const getRoleDisplayName = (role) => {
    switch (role) {
      case 'real_estate_agent':
        return 'Real Estate Agent';
      case 'automotive_dealer':
        return 'Automotive Dealer';
      case 'admin':
        return 'Administrator';
      default:
        return role;
    }
  };

  const getQuickActions = () => {
    const actions = [];
    
    if (user.role === 'real_estate_agent' || user.role === 'admin') {
      actions.push(
        { label: 'Manage Properties', icon: <Home />, path: '/real-estate' },
        { label: 'View Marketplace', icon: <Store />, path: '/marketplace' }
      );
    }
    
    if (user.role === 'automotive_dealer' || user.role === 'admin') {
      actions.push(
        { label: 'Manage Vehicles', icon: <DirectionsCar />, path: '/automotive' },
        { label: 'View Marketplace', icon: <Store />, path: '/marketplace' }
      );
    }
    
    actions.push(
      { label: 'CRM Management', icon: <People />, path: '/crm' }
    );
    
    return actions;
  };

  if (loading) {
    return <Box display="flex" justifyContent="center" p={4}>
      <Typography>Loading dashboard...</Typography>
    </Box>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Welcome back, {user.first_name}!
      </Typography>
      <Typography variant="subtitle1" color="textSecondary" gutterBottom>
        {getRoleDisplayName(user.role)}
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {/* Quick Actions */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Grid container spacing={2}>
                {getQuickActions().map((action, index) => (
                  <Grid item xs={6} sm={4} key={index}>
                    <Button
                      variant="outlined"
                      startIcon={action.icon}
                      onClick={() => navigate(action.path)}
                      sx={{ width: '100%', height: '100%', minHeight: 80 }}
                    >
                      {action.label}
                    </Button>
                  </Grid>
                ))}
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Analytics */}
        {analytics && (
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Your Analytics
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <Paper sx={{ p: 2, textAlign: 'center' }}>
                      <Typography variant="h4" color="primary">
                        {analytics.customers?.total || 0}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Total Customers
                      </Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6}>
                    <Paper sx={{ p: 2, textAlign: 'center' }}>
                      <Typography variant="h4" color="secondary">
                        {analytics.leads?.total || 0}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Total Leads
                      </Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6}>
                    <Paper sx={{ p: 2, textAlign: 'center' }}>
                      <Typography variant="h4" color="success.main">
                        {analytics.leads?.converted || 0}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Converted Leads
                      </Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6}>
                    <Paper sx={{ p: 2, textAlign: 'center' }}>
                      <Typography variant="h4" color="warning.main">
                        {analytics.leads?.conversion_rate?.toFixed(1) || 0}%
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Conversion Rate
                      </Typography>
                    </Paper>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Marketplace Stats */}
        {marketplaceStats && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Marketplace Overview
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <Paper sx={{ p: 2 }}>
                      <Typography variant="h6" color="primary" gutterBottom>
                        Real Estate Listings
                      </Typography>
                      <Box display="flex" justifyContent="space-between">
                        <Typography variant="body2">Total: {marketplaceStats.real_estate?.total || 0}</Typography>
                        <Chip 
                          label={`${marketplaceStats.real_estate?.active || 0} Active`} 
                          color="success" 
                          size="small" 
                        />
                      </Box>
                    </Paper>
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <Paper sx={{ p: 2 }}>
                      <Typography variant="h6" color="secondary" gutterBottom>
                        Automotive Listings
                      </Typography>
                      <Box display="flex" justifyContent="space-between">
                        <Typography variant="body2">Total: {marketplaceStats.automotive?.total || 0}</Typography>
                        <Chip 
                          label={`${marketplaceStats.automotive?.active || 0} Active`} 
                          color="success" 
                          size="small" 
                        />
                      </Box>
                    </Paper>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Recent Activity */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Activity
              </Typography>
              <List>
                <ListItem>
                  <ListItemText
                    primary="Welcome to your dashboard"
                    secondary="Get started by exploring the available features"
                  />
                </ListItem>
                {analytics?.leads?.recent > 0 && (
                  <ListItem>
                    <ListItemText
                      primary={`${analytics.leads.recent} new leads this month`}
                      secondary="Check your CRM for details"
                    />
                  </ListItem>
                )}
                {analytics?.customers?.recent > 0 && (
                  <ListItem>
                    <ListItemText
                      primary={`${analytics.customers.recent} new customers this month`}
                      secondary="Great job growing your business!"
                    />
                  </ListItem>
                )}
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
