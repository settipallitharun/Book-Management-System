import { useEffect, useState } from 'react'
import { booksAPI } from '../services/api'
import BookCard from '../components/BookCard'
import { LoadingSpinner, EmptyState } from '../components/Common'

export default function TopRated() {
  const [books, setBooks] = useState([])
  const [loading, setLoading] = useState(true)
  const [minRating, setMinRating] = useState(4)

  useEffect(() => {
    fetchTopRated()
  }, [minRating])

  const fetchTopRated = async () => {
    setLoading(true)
    try {
      const response = await booksAPI.getTopRated({ min_rating: minRating, min_reviews: 1 })
      const booksData = response.data.data?.results || response.data.results || response.data
      setBooks(Array.isArray(booksData) ? booksData : [])
    } catch (err) {
      console.error('Failed to fetch top-rated books:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">Top Rated Books</h1>
        <p className="text-gray-600">Discover the highest-rated books from our readers</p>
      </div>

      {/* Filter */}
      <div className="card p-4 mb-8">
        <label className="flex items-center gap-3">
          <span className="text-sm font-medium text-gray-700">Minimum Rating:</span>
          <select
            value={minRating}
            onChange={(e) => setMinRating(e.target.value)}
            className="input-field w-32"
          >
            <option value="1">1+ Stars</option>
            <option value="2">2+ Stars</option>
            <option value="3">3+ Stars</option>
            <option value="4">4+ Stars</option>
            <option value="5">5 Stars</option>
          </select>
        </label>
      </div>

      {/* Books */}
      {loading ? (
        <LoadingSpinner />
      ) : books.length === 0 ? (
        <EmptyState
          icon="⭐"
          title="No top-rated books found"
          message="Try adjusting the rating filter"
        />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {books.map(book => (
            <BookCard key={book.id} book={book} />
          ))}
        </div>
      )}
    </div>
  )
}
