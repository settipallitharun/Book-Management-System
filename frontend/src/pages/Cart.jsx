import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useCart } from '../contexts/CartContext'
import { LoadingSpinner, EmptyState, SuccessMessage, ErrorMessage } from '../components/Common'
import { Trash2, Plus, Minus } from 'lucide-react'

export default function Cart() {
  const { cart, loading, updateCart, removeFromCart, checkout } = useCart()
  const navigate = useNavigate()
  const [checkoutLoading, setCheckoutLoading] = useState(false)
  const [message, setMessage] = useState(null)
  const [error, setError] = useState(null)

  const handleQuantityChange = async (itemId, newQuantity) => {
    if (newQuantity < 1) {
      await removeFromCart(itemId)
    } else {
      await updateCart(itemId, newQuantity)
    }
  }

  const handleCheckout = async () => {
    setCheckoutLoading(true)
    setError(null)
    try {
      const order = await checkout()
      if (order) {
        setMessage('Order placed successfully!')
        setTimeout(() => {
          navigate('/orders')
        }, 2000)
      }
    } catch (err) {
      setError('Failed to place order')
      console.error(err)
    } finally {
      setCheckoutLoading(false)
    }
  }

  if (loading) return <LoadingSpinner />

  if (!cart || !cart.items || cart.items.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <EmptyState
          icon="🛒"
          title="Your cart is empty"
          message="Start shopping to add items to your cart"
        />
        <div className="flex justify-center mt-6">
          <Link to="/" className="btn-primary">
            Continue Shopping
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {message && <SuccessMessage message={message} onDismiss={() => setMessage(null)} />}
      {error && <ErrorMessage message={error} onDismiss={() => setError(null)} />}

      <h1 className="text-3xl font-bold text-gray-900 mb-8">Shopping Cart</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Cart Items */}
        <div className="lg:col-span-2">
          <div className="card">
            {cart.items.map(item => (
              <div
                key={item.id}
                className="flex gap-4 p-6 border-b last:border-b-0 hover:bg-gray-50 transition"
              >
                {/* Book Image */}
                <div className="w-20 h-24 bg-gray-200 rounded flex-shrink-0 flex items-center justify-center text-3xl">
                  📖
                </div>

                {/* Item Details */}
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900">{item.book_title}</h3>
                  <p className="text-gray-600 text-sm">
                    ${item.book_price} × {item.quantity}
                  </p>
                  <p className="text-blue-600 font-bold mt-1">
                    Subtotal: ${item.subtotal}
                  </p>
                </div>

                {/* Quantity Controls */}
                <div className="flex flex-col items-end gap-2">
                  <div className="flex items-center gap-2 border border-gray-300 rounded-lg">
                    <button
                      onClick={() => handleQuantityChange(item.id, item.quantity - 1)}
                      className="p-1 hover:bg-gray-200 transition"
                    >
                      <Minus className="w-4 h-4" />
                    </button>
                    <span className="w-8 text-center font-medium">{item.quantity}</span>
                    <button
                      onClick={() => handleQuantityChange(item.id, item.quantity + 1)}
                      className="p-1 hover:bg-gray-200 transition"
                    >
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>

                  {/* Remove Button */}
                  <button
                    onClick={() => removeFromCart(item.id)}
                    className="text-red-600 hover:text-red-800 flex items-center gap-1 text-sm"
                  >
                    <Trash2 className="w-4 h-4" />
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Order Summary */}
        <div>
          <div className="card p-6 sticky top-20">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Order Summary</h2>

            <div className="space-y-3 mb-6 pb-6 border-b">
              <div className="flex justify-between text-gray-700">
                <span>Items ({cart.item_count})</span>
                <span>${cart.total_amount}</span>
              </div>
              <div className="flex justify-between text-gray-700">
                <span>Shipping</span>
                <span className="text-green-600 font-semibold">Free</span>
              </div>
              <div className="flex justify-between text-gray-700">
                <span>Tax</span>
                <span>$0.00</span>
              </div>
            </div>

            {/* Total */}
            <div className="flex justify-between items-center mb-6">
              <span className="text-lg font-bold text-gray-900">Total</span>
              <span className="text-2xl font-bold text-blue-600">${cart.total_amount}</span>
            </div>

            {/* Checkout Button */}
            <button
              onClick={handleCheckout}
              disabled={checkoutLoading || cart.items.length === 0}
              className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {checkoutLoading ? 'Processing...' : 'Proceed to Checkout'}
            </button>

            {/* Continue Shopping */}
            <Link
              to="/"
              className="w-full btn-secondary mt-3 text-center block"
            >
              Continue Shopping
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
