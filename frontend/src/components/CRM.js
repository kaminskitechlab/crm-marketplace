import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  IconButton,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction
} from '@mui/material';
import { Add, Edit, Delete, Search, People, Assignment } from '@mui/icons-material';
import { crmService } from '../services/api';

const CRM = ({ user }) => {
  const [tabValue, setTabValue] = useState(0);
  const [customers, setCustomers] = useState([]);
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [customerFormData, setCustomerFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    address: '',
    city: '',
    state: '',
    zip_code: '',
    notes: ''
  });
  const [leadFormData, setLeadFormData] = useState({
    customer_id: '',
    listing_id: '',
    listing_type: '',
    status: 'new',
    source: '',
    notes: ''
  });

  useEffect(() => {
    fetchCustomers();
    fetchLeads();
  }, []);

  const fetchCustomers = async () => {
    setLoading(true);
    try {
      const data = await crmService.getCustomers();
      setCustomers(data);
    } catch (error) {
      console.error('Error fetching customers:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLeads = async () => {
    try {
      const data = await crmService.getLeads();
      setLeads(data);
    } catch (error) {
      console.error('Error fetching leads:', error);
    }
  };

  const handleOpenDialog = (type, item = null) => {
    setEditingItem(item);
    if (type === 'customer') {
      if (item) {
        setCustomerFormData({
          first_name: item.first_name || '',
          last_name: item.last_name || '',
          email: item.email || '',
          phone: item.phone || '',
          address: item.address || '',
          city: item.city || '',
          state: item.state || '',
          zip_code: item.zip_code || '',
          notes: item.notes || ''
        });
      } else {
        setCustomerFormData({
          first_name: '',
          last_name: '',
          email: '',
          phone: '',
          address: '',
          city: '',
          state: '',
          zip_code: '',
          notes: ''
        });
      }
    } else if (type === 'lead') {
      if (item) {
        setLeadFormData({
          customer_id: item.customer_id || '',
          listing_id: item.listing_id || '',
          listing_type: item.listing_type || '',
          status: item.status || 'new',
          source: item.source || '',
          notes: item.notes || ''
        });
      } else {
        setLeadFormData({
          customer_id: '',
          listing_id: '',
          listing_type: '',
          status: 'new',
          source: '',
          notes: ''
        });
      }
    }
    setOpen(true);
  };

  const handleCloseDialog = () => {
    setOpen(false);
    setEditingItem(null);
  };

  const handleSubmit = async () => {
    try {
      if (tabValue === 0) { // Customers tab
        if (editingItem) {
          await crmService.updateCustomer(editingItem.id, customerFormData);
        } else {
          await crmService.createCustomer(customerFormData);
        }
        fetchCustomers();
      } else { // Leads tab
        if (editingItem) {
          await crmService.updateLead(editingItem.id, leadFormData);
        } else {
          await crmService.createLead(leadFormData);
        }
        fetchLeads();
      }
      handleCloseDialog();
    } catch (error) {
      console.error('Error saving item:', error);
    }
  };

  const handleDelete = async (type, id) => {
    if (window.confirm('Are you sure you want to delete this item?')) {
      try {
        if (type === 'customer') {
          await crmService.deleteCustomer(id);
          fetchCustomers();
        } else {
          await crmService.deleteLead(id);
          fetchLeads();
        }
      } catch (error) {
        console.error('Error deleting item:', error);
      }
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      if (tabValue === 0) {
        fetchCustomers();
      } else {
        fetchLeads();
      }
      return;
    }

    setLoading(true);
    try {
      if (tabValue === 0) {
        const data = await crmService.getCustomers({ search: searchQuery });
        setCustomers(data);
      } else {
        // For leads, we'll filter client-side for now
        const filteredLeads = leads.filter(lead => 
          lead.customer?.first_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          lead.customer?.last_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
          lead.source?.toLowerCase().includes(searchQuery.toLowerCase())
        );
        setLeads(filteredLeads);
      }
    } catch (error) {
      console.error('Error searching:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'new': return 'primary';
      case 'contacted': return 'warning';
      case 'qualified': return 'info';
      case 'converted': return 'success';
      default: return 'default';
    }
  };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          CRM Management
        </Typography>
        <Button
          variant="contained"
          startIcon={tabValue === 0 ? <People /> : <Assignment />}
          onClick={() => handleOpenDialog(tabValue === 0 ? 'customer' : 'lead')}
        >
          Add {tabValue === 0 ? 'Customer' : 'Lead'}
        </Button>
      </Box>

      {/* Tabs */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
          <Tab label="Customers" icon={<People />} />
          <Tab label="Leads" icon={<Assignment />} />
        </Tabs>
      </Box>

      {/* Search */}
      <Box display="flex" gap={2} mb={3}>
        <TextField
          fullWidth
          label={`Search ${tabValue === 0 ? 'customers' : 'leads'}`}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          InputProps={{
            endAdornment: (
              <IconButton onClick={handleSearch}>
                <Search />
              </IconButton>
            )
          }}
        />
      </Box>

      {/* Content */}
      {loading ? (
        <Box display="flex" justifyContent="center" p={4}>
          <Typography>Loading...</Typography>
        </Box>
      ) : (
        <>
          {tabValue === 0 ? (
            <Grid container spacing={3}>
              {customers.map((customer) => (
                <Grid item xs={12} sm={6} md={4} key={customer.id}>
                  <Card>
                    <CardContent>
                      <Box display="flex" justifyContent="space-between" alignItems="start" mb={2}>
                        <Typography variant="h6" gutterBottom>
                          {customer.first_name} {customer.last_name}
                        </Typography>
                        <Box>
                          <IconButton
                            size="small"
                            onClick={() => handleOpenDialog('customer', customer)}
                          >
                            <Edit />
                          </IconButton>
                          <IconButton
                            size="small"
                            onClick={() => handleDelete('customer', customer.id)}
                            color="error"
                          >
                            <Delete />
                          </IconButton>
                        </Box>
                      </Box>
                      
                      {customer.email && (
                        <Typography variant="body2" color="textSecondary" gutterBottom>
                          {customer.email}
                        </Typography>
                      )}
                      
                      {customer.phone && (
                        <Typography variant="body2" color="textSecondary" gutterBottom>
                          {customer.phone}
                        </Typography>
                      )}
                      
                      {(customer.city || customer.state) && (
                        <Typography variant="body2" color="textSecondary">
                          {customer.city}, {customer.state}
                        </Typography>
                      )}
                      
                      {customer.notes && (
                        <Typography variant="body2" sx={{ mt: 1 }}>
                          {customer.notes.substring(0, 100)}...
                        </Typography>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          ) : (
            <List>
              {leads.map((lead) => (
                <ListItem key={lead.id} divider>
                  <ListItemText
                    primary={`${lead.customer?.first_name} ${lead.customer?.last_name}`}
                    secondary={
                      <Box>
                        <Typography variant="body2" color="textSecondary">
                          Source: {lead.source || 'N/A'} • Status: {lead.status}
                        </Typography>
                        {lead.notes && (
                          <Typography variant="body2">
                            {lead.notes}
                          </Typography>
                        )}
                      </Box>
                    }
                  />
                  <ListItemSecondaryAction>
                    <Box display="flex" alignItems="center" gap={1}>
                      <Chip 
                        label={lead.status} 
                        color={getStatusColor(lead.status)} 
                        size="small" 
                      />
                      <IconButton
                        size="small"
                        onClick={() => handleOpenDialog('lead', lead)}
                      >
                        <Edit />
                      </IconButton>
                      <IconButton
                        size="small"
                        onClick={() => handleDelete('lead', lead.id)}
                        color="error"
                      >
                        <Delete />
                      </IconButton>
                    </Box>
                  </ListItemSecondaryAction>
                </ListItem>
              ))}
            </List>
          )}
        </>
      )}

      {/* Add/Edit Dialog */}
      <Dialog open={open} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>
          {editingItem ? 'Edit' : 'Add New'} {tabValue === 0 ? 'Customer' : 'Lead'}
        </DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            {tabValue === 0 ? (
              // Customer form
              <>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="First Name"
                    value={customerFormData.first_name}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, first_name: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Last Name"
                    value={customerFormData.last_name}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, last_name: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Email"
                    type="email"
                    value={customerFormData.email}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, email: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Phone"
                    value={customerFormData.phone}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, phone: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Address"
                    value={customerFormData.address}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, address: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="City"
                    value={customerFormData.city}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, city: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="State"
                    value={customerFormData.state}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, state: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="ZIP Code"
                    value={customerFormData.zip_code}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, zip_code: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Notes"
                    multiline
                    rows={3}
                    value={customerFormData.notes}
                    onChange={(e) => setCustomerFormData({ ...customerFormData, notes: e.target.value })}
                  />
                </Grid>
              </>
            ) : (
              // Lead form
              <>
                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth>
                    <InputLabel>Customer</InputLabel>
                    <Select
                      value={leadFormData.customer_id}
                      onChange={(e) => setLeadFormData({ ...leadFormData, customer_id: e.target.value })}
                      label="Customer"
                    >
                      {customers.map((customer) => (
                        <MenuItem key={customer.id} value={customer.id}>
                          {customer.first_name} {customer.last_name}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth>
                    <InputLabel>Status</InputLabel>
                    <Select
                      value={leadFormData.status}
                      onChange={(e) => setLeadFormData({ ...leadFormData, status: e.target.value })}
                      label="Status"
                    >
                      <MenuItem value="new">New</MenuItem>
                      <MenuItem value="contacted">Contacted</MenuItem>
                      <MenuItem value="qualified">Qualified</MenuItem>
                      <MenuItem value="converted">Converted</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Source"
                    value={leadFormData.source}
                    onChange={(e) => setLeadFormData({ ...leadFormData, source: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth>
                    <InputLabel>Listing Type</InputLabel>
                    <Select
                      value={leadFormData.listing_type}
                      onChange={(e) => setLeadFormData({ ...leadFormData, listing_type: e.target.value })}
                      label="Listing Type"
                    >
                      <MenuItem value="real_estate">Real Estate</MenuItem>
                      <MenuItem value="automotive">Automotive</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Listing ID"
                    type="number"
                    value={leadFormData.listing_id}
                    onChange={(e) => setLeadFormData({ ...leadFormData, listing_id: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Notes"
                    multiline
                    rows={3}
                    value={leadFormData.notes}
                    onChange={(e) => setLeadFormData({ ...leadFormData, notes: e.target.value })}
                  />
                </Grid>
              </>
            )}
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSubmit} variant="contained">
            {editingItem ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default CRM;
