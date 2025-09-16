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
  IconButton
} from '@mui/material';
import { Add, Edit, Delete, Search } from '@mui/icons-material';
import { automotiveService } from '../services/api';

const AutomotiveListings = ({ user }) => {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const [editingListing, setEditingListing] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    vehicle_type: 'car',
    make: '',
    model: '',
    year: '',
    price: '',
    mileage: '',
    color: '',
    vin: ''
  });

  useEffect(() => {
    fetchListings();
  }, []);

  const fetchListings = async () => {
    setLoading(true);
    try {
      const data = await automotiveService.getListings();
      setListings(data);
    } catch (error) {
      console.error('Error fetching listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleOpenDialog = (listing = null) => {
    if (listing) {
      setEditingListing(listing);
      setFormData({
        title: listing.title || '',
        description: listing.description || '',
        vehicle_type: listing.vehicle_type || 'car',
        make: listing.make || '',
        model: listing.model || '',
        year: listing.year || '',
        price: listing.price || '',
        mileage: listing.mileage || '',
        color: listing.color || '',
        vin: listing.vin || ''
      });
    } else {
      setEditingListing(null);
      setFormData({
        title: '',
        description: '',
        vehicle_type: 'car',
        make: '',
        model: '',
        year: '',
        price: '',
        mileage: '',
        color: '',
        vin: ''
      });
    }
    setOpen(true);
  };

  const handleCloseDialog = () => {
    setOpen(false);
    setEditingListing(null);
  };

  const handleSubmit = async () => {
    try {
      if (editingListing) {
        await automotiveService.updateListing(editingListing.id, formData);
      } else {
        await automotiveService.createListing(formData);
      }
      handleCloseDialog();
      fetchListings();
    } catch (error) {
      console.error('Error saving listing:', error);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this listing?')) {
      try {
        await automotiveService.deleteListing(id);
        fetchListings();
      } catch (error) {
        console.error('Error deleting listing:', error);
      }
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      fetchListings();
      return;
    }

    setLoading(true);
    try {
      const data = await automotiveService.searchListings(searchQuery);
      setListings(data);
    } catch (error) {
      console.error('Error searching listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(price);
  };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Automotive Listings
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => handleOpenDialog()}
        >
          Add Listing
        </Button>
      </Box>

      {/* Search */}
      <Box display="flex" gap={2} mb={3}>
        <TextField
          fullWidth
          label="Search listings"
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

      {/* Listings Grid */}
      {loading ? (
        <Box display="flex" justifyContent="center" p={4}>
          <Typography>Loading listings...</Typography>
        </Box>
      ) : (
        <Grid container spacing={3}>
          {listings.map((listing) => (
            <Grid item xs={12} sm={6} md={4} key={listing.id}>
              <Card>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="start" mb={2}>
                    <Typography variant="h6" gutterBottom>
                      {listing.title}
                    </Typography>
                    <Box>
                      <IconButton
                        size="small"
                        onClick={() => handleOpenDialog(listing)}
                      >
                        <Edit />
                      </IconButton>
                      <IconButton
                        size="small"
                        onClick={() => handleDelete(listing.id)}
                        color="error"
                      >
                        <Delete />
                      </IconButton>
                    </Box>
                  </Box>
                  
                  <Typography variant="h5" color="primary" gutterBottom>
                    {formatPrice(listing.price)}
                  </Typography>
                  
                  <Chip label={listing.vehicle_type} size="small" sx={{ mb: 1 }} />
                  
                  <Typography variant="body2" color="textSecondary" gutterBottom>
                    {listing.year} {listing.make} {listing.model}
                  </Typography>
                  
                  {listing.mileage && (
                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      {listing.mileage.toLocaleString()} miles
                    </Typography>
                  )}
                  
                  {listing.color && (
                    <Typography variant="body2" color="textSecondary">
                      Color: {listing.color}
                    </Typography>
                  )}
                  
                  {listing.description && (
                    <Typography variant="body2" sx={{ mt: 1 }}>
                      {listing.description.substring(0, 100)}...
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Add/Edit Dialog */}
      <Dialog open={open} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>
          {editingListing ? 'Edit Listing' : 'Add New Listing'}
        </DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Title"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Description"
                multiline
                rows={3}
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Vehicle Type</InputLabel>
                <Select
                  value={formData.vehicle_type}
                  onChange={(e) => setFormData({ ...formData, vehicle_type: e.target.value })}
                  label="Vehicle Type"
                >
                  <MenuItem value="car">Car</MenuItem>
                  <MenuItem value="truck">Truck</MenuItem>
                  <MenuItem value="suv">SUV</MenuItem>
                  <MenuItem value="motorcycle">Motorcycle</MenuItem>
                  <MenuItem value="boat">Boat</MenuItem>
                  <MenuItem value="rv">RV</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Price"
                type="number"
                value={formData.price}
                onChange={(e) => setFormData({ ...formData, price: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                fullWidth
                label="Make"
                value={formData.make}
                onChange={(e) => setFormData({ ...formData, make: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                fullWidth
                label="Model"
                value={formData.model}
                onChange={(e) => setFormData({ ...formData, model: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                fullWidth
                label="Year"
                type="number"
                value={formData.year}
                onChange={(e) => setFormData({ ...formData, year: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Mileage"
                type="number"
                value={formData.mileage}
                onChange={(e) => setFormData({ ...formData, mileage: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Color"
                value={formData.color}
                onChange={(e) => setFormData({ ...formData, color: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="VIN (Optional)"
                value={formData.vin}
                onChange={(e) => setFormData({ ...formData, vin: e.target.value })}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSubmit} variant="contained">
            {editingListing ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default AutomotiveListings;
