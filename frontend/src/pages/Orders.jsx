import { useEffect, useState } from 'react'
import { ordersAPI } from '../services/api'
import { LoadingSpinner, EmptyState } from '../components/Common'
import { Package, MapPin, CreditCard } from 'lucide-react'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchOrders()
  }, [])

  const fetchOrders = async () => {
    setLoading(true)
    try {
      const response = await ordersAPI.getAll()
      const ordersData = response.data.data?.results || response.data.results || response.data
      setOrders(Array.isArray(ordersData) ? ordersData : [])
    } catch (err) {
      console.error('Failed to fetch orders:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <LoadingSpinner />

  if (orders.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <EmptyState
          icon="📦"
          title="No orders yet"
          message="Start shopping to place your first order"
        />
      </div>
    )
  }

  const getStatusColor = (status) => {
    switch(status) {
      case 'Pending': return 'bg-yellow-100 text-yellow-800'
      case 'Shipped': return 'bg-blue-100 text-blue-800'
      case 'Delivered': return 'bg-green-100 text-green-800'
      case 'Cancelled': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Order History</h1>

      <div className="space-y-4">
        {orders.map(order => (
          <div key={order.id} className="card p-6">
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
              
              {/* Order ID */}
              <div>
                <p className="text-xs text-gray-600 mb-1">Order ID</p>
                <p className="font-semibold text-gray-900">#{order.order_id || order.id}</p>
              </div>

              {/* Date */}
              <div>
                <p className="text-xs text-gray-600 mb-1">Order Date</p>
                <p className="font-semibold text-gray-900">
                  {new Date(order.created_at).toLocaleDateString()}
                </p>
              </div>

              {/* Amount */}
              <div>
                <p className="text-xs text-gray-600 mb-1">Total Amount</p>
                <p className="font-bold text-blue-600">${order.total_amount}</p>
              </div>

              {/* Order Status */}
              <div>
                <p className="text-xs text-gray-600 mb-1">Order Status</p>
                <span className={`badge ${getStatusColor(order.order_status)}`}>
                  {order.order_status}
                </span>
              </div>

              {/* Payment Status */}
              <div>
                <p className="text-xs text-gray-600 mb-1">Payment</p>
                <span className={`badge ${order.payment_status === 'Paid' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}`}>
                  {order.payment_status}
                </span>
              </div>
            </div>

            {/* Items */}
            {order.items && order.items.length > 0 && (
              <div className="mt-4 pt-4 border-t">
                <p className="text-sm font-medium text-gray-700 mb-2">Items:</p>
                <div className="space-y-1">
                  {order.items.map(item => (
                    <p key={item.id} className="text-sm text-gray-600">
                      {item.quantity}x {item.book.title} @ ${item.unit_price}
                    </p>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
