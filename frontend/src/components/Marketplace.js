import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  CardMedia,
  Typography,
  Box,
  TextField,
  Button,
  Chip,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Paper,
  Tabs,
  Tab,
  Pagination
} from '@mui/material';
import { Search, Home, DirectionsCar } from '@mui/icons-material';
import { marketplaceService } from '../services/api';

const Marketplace = ({ user }) => {
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [listingType, setListingType] = useState('all');
  const [filters, setFilters] = useState({
    minPrice: '',
    maxPrice: '',
    city: '',
    state: ''
  });
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  useEffect(() => {
    fetchListings();
  }, [page, listingType, filters]);

  const fetchListings = async () => {
    setLoading(true);
    try {
      const params = {
        skip: (page - 1) * 20,
        limit: 20,
        ...filters
      };

      let data;
      if (listingType === 'real_estate') {
        data = await marketplaceService.getRealEstateListings(params);
      } else if (listingType === 'automotive') {
        data = await marketplaceService.getAutomotiveListings(params);
      } else {
        data = await marketplaceService.getAllListings(params);
      }

      setListings(data);
      setTotalPages(Math.ceil(data.length / 20));
    } catch (error) {
      console.error('Error fetching listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      fetchListings();
      return;
    }

    setLoading(true);
    try {
      const data = await marketplaceService.searchListings(searchQuery, {
        listing_type: listingType === 'all' ? undefined : listingType,
        ...filters
      });
      setListings(data);
    } catch (error) {
      console.error('Error searching listings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (field, value) => {
    setFilters(prev => ({
      ...prev,
      [field]: value
    }));
    setPage(1);
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(price);
  };

  const getListingIcon = (type) => {
    return type === 'real_estate' ? <Home /> : <DirectionsCar />;
  };

  const renderListingCard = (listing) => (
    <Grid item xs={12} sm={6} md={4} key={`${listing.listing_type}-${listing.id}`}>
      <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        <CardContent sx={{ flexGrow: 1 }}>
          <Box display="flex" alignItems="center" mb={1}>
            {getListingIcon(listing.listing_type)}
            <Chip 
              label={listing.listing_type === 'real_estate' ? 'Real Estate' : 'Automotive'} 
              size="small" 
              sx={{ ml: 1 }}
            />
          </Box>
          
          <Typography variant="h6" gutterBottom>
            {listing.title}
          </Typography>
          
          <Typography variant="h5" color="primary" gutterBottom>
            {formatPrice(listing.price)}
          </Typography>
          
          {listing.listing_type === 'real_estate' && (
            <Box>
              {listing.bedrooms && listing.bathrooms && (
                <Typography variant="body2" color="textSecondary">
                  {listing.bedrooms} bed • {listing.bathrooms} bath
                  {listing.square_feet && ` • ${listing.square_feet} sq ft`}
                </Typography>
              )}
              <Typography variant="body2" color="textSecondary">
                {listing.address}, {listing.city}, {listing.state}
              </Typography>
            </Box>
          )}
          
          {listing.listing_type === 'automotive' && (
            <Box>
              <Typography variant="body2" color="textSecondary">
                {listing.year} {listing.make} {listing.model}
              </Typography>
              {listing.mileage && (
                <Typography variant="body2" color="textSecondary">
                  {listing.mileage.toLocaleString()} miles
                </Typography>
              )}
            </Box>
          )}
          
          {listing.description && (
            <Typography variant="body2" sx={{ mt: 1 }}>
              {listing.description.substring(0, 100)}...
            </Typography>
          )}
        </CardContent>
      </Card>
    </Grid>
  );

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Marketplace
      </Typography>
      <Typography variant="subtitle1" color="textSecondary" gutterBottom>
        Browse real estate and automotive listings
      </Typography>

      {/* Search and Filters */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={4}>
            <TextField
              fullWidth
              label="Search listings"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              InputProps={{
                endAdornment: (
                  <Button onClick={handleSearch} startIcon={<Search />}>
                    Search
                  </Button>
                )
              }}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <FormControl fullWidth>
              <InputLabel>Type</InputLabel>
              <Select
                value={listingType}
                onChange={(e) => setListingType(e.target.value)}
                label="Type"
              >
                <MenuItem value="all">All</MenuItem>
                <MenuItem value="real_estate">Real Estate</MenuItem>
                <MenuItem value="automotive">Automotive</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="Min Price"
              type="number"
              value={filters.minPrice}
              onChange={(e) => handleFilterChange('minPrice', e.target.value)}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="Max Price"
              type="number"
              value={filters.maxPrice}
              onChange={(e) => handleFilterChange('maxPrice', e.target.value)}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="City"
              value={filters.city}
              onChange={(e) => handleFilterChange('city', e.target.value)}
            />
          </Grid>
        </Grid>
      </Paper>

      {/* Listings Grid */}
      {loading ? (
        <Box display="flex" justifyContent="center" p={4}>
          <Typography>Loading listings...</Typography>
        </Box>
      ) : (
        <>
          <Grid container spacing={3}>
            {listings.map(renderListingCard)}
          </Grid>
          
          {listings.length === 0 && (
            <Box textAlign="center" p={4}>
              <Typography variant="h6" color="textSecondary">
                No listings found
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Try adjusting your search criteria
              </Typography>
            </Box>
          )}
          
          {totalPages > 1 && (
            <Box display="flex" justifyContent="center" mt={4}>
              <Pagination
                count={totalPages}
                page={page}
                onChange={(event, value) => setPage(value)}
                color="primary"
              />
            </Box>
          )}
        </>
      )}
    </Box>
  );
};

export default Marketplace;
