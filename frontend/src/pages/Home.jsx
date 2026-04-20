import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { booksAPI } from '../services/api'
import BookCard from '../components/BookCard'
import { LoadingSpinner, EmptyState, ErrorMessage } from '../components/Common'
import { Search } from 'lucide-react'

export default function Home() {
  const [books, setBooks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({
    search: '',
    genre: '',
    min_price: '',
    max_price: '',
    in_stock: false,
    ordering: '-created_at'
  })

  const fetchBooks = async () => {
    setLoading(true)
    setError(null)
    try {
      const params = {
        search: filters.search,
        genre: filters.genre,
        min_price: filters.min_price,
        max_price: filters.max_price,
        in_stock: filters.in_stock || undefined,
        ordering: filters.ordering,
      }
      // Remove undefined values
      Object.keys(params).forEach(key => params[key] === undefined && delete params[key])
      
      const response = await booksAPI.getAll(params)
      // Handle paginated response structure: response.data.data.results
      const booksData = response.data.data?.results || response.data.results || response.data
      setBooks(Array.isArray(booksData) ? booksData : [])
    } catch (err) {
      setError('Failed to fetch books')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchBooks()
    }, 500)
    return () => clearTimeout(timer)
  }, [filters])

  const handleFilterChange = (e) => {
    const { name, value, type, checked } = e.target
    setFilters(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }))
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      {error && <ErrorMessage message={error} />}

      <section className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr] items-center mb-10">
        <div className="space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full bg-sky-100 px-4 py-2 text-sm font-semibold text-sky-700 w-fit">
            <span>New Arrivals</span>
            <span className="rounded-full bg-sky-600 px-2 py-0.5 text-white text-xs">Hot</span>
          </div>
          <h1 className="max-w-xl text-5xl font-bold tracking-tight text-slate-900 sm:text-6xl">
            Discover your next favorite book in our curated marketplace.
          </h1>
          <p className="max-w-2xl text-lg leading-8 text-slate-600">
            Browse bestsellers, top rated titles, and new releases with a shopping experience designed for modern readers.
          </p>
          <div className="flex flex-wrap gap-3">
            <Link to="/top-rated" className="btn-primary">Shop Top Rated</Link>
            <Link to="/" className="btn-secondary">Browse Collections</Link>
          </div>
        </div>

        <div className="rounded-[2rem] bg-gradient-to-br from-slate-900 via-slate-800 to-sky-700 p-8 text-white shadow-2xl">
          <div className="mb-6 flex items-center gap-3 rounded-3xl bg-white/10 p-4">
            <span className="text-3xl">🚚</span>
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-slate-200">Fast delivery</p>
              <p className="text-lg font-semibold">Free shipping over $50</p>
            </div>
          </div>
          <div className="grid gap-4">
            <div className="rounded-3xl bg-slate-900/80 p-5">
              <p className="text-sm text-slate-300">Bestseller</p>
              <h2 className="mt-2 text-2xl font-semibold">Modern Business Strategy</h2>
              <p className="mt-3 text-sm text-slate-300">Explore practical business books that help you grow faster.</p>
            </div>
            <div className="rounded-3xl bg-slate-900/80 p-5">
              <p className="text-sm text-slate-300">Trending</p>
              <h2 className="mt-2 text-2xl font-semibold">Award-winning Fiction</h2>
              <p className="mt-3 text-sm text-slate-300">Lose yourself in compelling stories and unforgettable characters.</p>
            </div>
          </div>
        </div>
      </section>

      <section className="mb-10 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-2xl font-semibold text-slate-900">Shop by category</h2>
            <p className="mt-2 text-sm text-slate-500">Filter your search and discover curated collections.</p>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {['Fiction', 'Technology', 'Business', 'Science'].map(category => (
              <button key={category} className="rounded-3xl border border-slate-200 bg-slate-50 px-4 py-2 text-sm font-medium text-slate-700 hover:border-sky-300 hover:bg-sky-50 transition">
                {category}
              </button>
            ))}
          </div>
        </div>
      </section>

      <div className="card p-6 mb-10">
        <div className="grid gap-6 lg:grid-cols-[1.8fr_1fr]">
          <div className="space-y-4">
            <label className="block text-sm font-semibold text-slate-700">Search books</label>
            <div className="relative">
              <Search className="absolute left-4 top-4 w-5 h-5 text-slate-400" />
              <input
                type="text"
                name="search"
                placeholder="Search by title, author, or genre"
                value={filters.search}
                onChange={handleFilterChange}
                className="input-field pl-12"
              />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-1">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Genre</label>
              <select
                name="genre"
                value={filters.genre}
                onChange={handleFilterChange}
                className="input-field"
              >
                <option value="">All Genres</option>
                <option value="Technology">Technology</option>
                <option value="Fiction">Fiction</option>
                <option value="Science">Science</option>
                <option value="History">History</option>
                <option value="Business">Business</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Sort by</label>
              <select
                name="ordering"
                value={filters.ordering}
                onChange={handleFilterChange}
                className="input-field"
              >
                <option value="-created_at">Newest</option>
                <option value="price">Price: Low to High</option>
                <option value="-price">Price: High to Low</option>
                <option value="title">Title: A-Z</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Min price</label>
              <input
                type="number"
                name="min_price"
                placeholder="0"
                value={filters.min_price}
                onChange={handleFilterChange}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-2">Max price</label>
              <input
                type="number"
                name="max_price"
                placeholder="999"
                value={filters.max_price}
                onChange={handleFilterChange}
                className="input-field"
              />
            </div>
          </div>

          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 cursor-pointer text-sm text-slate-700">
              <input
                type="checkbox"
                name="in_stock"
                checked={filters.in_stock}
                onChange={handleFilterChange}
                className="h-5 w-5 rounded border-slate-300 text-sky-600 focus:ring-sky-500"
              />
              In Stock Only
            </label>
          </div>
        </div>
      </div>

      <section className="space-y-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h2 className="text-3xl font-semibold text-slate-900">Featured Products</h2>
            <p className="text-sm text-slate-500">Popular picks from customers and latest arrivals.</p>
          </div>
          <div className="flex flex-wrap gap-3">
            <button className="rounded-full border border-slate-200 bg-slate-50 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 transition">Filter</button>
            <button className="rounded-full border border-slate-200 bg-slate-50 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 transition">Sort</button>
          </div>
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : !Array.isArray(books) || books.length === 0 ? (
          <EmptyState
            icon="🔍"
            title="No books found"
            message="Try adjusting your filters"
          />
        ) : (
          <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
            {books.map(book => (
              <BookCard
                key={book.id}
                book={book}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
