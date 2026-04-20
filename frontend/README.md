# 📚 Bookstore Frontend

A modern, professional React frontend for the Bookstore Management REST API.

## ✨ Features

- **User Authentication**
  - Register new users
  - JWT-based login/logout
  - Secure token storage

- **Book Management**
  - Browse all books
  - Advanced search and filtering (price, genre, rating, stock)
  - View top-rated books
  - Book details with reviews

- **Shopping Cart**
  - Add/remove items
  - Update quantities
  - Checkout and place orders
  - Order summary with totals

- **Wishlist**
  - Save favorite books
  - Manage wishlist items
  - Add wishlist items to cart

- **Order Management**
  - View order history
  - Track order status
  - Payment status

- **Reviews & Ratings**
  - Read reviews from other customers
  - Add your own reviews with ratings
  - View average ratings and review count

## 🎨 Design

- **Modern UI** - Clean, professional design with Tailwind CSS
- **Responsive** - Works perfectly on mobile, tablet, and desktop
- **E-commerce Style** - Familiar layout inspired by Amazon
- **Card-based Layout** - Easy to scan and navigate
- **Loading States** - Smooth loading indicators
- **Error Handling** - User-friendly error messages

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ (get it from [nodejs.org](https://nodejs.org/))
- Django backend running on `http://127.0.0.1:8000`

### Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will open at `http://localhost:3000`

### Build for Production

```bash
npm run build
npm run preview
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── Navbar.jsx
│   │   ├── BookCard.jsx
│   │   ├── ProtectedRoute.jsx
│   │   └── Common.jsx
│   ├── contexts/            # Context API (auth, cart)
│   │   ├── AuthContext.jsx
│   │   └── CartContext.jsx
│   ├── pages/               # Page components
│   │   ├── Home.jsx
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── BookDetail.jsx
│   │   ├── Cart.jsx
│   │   ├── Wishlist.jsx
│   │   ├── Orders.jsx
│   │   └── TopRated.jsx
│   ├── services/            # API calls
│   │   └── api.js
│   ├── App.jsx              # Main app component
│   ├── main.jsx             # Entry point
│   └── index.css            # Global styles
├── index.html               # HTML template
├── vite.config.js           # Vite configuration
├── tailwind.config.js       # Tailwind CSS config
├── postcss.config.js        # PostCSS config
└── package.json             # Dependencies
```

## 🔑 Key Components

### Contexts (State Management)

**AuthContext**
- Manages user authentication
- JWT token storage
- Login/register/logout
- Protected route access

**CartContext**
- Manages shopping cart
- Add/remove/update items
- Cart totals calculation
- Checkout process

### Services

**api.js**
- Centralized API calls with Axios
- JWT token injection
- Error handling
- Base URL configuration
- Pre-configured endpoints

### Components

**Navbar** - Navigation bar with cart/wishlist indicators
**BookCard** - Reusable book display card
**ProtectedRoute** - Wrapper for authenticated pages
**Common** - Reusable UI components (Loading, Error, Success)

## 🔐 Authentication Flow

1. User registers with email/password
2. Backend returns JWT token
3. Token stored in localStorage
4. Token sent with every API request
5. Automatic logout on token expiration
6. Redirect to login on 401 error

## 🌐 API Integration

All API calls go through `src/services/api.js`:

```javascript
// Example: Add to cart
import { cartAPI } from '../services/api'

const response = await cartAPI.add(bookId, quantity)
```

### API Endpoints Used

```
POST   /api/register/           - Register user
POST   /api/login/              - Login user

GET    /api/books/              - List books
GET    /api/books/{id}/         - Book details
GET    /api/books/top-rated/    - Top-rated books
GET    /api/books/{id}/reviews/ - Book reviews
POST   /api/books/{id}/reviews/add/ - Add review

GET    /api/cart/               - Get cart
POST   /api/cart/               - Add to cart
PATCH  /api/cart/{id}/          - Update item
DELETE /api/cart/{id}/remove/   - Remove item
POST   /api/cart/checkout/      - Checkout

GET    /api/wishlist/           - Get wishlist
POST   /api/wishlist/           - Add to wishlist
DELETE /api/wishlist/{id}/      - Remove item

GET    /api/orders/             - Get orders
```

## 🎨 Styling

Styled with **Tailwind CSS** for:
- Fast development
- Consistent design
- Responsive utilities
- Custom utility classes in `src/index.css`

### Custom Classes

```css
.btn-primary      /* Blue button */
.btn-secondary    /* Gray button */
.btn-danger       /* Red button */
.card             /* Card container */
.input-field      /* Form input */
.badge            /* Small badge */
```

## ⚙️ Configuration

### Backend URL

Change in `src/services/api.js`:

```javascript
const API_BASE_URL = 'http://YOUR-BACKEND-URL/api'
```

### Vite Config

Development proxy to backend:

```javascript
// vite.config.js
proxy: {
  '/api': {
    target: 'http://127.0.0.1:8000',
    changeOrigin: true,
  }
}
```

## 🧪 Testing the App

### Test Account (if created in backend)

```
Email: admin@example.com
Password: 123456
```

### Test Flow

1. **Register** - Create new account
2. **Browse** - Search and filter books
3. **Add to Cart** - Add items to shopping cart
4. **Wishlist** - Save favorite books
5. **Checkout** - Place order from cart
6. **Orders** - View order history
7. **Reviews** - Leave book reviews

## 🐛 Troubleshooting

### "Cannot find module" errors
```bash
npm install
```

### Port already in use
```bash
npm run dev -- --port 3001
```

### Backend connection failed
- Ensure backend is running on port 8000
- Check `API_BASE_URL` in `src/services/api.js`
- Check browser console for CORS errors

### Token errors
- Clear localStorage: `localStorage.clear()`
- Re-login to get new token

## 📱 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## 🚢 Deployment

### Build

```bash
npm run build
```

Outputs to `dist/` folder

### Deploy to Netlify/Vercel/GitHub Pages

1. Connect your Git repository
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Set environment variable for API URL

### Docker (Optional)

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM node:18-alpine
WORKDIR /app
RUN npm install -g serve
COPY --from=build /app/dist ./dist
EXPOSE 3000
CMD ["serve", "-s", "dist", "-l", "3000"]
```

## 📝 Environment Variables

Create `.env.local` (optional):

```env
VITE_API_URL=http://127.0.0.1:8000/api
```

Use in code:

```javascript
const API_URL = import.meta.env.VITE_API_URL
```

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request

## 📄 License

MIT License

## 💡 Tips

- **Performance**: Cart/wishlist auto-load on auth
- **UX**: Success/error messages appear for 3 seconds
- **Mobile**: Full responsive design
- **Accessibility**: Semantic HTML, good color contrast
- **SEO**: Proper meta tags (add in index.html)

## 🔗 Related

- [Backend API Documentation](../ENHANCEMENT_GUIDE.md)
- [Swagger API Docs](http://127.0.0.1:8000/api/docs/)

## 📞 Support

For issues or questions:
1. Check console for error messages
2. Verify backend is running
3. Check network tab in DevTools
4. Ensure tokens are valid

---

**Happy Shopping! 📚✨**
