import { Link } from 'react-router-dom'
import { Heart, ShoppingCart, Star } from 'lucide-react'
import { useState } from 'react'
import { useCart } from '../contexts/CartContext'
import { useWishlist } from '../contexts/WishlistContext'
import { useAuth } from '../contexts/AuthContext'

export default function BookCard({ book, onWishlistChange }) {
  const { addToCart } = useCart()
  const { isInWishlist, getWishlistItemId, addToWishlist, removeFromWishlist } = useWishlist()
  const { isAuthenticated } = useAuth()
  const [loading, setLoading] = useState(false)

  const isBookInWishlist = isInWishlist(book.id)

  const handleAddToCart = async (e) => {
    e.preventDefault()
    if (!isAuthenticated) {
      alert('Please login to add items to cart')
      return
    }
    setLoading(true)
    const success = await addToCart(book.id, 1)
    if (success) {
      alert(`${book.title} added to cart!`)
    } else {
      alert('Failed to add item to cart')
    }
    setLoading(false)
  }

  const handleWishlist = async (e) => {
    e.preventDefault()
    if (!isAuthenticated) {
      alert('Please login to manage wishlist')
      return
    }
    setLoading(true)
    try {
      if (isBookInWishlist) {
        const itemId = getWishlistItemId(book.id)
        if (itemId) {
          await removeFromWishlist(itemId)
        }
      } else {
        await addToWishlist(book.id)
      }
      onWishlistChange?.()
    } catch (err) {
      console.error('Failed to update wishlist:', err)
      alert('Failed to update wishlist')
    } finally {
      setLoading(false)
    }
  }

  const averageRating = book.average_rating || 0
  const stars = Math.round(averageRating)

  const coverImage = book.image_url ? (
    <img
      src={book.image_url}
      alt={book.title}
      className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
    />
  ) : (
    <div className="flex h-full w-full items-center justify-center text-7xl">📖</div>
  )

  const stockBadge = book.in_stock ? (
    <span className="absolute top-4 right-4 rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
      In Stock
    </span>
  ) : (
    <span className="absolute top-4 right-4 rounded-full bg-rose-100 px-3 py-1 text-xs font-semibold text-rose-700">
      Out of Stock
    </span>
  )

  return (
    <div className="card group overflow-hidden transform transition-all duration-300 hover:-translate-y-1 hover:shadow-2xl h-full flex flex-col">
      <div className="relative overflow-hidden rounded-[1.75rem] h-56 bg-gradient-to-br from-slate-50 via-slate-100 to-sky-50">
        {coverImage}
        {stockBadge}
      </div>

      <div className="p-5 flex-1 flex flex-col gap-4">
        <div>
          <Link
            to={`/book/${book.id}`}
            className="text-slate-900 text-lg font-semibold line-clamp-2 hover:text-sky-600 transition"
          >
            {book.title}
          </Link>
        </div>

        {/* Authors */}
        <p className="text-sm text-slate-500 mb-2">{book.authors}</p>

        {/* Genre */}
        <p className="mt-3 inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          #{book.genre}
        </p>

        {/* Rating */}
        <div className="flex items-center gap-1 mb-3">
          <div className="flex gap-0.5">
            {[...Array(5)].map((_, i) => (
              <Star
                key={i}
                className={`w-4 h-4 ${
                  i < stars ? 'fill-yellow-400 text-yellow-400' : 'text-gray-300'
                }`}
              />
            ))}
          </div>
          <span className="text-xs text-gray-600">
            {book.average_rating ? book.average_rating.toFixed(1) : 'N/A'} ({book.review_count || 0})
          </span>
        </div>

        {/* Price */}
        <p className="text-2xl font-bold text-blue-600 mb-4">${book.price}</p>

        {/* Actions */}
        <div className="mt-auto flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm text-slate-500">Price</p>
            <p className="text-2xl font-bold text-sky-600">${book.price}</p>
          </div>
          <div className="grid w-full gap-2 sm:w-auto sm:grid-flow-col">
            <button
              onClick={handleAddToCart}
              disabled={!book.in_stock || loading || !isAuthenticated}
              className="btn-primary text-sm w-full disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Add to Cart
            </button>
            <button
              onClick={handleWishlist}
              disabled={loading || !isAuthenticated}
              className={`rounded-3xl border px-3 py-2 text-sm font-medium transition ${isBookInWishlist ? 'border-rose-200 bg-rose-50 text-rose-700 hover:bg-rose-100' : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'}`}
            >
              <Heart className="inline-block w-4 h-4 align-middle" />
              <span className="ml-2">Wishlist</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
