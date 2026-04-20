import { createContext, useContext, useState, useEffect } from 'react'
import { cartAPI } from '../services/api'
import { useAuth } from './AuthContext'

const CartContext = createContext()

export const CartProvider = ({ children }) => {
  const [cart, setCart] = useState(null)
  const [loading, setLoading] = useState(false)
  const { isAuthenticated } = useAuth()

  const fetchCart = async () => {
    if (!isAuthenticated) return
    setLoading(true)
    try {
      const response = await cartAPI.get()
      setCart(response.data.data)
    } catch (err) {
      console.error('Failed to fetch cart:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      fetchCart()
    }
  }, [isAuthenticated])

  const addToCart = async (bookId, quantity = 1) => {
    try {
      await cartAPI.add(bookId, quantity)
      await fetchCart()
      return true
    } catch (err) {
      console.error('Failed to add to cart:', err)
      return false
    }
  }

  const updateCart = async (itemId, quantity) => {
    try {
      await cartAPI.update(itemId, quantity)
      await fetchCart()
      return true
    } catch (err) {
      console.error('Failed to update cart:', err)
      return false
    }
  }

  const removeFromCart = async (itemId) => {
    try {
      await cartAPI.remove(itemId)
      await fetchCart()
      return true
    } catch (err) {
      console.error('Failed to remove from cart:', err)
      return false
    }
  }

  const clearCart = async () => {
    try {
      await cartAPI.clear()
      setCart(null)
      return true
    } catch (err) {
      console.error('Failed to clear cart:', err)
      return false
    }
  }

  const checkout = async () => {
    try {
      const response = await cartAPI.checkout()
      await fetchCart()
      return response.data.data
    } catch (err) {
      console.error('Failed to checkout:', err)
      return null
    }
  }

  return (
    <CartContext.Provider value={{
      cart,
      loading,
      addToCart,
      updateCart,
      removeFromCart,
      clearCart,
      checkout,
      refreshCart: fetchCart
    }}>
      {children}
    </CartContext.Provider>
  )
}

export const useCart = () => {
  const context = useContext(CartContext)
  if (!context) {
    throw new Error('useCart must be used within CartProvider')
  }
  return context
}
