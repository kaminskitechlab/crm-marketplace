import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authService = {
  login: async (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await api.post('/auth/token', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },
  
  register: async (userData) => {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },
  
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

export const realEstateService = {
  getListings: async (params = {}) => {
    const response = await api.get('/real-estate/listings', { params });
    return response.data;
  },
  
  getListing: async (id) => {
    const response = await api.get(`/real-estate/listings/${id}`);
    return response.data;
  },
  
  createListing: async (listingData) => {
    const response = await api.post('/real-estate/listings', listingData);
    return response.data;
  },
  
  updateListing: async (id, listingData) => {
    const response = await api.put(`/real-estate/listings/${id}`, listingData);
    return response.data;
  },
  
  deleteListing: async (id) => {
    const response = await api.delete(`/real-estate/listings/${id}`);
    return response.data;
  },
  
  searchListings: async (query) => {
    const response = await api.get('/real-estate/search', { params: { q: query } });
    return response.data;
  },
};

export const automotiveService = {
  getListings: async (params = {}) => {
    const response = await api.get('/automotive/listings', { params });
    return response.data;
  },
  
  getListing: async (id) => {
    const response = await api.get(`/automotive/listings/${id}`);
    return response.data;
  },
  
  createListing: async (listingData) => {
    const response = await api.post('/automotive/listings', listingData);
    return response.data;
  },
  
  updateListing: async (id, listingData) => {
    const response = await api.put(`/automotive/listings/${id}`, listingData);
    return response.data;
  },
  
  deleteListing: async (id) => {
    const response = await api.delete(`/automotive/listings/${id}`);
    return response.data;
  },
  
  searchListings: async (query) => {
    const response = await api.get('/automotive/search', { params: { q: query } });
    return response.data;
  },
  
  getInventorySummary: async (dealerId) => {
    const response = await api.get(`/automotive/inventory/summary?dealer_id=${dealerId}`);
    return response.data;
  },
  
  getMakes: async () => {
    const response = await api.get('/automotive/makes');
    return response.data;
  },
  
  getModels: async (make) => {
    const response = await api.get(`/automotive/models/${make}`);
    return response.data;
  },
};

export const crmService = {
  getCustomers: async (params = {}) => {
    const response = await api.get('/crm/customers', { params });
    return response.data;
  },
  
  getCustomer: async (id) => {
    const response = await api.get(`/crm/customers/${id}`);
    return response.data;
  },
  
  createCustomer: async (customerData) => {
    const response = await api.post('/crm/customers', customerData);
    return response.data;
  },
  
  updateCustomer: async (id, customerData) => {
    const response = await api.put(`/crm/customers/${id}`, customerData);
    return response.data;
  },
  
  deleteCustomer: async (id) => {
    const response = await api.delete(`/crm/customers/${id}`);
    return response.data;
  },
  
  getLeads: async (params = {}) => {
    const response = await api.get('/crm/leads', { params });
    return response.data;
  },
  
  getLead: async (id) => {
    const response = await api.get(`/crm/leads/${id}`);
    return response.data;
  },
  
  createLead: async (leadData) => {
    const response = await api.post('/crm/leads', leadData);
    return response.data;
  },
  
  updateLead: async (id, leadData) => {
    const response = await api.put(`/crm/leads/${id}`, leadData);
    return response.data;
  },
  
  deleteLead: async (id) => {
    const response = await api.delete(`/crm/leads/${id}`);
    return response.data;
  },
  
  getDashboardAnalytics: async () => {
    const response = await api.get('/crm/analytics/dashboard');
    return response.data;
  },
  
  getLeadsBySource: async () => {
    const response = await api.get('/crm/analytics/leads-by-source');
    return response.data;
  },
};

export const marketplaceService = {
  getAllListings: async (params = {}) => {
    const response = await api.get('/marketplace/listings', { params });
    return response.data;
  },
  
  getRealEstateListings: async (params = {}) => {
    const response = await api.get('/marketplace/listings/real-estate', { params });
    return response.data;
  },
  
  getAutomotiveListings: async (params = {}) => {
    const response = await api.get('/marketplace/listings/automotive', { params });
    return response.data;
  },
  
  getListingDetails: async (listingType, listingId) => {
    const response = await api.get(`/marketplace/listings/${listingType}/${listingId}`);
    return response.data;
  },
  
  searchListings: async (query, params = {}) => {
    const response = await api.get('/marketplace/search', { 
      params: { q: query, ...params } 
    });
    return response.data;
  },
  
  getStats: async () => {
    const response = await api.get('/marketplace/stats');
    return response.data;
  },
};
