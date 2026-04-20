import axios from 'axios'

const API_BASE_URL = "http://127.0.0.1:8000"

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Add JWT token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle response errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  register: (name, email, password) =>
    api.post('/api/register/', { name, email, password }),
  login: (email, password) =>
    api.post('/api/login/', { email, password }),
  refreshToken: (refresh) =>
    api.post('/api/token/refresh/', { refresh }),
}

// Books API
export const booksAPI = {
  getAll: (params) => api.get('/api/books/', { params }),
  getById: (id) => api.get(`/api/books/${id}/`),
  getTopRated: (params) => api.get('/api/books/top-rated/', { params }),
  getReviews: (id) => api.get(`/api/books/${id}/reviews/`),
  addReview: (id, data) => api.post(`/api/books/${id}/reviews/add/`, data),
}

// Wishlist API
export const wishlistAPI = {
  get: () => api.get('/api/wishlist/'),
  add: (bookId) => api.post('/api/wishlist/', { book_id: bookId }),
  remove: (itemId) => api.delete(`/api/wishlist/${itemId}/`),
  clear: () => api.delete('/api/wishlist/clear/'),
}

// Cart API
export const cartAPI = {
  get: () => api.get('/api/cart/'),
  add: (bookId, quantity) => api.post('/api/cart/', { book_id: bookId, quantity }),
  update: (itemId, quantity) => api.patch(`/api/cart/${itemId}/`, { quantity }),
  remove: (itemId) => api.delete(`/api/cart/${itemId}/remove/`),
  clear: () => api.delete('/api/cart/clear/'),
  checkout: () => api.post('/api/cart/checkout/'),
}

// Orders API
export const ordersAPI = {
  getAll: () => api.get('/api/orders/'),
  getById: (id) => api.get(`/api/orders/${id}/`),
  place: (items) => api.post('/api/orders/place/', { items }),
}

export default api
