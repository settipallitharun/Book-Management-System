# 🚀 Frontend Setup & Installation Guide

## Quick Start (5 minutes)

### Step 1: Install Node.js

Download from [nodejs.org](https://nodejs.org/) (LTS version recommended)

Verify installation:
```bash
node --version
npm --version
```

### Step 2: Navigate to Frontend

```bash
cd frontend
```

### Step 3: Install Dependencies

```bash
npm install
```

### Step 4: Start Development Server

```bash
npm run dev
```

Open browser at: **http://localhost:3000** ✨

---

## 📋 Prerequisites

- Node.js 16+ (comes with npm)
- Django backend running on `http://127.0.0.1:8000`
- Backend migrations applied (`python manage.py migrate`)

## 🔧 Installation Steps

### 1. Backend Preparation

Before starting frontend, ensure backend is running:

```bash
# In the main project folder
python manage.py runserver
```

Backend should be accessible at: `http://127.0.0.1:8000/api/`

### 2. Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install all dependencies
npm install

# This will download ~200MB of packages, may take 2-3 minutes
```

### 3. Development Server

```bash
npm run dev
```

The app will:
- Start on `http://localhost:3000`
- Auto-refresh when you make changes
- Show errors in browser console

### 4. Login/Register

**First Time:**
- Click "Sign Up" to create account
- Enter name, email, password
- You'll be logged in automatically

**Or use demo account** (if created):
- Email: admin@example.com  
- Password: 123456

---

## 📁 Project Structure Explained

```
frontend/
├── src/
│   ├── components/       # Reusable UI components
│   ├── contexts/         # State management (auth, cart)
│   ├── pages/            # Full page components
│   ├── services/         # API calls & utilities
│   ├── App.jsx           # Main app
│   └── index.css         # Global styles
├── index.html            # HTML template
├── vite.config.js        # Build tool config
├── tailwind.config.js    # CSS framework config
└── package.json          # Dependencies list
```

---

## 🎮 Features to Try

### 1. Browse Books
- Go to Home page
- Use search box to find books
- Filter by genre, price, rating
- Sort by price or date

### 2. View Book Details
- Click on any book card
- See full description
- View reviews from other customers
- Add your own review

### 3. Add to Wishlist
- Click heart icon on book cards
- Manage in `/wishlist` page
- Move to cart from wishlist

### 4. Shopping Cart
- Click cart icon or "Add to Cart" button
- Adjust quantities
- See order summary
- Click "Checkout" to place order

### 5. Order History
- Go to "Orders" page (top right)
- See all your past orders
- Track order status
- View invoice details

---

## 🔗 API Connection

Frontend connects to backend at: `http://127.0.0.1:8000`

If backend is on different URL, change in `src/services/api.js`:

```javascript
const API_BASE_URL = 'http://YOUR-BACKEND-URL/api'
```

---

## 🛠️ Available Commands

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build locally
npm run preview

# Check code with ESLint
npm run lint
```

---

## 📝 Useful Tips

### Clear Cache
If you get strange errors, clear cache:
```bash
# Delete node_modules
rm -rf node_modules

# Reinstall
npm install
```

### Check npm version
```bash
npm --version
```

Should be 8+. If not, update:
```bash
npm install -g npm@latest
```

### Change Port
If port 3000 is in use:
```bash
npm run dev -- --port 3001
```

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
npm install
npm run dev
```

### Backend connection fails
1. Check backend is running: `python manage.py runserver`
2. Verify it's on `http://127.0.0.1:8000`
3. Check browser console for errors (F12)

### Port 3000 already in use
```bash
# Linux/Mac: Kill process
lsof -i :3000
kill -9 <PID>

# Windows: Use different port
npm run dev -- --port 3001
```

### Token/Login issues
```javascript
// Open browser console (F12) and run:
localStorage.clear()
// Then refresh page and login again
```

### Styling looks broken
- Clear browser cache (Ctrl+Shift+Delete)
- Restart dev server: `npm run dev`

---

## 📦 What Gets Installed

Main packages installed:
- **React** - UI library
- **React Router** - Page navigation
- **Axios** - API calls
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **Vite** - Fast build tool

Total size: ~200MB (node_modules)

---

## 🚀 Production Build

To create optimized build for deployment:

```bash
npm run build
```

Creates `dist/` folder with:
- Minified JavaScript
- Optimized CSS
- Compressed images
- Ready to deploy!

Deploy to:
- Vercel (easiest)
- Netlify
- GitHub Pages
- Any static host

---

## 🎓 Learning Resources

- [React Docs](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Axios Docs](https://axios-http.com)
- [Vite Docs](https://vitejs.dev)

---

## 📞 Common Issues

| Issue | Solution |
|-------|----------|
| Port 3000 in use | Use `--port 3001` |
| Module not found | Run `npm install` |
| Can't connect to API | Check backend is running |
| Styling broken | Restart dev server |
| Blank white page | Check browser console (F12) |
| Login doesn't work | Clear localStorage, check API URL |

---

## ✅ Checklist

- [ ] Node.js installed (`node --version`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Can access `http://localhost:3000`
- [ ] Can register/login
- [ ] Can browse books
- [ ] Can add to cart
- [ ] Can place order

---

## 🎉 You're Ready!

Once you see the bookstore homepage, you're all set!

**Features ready to use:**
✅ Browse books  
✅ Search & filter  
✅ Shopping cart  
✅ Wishlist  
✅ Order history  
✅ Reviews & ratings  
✅ User authentication  

---

**Enjoy shopping! 📚✨**

For backend setup, see [ENHANCEMENT_GUIDE.md](./ENHANCEMENT_GUIDE.md)
