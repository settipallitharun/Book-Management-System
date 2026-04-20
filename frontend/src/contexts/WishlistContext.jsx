import { createContext, useContext, useState, useEffect } from 'react'
import { wishlistAPI } from '../services/api'
import { useAuth } from './AuthContext'

const WishlistContext = createContext()

export const WishlistProvider = ({ children }) => {
  const [wishlist, setWishlist] = useState(null)
  const [loading, setLoading] = useState(false)
  const { isAuthenticated } = useAuth()

  const fetchWishlist = async () => {
    if (!isAuthenticated) return
    setLoading(true)
    try {
      const response = await wishlistAPI.get()
      setWishlist(response.data.data)
    } catch (err) {
      console.error('Failed to fetch wishlist:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      fetchWishlist()
    }
  }, [isAuthenticated])

  const addToWishlist = async (bookId) => {
    try {
      await wishlistAPI.add(bookId)
      await fetchWishlist()
      return true
    } catch (err) {
      console.error('Failed to add to wishlist:', err)
      return false
    }
  }

  const removeFromWishlist = async (itemId) => {
    try {
      await wishlistAPI.remove(itemId)
      await fetchWishlist()
      return true
    } catch (err) {
      console.error('Failed to remove from wishlist:', err)
      return false
    }
  }

  const clearWishlist = async () => {
    try {
      await wishlistAPI.clear()
      setWishlist(null)
      return true
    } catch (err) {
      console.error('Failed to clear wishlist:', err)
      return false
    }
  }

  // Helper function to check if a book is in wishlist
  const isInWishlist = (bookId) => {
    if (!wishlist || !wishlist.items) return false
    return wishlist.items.some(item => item.book.id === bookId)
  }

  // Helper function to get wishlist item ID for a book
  const getWishlistItemId = (bookId) => {
    if (!wishlist || !wishlist.items) return null
    const item = wishlist.items.find(item => item.book.id === bookId)
    return item ? item.id : null
  }

  return (
    <WishlistContext.Provider value={{
      wishlist,
      loading,
      addToWishlist,
      removeFromWishlist,
      clearWishlist,
      isInWishlist,
      getWishlistItemId,
      refreshWishlist: fetchWishlist
    }}>
      {children}
    </WishlistContext.Provider>
  )
}

export const useWishlist = () => {
  const context = useContext(WishlistContext)
  if (!context) {
    throw new Error('useWishlist must be used within a WishlistProvider')
  }
  return context
}