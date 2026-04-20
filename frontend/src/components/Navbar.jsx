import { Link, useNavigate } from 'react-router-dom'
import { ShoppingCart, Heart, LogOut, Menu, X, Search } from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { useCart } from '../contexts/CartContext'
import { useState } from 'react'

export default function Navbar() {
  const { user, logout, isAuthenticated } = useAuth()
  const { cart } = useCart()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)

  const handleLogout = () => {
    logout()
    navigate('/login')
    setMenuOpen(false)
  }

  const cartItemCount = cart?.items?.length || 0

  return (
    <nav className="sticky top-0 z-50 bg-white shadow-sm border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20 gap-4">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-11 h-11 bg-gradient-to-br from-sky-600 to-violet-600 rounded-3xl flex items-center justify-center shadow-lg shadow-sky-200/40">
              <span className="text-white text-xl">📚</span>
            </div>
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Bookstore</p>
              <h1 className="text-lg font-semibold text-slate-900">Shop Books</h1>
            </div>
          </Link>

          <div className="hidden lg:flex items-center gap-8 text-sm font-medium text-slate-600">
            <Link to="/" className="hover:text-slate-900 transition">Home</Link>
            <Link to="/top-rated" className="hover:text-slate-900 transition">Top Rated</Link>
            <Link to="/" className="hover:text-slate-900 transition">Collections</Link>
            <Link to="/" className="hover:text-slate-900 transition">Deals</Link>
            {isAuthenticated && <Link to="/orders" className="hover:text-slate-900 transition">Orders</Link>}
          </div>

          <div className="flex-1 hidden md:flex items-center justify-end gap-4">
            <div className="relative max-w-sm w-full">
              <input
                type="search"
                placeholder="Search books, authors, genres"
                className="w-full rounded-full border border-slate-200 bg-slate-50 py-3 pl-12 pr-4 text-sm text-slate-700 focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none"
              />
              <div className="pointer-events-none absolute inset-y-0 left-4 flex items-center text-slate-400">
                <Search className="w-4 h-4" />
              </div>
            </div>
            <Link
              to="/cart"
              className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm hover:border-sky-300 hover:text-slate-900 transition"
            >
              <ShoppingCart className="w-4 h-4" />
              Cart
              {cartItemCount > 0 && (
                <span className="rounded-full bg-sky-600 px-2 py-0.5 text-white text-xs font-semibold">
                  {cartItemCount}
                </span>
              )}
            </Link>
            {isAuthenticated ? (
              <div className="flex items-center gap-2">
                <Link
                  to="/wishlist"
                  className="rounded-full border border-slate-200 bg-slate-50 p-2 text-slate-700 hover:bg-slate-100 transition"
                >
                  <Heart className="w-4 h-4" />
                </Link>
                <button
                  onClick={handleLogout}
                  className="rounded-full bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 transition"
                >
                  Logout
                </button>
              </div>
            ) : (
              <div className="hidden md:flex items-center gap-3">
                <Link to="/login" className="text-sm font-medium text-slate-600 hover:text-slate-900 transition">Login</Link>
                <Link to="/register" className="btn-primary text-sm">Sign Up</Link>
              </div>
            )}
          </div>

          <button
            onClick={() => setMenuOpen(!menuOpen)}
            className="md:hidden rounded-full bg-slate-100 p-2 text-slate-700 hover:bg-slate-200 transition"
          >
            {menuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {menuOpen && (
          <div className="md:hidden mt-4 rounded-3xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="grid gap-3">
              <Link to="/" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Home</Link>
              <Link to="/top-rated" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Top Rated</Link>
              <Link to="/" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Collections</Link>
              <Link to="/" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Deals</Link>
              {isAuthenticated && <Link to="/orders" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Orders</Link>}
              {isAuthenticated ? (
                <>
                  <Link to="/wishlist" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Wishlist</Link>
                  <Link to="/cart" className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition">Cart ({cartItemCount})</Link>
                  <button
                    onClick={handleLogout}
                    className="rounded-2xl px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 transition text-left"
                  >
                    Logout
                  </button>
                </>
              ) : (
                <div className="grid gap-2">
                  <Link to="/login" className="rounded-2xl bg-slate-100 px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-200 transition">Login</Link>
                  <Link to="/register" className="rounded-2xl bg-sky-600 px-4 py-3 text-sm font-semibold text-white hover:bg-sky-700 transition">Sign Up</Link>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  )
}
