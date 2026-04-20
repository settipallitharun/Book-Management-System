export function LoadingSpinner() {
  return (
    <div className="flex justify-center items-center py-12">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
    </div>
  )
}

export function ErrorMessage({ message, onDismiss }) {
  return (
    <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg flex items-center gap-3 z-50">
      <span>❌</span>
      <span>{message}</span>
      {onDismiss && (
        <button onClick={onDismiss} className="ml-2 text-red-600 hover:text-red-800">
          ✕
        </button>
      )}
    </div>
  )
}

export function SuccessMessage({ message, onDismiss }) {
  return (
    <div className="fixed top-4 right-4 bg-green-50 border border-green-200 text-green-800 px-4 py-3 rounded-lg shadow-lg flex items-center gap-3 z-50">
      <span>✓</span>
      <span>{message}</span>
      {onDismiss && (
        <button onClick={onDismiss} className="ml-2 text-green-600 hover:text-green-800">
          ✕
        </button>
      )}
    </div>
  )
}

export function EmptyState({ icon = '📦', title = 'Nothing here', message = '' }) {
  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="text-6xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-gray-800 mb-2">{title}</h3>
      {message && <p className="text-gray-600">{message}</p>}
    </div>
  )
}
