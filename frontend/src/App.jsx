import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import { CartProvider } from './contexts/CartContext'
import { WishlistProvider } from './contexts/WishlistContext'
import ProtectedRoute from './components/ProtectedRoute'
import Navbar from './components/Navbar'

// Pages
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Cart from './pages/Cart'
import Wishlist from './pages/Wishlist'
import Orders from './pages/Orders'
import BookDetail from './pages/BookDetail'
import TopRated from './pages/TopRated'

function App() {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <WishlistProvider>
          <CartProvider>
          <div className="flex flex-col min-h-screen">
            <Navbar />
            <main className="flex-1">
              <Routes>
                {/* Public Routes */}
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/book/:id" element={<BookDetail />} />
                <Route path="/top-rated" element={<TopRated />} />

                {/* Protected Routes */}
                <Route path="/cart" element={
                  <ProtectedRoute>
                    <Cart />
                  </ProtectedRoute>
                } />
                <Route path="/wishlist" element={
                  <ProtectedRoute>
                    <Wishlist />
                  </ProtectedRoute>
                } />
                <Route path="/orders" element={
                  <ProtectedRoute>
                    <Orders />
                  </ProtectedRoute>
                } />

                {/* 404 */}
                <Route path="*" element={
                  <div className="flex flex-col items-center justify-center min-h-[60vh]">
                    <h1 className="text-4xl font-bold text-gray-900 mb-2">404</h1>
                    <p className="text-gray-600 text-lg mb-6">Page not found</p>
                    <a href="/" className="btn-primary">Go Home</a>
                  </div>
                } />
              </Routes>
            </main>

            {/* Footer */}
            <footer className="bg-gray-900 text-white py-8 mt-12">
              <div className="max-w-7xl mx-auto px-4">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
                  <div>
                    <h3 className="font-bold mb-4">About Us</h3>
                    <p className="text-gray-400 text-sm">
                      Your trusted online bookstore with millions of books.
                    </p>
                  </div>
                  <div>
                    <h3 className="font-bold mb-4">Quick Links</h3>
                    <ul className="text-gray-400 text-sm space-y-2">
                      <li><a href="/" className="hover:text-white">Home</a></li>
                      <li><a href="/top-rated" className="hover:text-white">Top Rated</a></li>
                      <li><a href="/about" className="hover:text-white">About</a></li>
                    </ul>
                  </div>
                  <div>
                    <h3 className="font-bold mb-4">Support</h3>
                    <ul className="text-gray-400 text-sm space-y-2">
                      <li><a href="#" className="hover:text-white">Contact Us</a></li>
                      <li><a href="#" className="hover:text-white">FAQ</a></li>
                      <li><a href="#" className="hover:text-white">Returns</a></li>
                    </ul>
                  </div>
                  <div>
                    <h3 className="font-bold mb-4">Legal</h3>
                    <ul className="text-gray-400 text-sm space-y-2">
                      <li><a href="#" className="hover:text-white">Privacy Policy</a></li>
                      <li><a href="#" className="hover:text-white">Terms of Service</a></li>
                    </ul>
                  </div>
                </div>

                <div className="border-t border-gray-800 pt-8">
                  <div className="flex flex-col md:flex-row justify-between items-center">
                    <p className="text-gray-400 text-sm">
                      &copy; 2024 Bookstore. All rights reserved.
                    </p>
                    <div className="flex gap-4 mt-4 md:mt-0">
                      <a href="#" className="text-gray-400 hover:text-white">Facebook</a>
                      <a href="#" className="text-gray-400 hover:text-white">Twitter</a>
                      <a href="#" className="text-gray-400 hover:text-white">Instagram</a>
                    </div>
                  </div>
                </div>
              </div>
            </footer>
          </div>
        </CartProvider>
      </WishlistProvider>
      </AuthProvider>
    </Router>
  )
}

export default App
