import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { wishlistAPI } from '../services/api'
import { LoadingSpinner, EmptyState, ErrorMessage } from '../components/Common'
import { Trash2, ShoppingCart } from 'lucide-react'
import { useCart } from '../contexts/CartContext'

export default function Wishlist() {
  const [wishlist, setWishlist] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const { addToCart } = useCart()

  useEffect(() => {
    fetchWishlist()
  }, [])

  const fetchWishlist = async () => {
    setLoading(true)
    try {
      const response = await wishlistAPI.get()
      setWishlist(response.data.data)
    } catch (err) {
      setError('Failed to fetch wishlist')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleRemoveItem = async (itemId) => {
    try {
      await wishlistAPI.remove(itemId)
      await fetchWishlist()
    } catch (err) {
      setError('Failed to remove item')
    }
  }

  const handleAddToCart = async (bookId) => {
    const success = await addToCart(bookId, 1)
    if (success) {
      alert('Added to cart!')
    }
  }

  const handleClear = async () => {
    if (window.confirm('Are you sure you want to clear your wishlist?')) {
      try {
        await wishlistAPI.clear()
        setWishlist(null)
      } catch (err) {
        setError('Failed to clear wishlist')
      }
    }
  }

  if (loading) return <LoadingSpinner />

  if (!wishlist || !wishlist.items || wishlist.items.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <EmptyState
          icon="❤️"
          title="Your wishlist is empty"
          message="Add books to your wishlist to save them for later"
        />
        <div className="flex justify-center mt-6">
          <Link to="/" className="btn-primary">
            Browse Books
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {error && <ErrorMessage message={error} onDismiss={() => setError(null)} />}

      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">My Wishlist</h1>
        <button
          onClick={handleClear}
          className="btn-danger"
        >
          Clear Wishlist
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {wishlist.items.map(item => (
          <div key={item.id} className="card overflow-hidden">
            {/* Book Image */}
            <div className="w-full h-40 bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center text-5xl">
              📖
            </div>

            {/* Book Info */}
            <div className="p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-2 line-clamp-2">
                {item.book.title}
              </h3>
              <p className="text-gray-600 text-sm mb-2">{item.book.authors}</p>
              <p className="text-blue-600 text-sm mb-4">#{item.book.genre}</p>

              {/* Price */}
              <p className="text-2xl font-bold text-blue-600 mb-4">
                ${item.book.price}
              </p>

              {/* Actions */}
              <div className="flex gap-2">
                <button
                  onClick={() => handleAddToCart(item.book.id)}
                  className="flex-1 btn-primary text-sm flex items-center justify-center gap-1"
                >
                  <ShoppingCart className="w-4 h-4" />
                  Add to Cart
                </button>
                <button
                  onClick={() => handleRemoveItem(item.id)}
                  className="flex-1 btn-danger text-sm flex items-center justify-center gap-1"
                >
                  <Trash2 className="w-4 h-4" />
                  Remove
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
