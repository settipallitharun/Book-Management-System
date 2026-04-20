import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { booksAPI } from '../services/api'
import { useCart } from '../contexts/CartContext'
import { LoadingSpinner, EmptyState, ErrorMessage, SuccessMessage } from '../components/Common'
import { ShoppingCart, Heart, Star } from 'lucide-react'

export default function BookDetail() {
  const { id } = useParams()
  const [book, setBook] = useState(null)
  const [reviews, setReviews] = useState([])
  const [loading, setLoading] = useState(true)
  const [reviewLoading, setReviewLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [quantity, setQuantity] = useState(1)
  const [newReview, setNewReview] = useState({ rating: 5, comment: '' })
  const { addToCart } = useCart()

  useEffect(() => {
    fetchBook()
    fetchReviews()
  }, [id])

  const fetchBook = async () => {
    setLoading(true)
    try {
      const response = await booksAPI.getById(id)
      setBook(response.data)
    } catch (err) {
      setError('Failed to fetch book details')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const fetchReviews = async () => {
    try {
      const response = await booksAPI.getReviews(id)
      const reviewsData = response.data.data?.results || response.data.results || response.data
      setReviews(Array.isArray(reviewsData) ? reviewsData : [])
    } catch (err) {
      console.error('Failed to fetch reviews:', err)
    }
  }

  const handleAddToCart = async () => {
    const success = await addToCart(id, quantity)
    if (success) {
      setSuccess(`${quantity} copy(ies) added to cart!`)
      setTimeout(() => setSuccess(null), 3000)
    }
  }

  const handleAddReview = async (e) => {
    e.preventDefault()
    setReviewLoading(true)
    try {
      await booksAPI.addReview(id, newReview)
      setSuccess('Review added successfully!')
      setNewReview({ rating: 5, comment: '' })
      await fetchReviews()
      setTimeout(() => setSuccess(null), 3000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add review')
    } finally {
      setReviewLoading(false)
    }
  }

  if (loading) return <LoadingSpinner />

  if (!book) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <EmptyState icon="😕" title="Book not found" />
      </div>
    )
  }

  const stars = Math.round(book.average_rating || 0)

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {error && <ErrorMessage message={error} onDismiss={() => setError(null)} />}
      {success && <SuccessMessage message={success} onDismiss={() => setSuccess(null)} />}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        
        {/* Book Image */}
        <div className="md:col-span-1">
          <div className="sticky top-20 card overflow-hidden">
            <div className="w-full h-96 bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center text-8xl">
              📖
            </div>
          </div>
        </div>

        {/* Book Info */}
        <div className="md:col-span-2">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">{book.title}</h1>
          <p className="text-xl text-gray-600 mb-1">by {book.authors}</p>
          <p className="text-lg text-blue-600 font-medium mb-4">#{book.genre}</p>

          {/* Rating */}
          <div className="flex items-center gap-2 mb-6">
            <div className="flex gap-1">
              {[...Array(5)].map((_, i) => (
                <Star
                  key={i}
                  className={`w-5 h-5 ${
                    i < stars ? 'fill-yellow-400 text-yellow-400' : 'text-gray-300'
                  }`}
                />
              ))}
            </div>
            <span className="text-gray-600">
              {book.average_rating ? book.average_rating.toFixed(1) : 'No ratings'} ({book.review_count || 0} reviews)
            </span>
          </div>

          {/* Price & Stock */}
          <div className="card p-6 mb-6">
            <div className="flex justify-between items-center mb-4">
              <span className="text-3xl font-bold text-blue-600">${book.price}</span>
              <span className={`badge ${book.in_stock ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                {book.in_stock ? '✓ In Stock' : 'Out of Stock'}
              </span>
            </div>

            {/* Quantity & Add to Cart */}
            <div className="flex gap-4 mb-4">
              <div className="flex items-center border border-gray-300 rounded-lg">
                <button
                  onClick={() => setQuantity(Math.max(1, quantity - 1))}
                  className="px-4 py-2 hover:bg-gray-200"
                >
                  −
                </button>
                <span className="px-4 py-2 font-bold border-l border-r">{quantity}</span>
                <button
                  onClick={() => setQuantity(quantity + 1)}
                  className="px-4 py-2 hover:bg-gray-200"
                >
                  +
                </button>
              </div>
              <button
                onClick={handleAddToCart}
                disabled={!book.in_stock}
                className="flex-1 btn-primary flex items-center justify-center gap-2 disabled:opacity-50"
              >
                <ShoppingCart className="w-5 h-5" />
                Add to Cart
              </button>
            </div>

            <button className="w-full btn-secondary flex items-center justify-center gap-2">
              <Heart className="w-5 h-5" />
              Add to Wishlist
            </button>
          </div>

          {/* Description */}
          <div className="card p-6 mb-6">
            <h2 className="text-xl font-bold text-gray-900 mb-3">Description</h2>
            <p className="text-gray-700 leading-relaxed">
              {book.description || 'No description available.'}
            </p>
          </div>

          {/* Book Details */}
          <div className="card p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Book Details</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">ISBN</p>
                <p className="font-semibold text-gray-900">{book.isbn}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Stock</p>
                <p className="font-semibold text-gray-900">{book.stock_quantity} units</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Reviews Section */}
      <div className="mt-12 grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Add Review */}
        <div>
          <div className="card p-6 sticky top-20">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Add Review</h2>
            <form onSubmit={handleAddReview} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Rating</label>
                <select
                  value={newReview.rating}
                  onChange={(e) => setNewReview({ ...newReview, rating: parseInt(e.target.value) })}
                  className="input-field"
                >
                  <option value="5">5 Stars - Excellent</option>
                  <option value="4">4 Stars - Good</option>
                  <option value="3">3 Stars - Average</option>
                  <option value="2">2 Stars - Poor</option>
                  <option value="1">1 Star - Terrible</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Comment</label>
                <textarea
                  value={newReview.comment}
                  onChange={(e) => setNewReview({ ...newReview, comment: e.target.value })}
                  placeholder="Share your thoughts..."
                  rows="4"
                  className="input-field resize-none"
                />
              </div>

              <button
                type="submit"
                disabled={reviewLoading}
                className="w-full btn-primary disabled:opacity-50"
              >
                {reviewLoading ? 'Posting...' : 'Post Review'}
              </button>
            </form>
          </div>
        </div>

        {/* Reviews List */}
        <div className="lg:col-span-2">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Customer Reviews</h2>

          {reviews.length === 0 ? (
            <EmptyState icon="💬" title="No reviews yet" message="Be the first to review this book!" />
          ) : (
            <div className="space-y-4">
              {reviews.map(review => (
                <div key={review.id} className="card p-4">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <p className="font-semibold text-gray-900">{review.user.name}</p>
                      <div className="flex gap-1">
                        {[...Array(5)].map((_, i) => (
                          <Star
                            key={i}
                            className={`w-4 h-4 ${
                              i < review.rating ? 'fill-yellow-400 text-yellow-400' : 'text-gray-300'
                            }`}
                          />
                        ))}
                      </div>
                    </div>
                    <span className="text-xs text-gray-600">
                      {new Date(review.created_at).toLocaleDateString()}
                    </span>
                  </div>
                  <p className="text-gray-700 text-sm">{review.comment}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
