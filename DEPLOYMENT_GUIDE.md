# MediDocs AI - Complete Deployment Guide

## 🚀 Deployment Options

### Option 1: Vercel (Frontend) + Railway (Backend) - Recommended

#### Step 1: Database Setup (MongoDB Atlas - Free)
1. Go to [MongoDB Atlas](https://cloud.mongodb.com/)
2. Create free account and cluster
3. Create database user with password
4. Get connection string: `mongodb+srv://username:password@cluster.mongodb.net/database`

#### Step 2: Backend Deployment (Railway)
1. Go to [Railway](https://railway.app/)
2. Connect GitHub repository
3. Deploy the `backend` folder
4. Set environment variables in Railway dashboard:
   ```
   MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/database
   DB_NAME=medidocs_ai
   CORS_ORIGINS=*
   EMERGENT_LLM_KEY=sk-emergent-d4aB894Ea383fAaFf6
   ```
5. Copy the Railway deployment URL (e.g., `https://your-app.railway.app`)

#### Step 3: Frontend Deployment (Vercel)
1. Go to [Vercel](https://vercel.com/)
2. Connect GitHub repository
3. Set root directory to `frontend`
4. Set environment variable:
   ```
   REACT_APP_BACKEND_URL=https://your-railway-backend-url
   ```
5. Deploy

### Option 2: All-in-One Vercel Deployment

1. Use the provided `vercel.json` configuration
2. Set environment variables in Vercel dashboard:
   ```
   MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/database
   DB_NAME=medidocs_ai
   CORS_ORIGINS=*
   EMERGENT_LLM_KEY=sk-emergent-d4aB894Ea383fAaFf6
   ```
3. Deploy entire repository to Vercel

### Option 3: Self-Hosting

#### Frontend (Static Hosting)
```bash
cd frontend
npm install
npm run build
# Upload 'build' folder to any static hosting service
```

#### Backend (VPS/Cloud Server)
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001
```

## 📋 Environment Variables Guide

### Frontend Environment Variables
Create `frontend/.env`:
```
REACT_APP_BACKEND_URL=https://your-backend-url-here
```

### Backend Environment Variables
Create `backend/.env`:
```
MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/database
DB_NAME=medidocs_ai
CORS_ORIGINS=*
EMERGENT_LLM_KEY=sk-emergent-d4aB894Ea383fAaFf6
```

## 🔧 Platform-Specific Instructions

### Vercel Deployment
1. Connect GitHub repo
2. Import project
3. Set build settings:
   - Framework: Create React App
   - Root Directory: `frontend` (if deploying only frontend)
4. Set environment variables
5. Deploy

### Railway Deployment (Backend)
1. Connect GitHub repo
2. Select backend folder
3. Railway auto-detects Python app
4. Set environment variables
5. Deploy

### Render Deployment (Backend Alternative)
1. Connect GitHub repo
2. Create new Web Service
3. Set:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
4. Set environment variables
5. Deploy

### Netlify Deployment (Frontend Alternative)
1. Connect GitHub repo
2. Set:
   - Base directory: `frontend`
   - Build command: `npm run build`
   - Publish directory: `frontend/build`
3. Set environment variables
4. Deploy

## 🗃️ Database Options

### MongoDB Atlas (Free - Recommended)
- 512MB free storage
- Shared cluster
- Perfect for MVP and small applications

### MongoDB Compass (Local Development)
- For local testing only
- Update MONGO_URL to `mongodb://localhost:27017`

## 🔑 API Key Management

### Using Emergent LLM Key (Provided)
```
EMERGENT_LLM_KEY=sk-emergent-d4aB894Ea383fAaFf6
```

### Using Your Own Gemini Key
1. Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Replace in environment variables
3. Update backend code to use Google's official SDK if needed

## 🧪 Testing Your Deployment

### 1. Test Backend API
```bash
curl https://your-backend-url/api/
# Should return: {"message":"Health Document Analysis API"}
```

### 2. Test Document Analysis
```bash
curl -X POST https://your-backend-url/api/analyze-document \
  -F "file=@sample.txt;type=text/plain"
```

### 3. Test Frontend
- Visit your frontend URL
- Try uploading a document
- Verify analysis results display correctly

## 🐛 Troubleshooting

### Common Issues:
1. **CORS Error**: Ensure CORS_ORIGINS includes your frontend domain
2. **Database Connection**: Check MongoDB connection string format
3. **API Key Error**: Verify Emergent LLM key is correctly set
4. **File Upload Error**: Ensure backend has proper file handling permissions

### Debug Steps:
1. Check environment variables are set correctly
2. View deployment logs on your hosting platform
3. Test API endpoints individually
4. Verify database connection

## 💰 Cost Estimation

### Free Tier Hosting:
- **MongoDB Atlas**: Free (512MB)
- **Vercel**: Free (hobby projects)
- **Railway**: $5/month credit (sufficient for small apps)
- **Render**: Free with limitations

### Paid Options:
- **Vercel Pro**: $20/month
- **Railway**: Pay-as-you-go after free credit
- **MongoDB Atlas**: $9/month for dedicated cluster

## 🔄 Updates and Maintenance

### Updating Your Deployment:
1. Push changes to GitHub
2. Auto-deployment will trigger (if configured)
3. Or manually redeploy on your hosting platform

### Monitoring:
- Check deployment logs for errors
- Monitor API usage
- Keep API keys secure and rotate regularly

Ready to deploy? Choose your preferred option and follow the steps above!