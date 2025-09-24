# MediDocs AI - Health Document Analysis

A comprehensive health sector LLM application powered by **Gemini 1.5 Pro** for analyzing medical documents and providing detailed insights.

## Features

- 📄 **Document Upload**: Support for PDF, DOCX, and TXT files
- 🧠 **AI Analysis**: Powered by Gemini 1.5 Pro for comprehensive medical analysis
- 📊 **Structured Results**: Executive summaries, insights, tips, recommendations, risk assessments
- 📚 **Analysis History**: Save and manage previous analyses
- 💻 **Professional UI**: Clean, medical-themed interface with responsive design

## Tech Stack

- **Frontend**: React 19 with Shadcn UI components
- **Backend**: FastAPI with Python
- **Database**: MongoDB
- **AI**: Gemini 1.5 Pro via Emergent Integrations
- **Styling**: Tailwind CSS

## Deployment Options

### Option 1: Vercel (Recommended for Frontend + Serverless Backend)

1. **Frontend Deployment**:
   ```bash
   # Deploy frontend to Vercel
   cd frontend
   npm install
   npm run build
   # Upload to Vercel or use Vercel CLI
   ```

2. **Backend Deployment**:
   - Use Vercel Functions for serverless FastAPI
   - Or deploy backend separately on Railway/Render

### Option 2: Alternative Hosting

- **Frontend**: Vercel, Netlify, GitHub Pages
- **Backend**: Railway, Render, Fly.io
- **Database**: MongoDB Atlas (free tier available)

## Environment Variables

### Frontend (.env)
```
REACT_APP_BACKEND_URL=your_backend_url_here
```

### Backend (.env)
```
MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/database
DB_NAME=medidocs_ai
CORS_ORIGINS=*
EMERGENT_LLM_KEY=your_gemini_key_here
```

## Setup Instructions

### 1. Database Setup (MongoDB Atlas)
- Create free MongoDB Atlas account
- Create new cluster
- Get connection string
- Update MONGO_URL in backend/.env

### 2. API Key Setup
- Use Emergent LLM key: `sk-emergent-d4aB894Ea383fAaFf6`
- Or get your own Gemini API key from Google AI Studio

### 3. Local Development
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8001

# Frontend
cd frontend
npm install
npm start
```

### 4. Deployment

#### Vercel Deployment:
1. Connect GitHub repo to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push

#### Alternative Backend Hosting:
```bash
# For Railway/Render
cd backend
# Follow platform-specific deployment guides
```

## API Endpoints

- `GET /api/` - Health check
- `POST /api/analyze-document` - Upload and analyze document
- `GET /api/analyses` - Get all analyses
- `GET /api/analysis/{id}` - Get specific analysis
- `DELETE /api/analysis/{id}` - Delete analysis

## File Structure

```
medidocs-ai/
├── frontend/          # React application
│   ├── src/
│   │   ├── App.js    # Main application
│   │   ├── App.css   # Styling
│   │   └── components/ui/  # Shadcn components
│   ├── package.json
│   └── .env
├── backend/           # FastAPI application
│   ├── server.py     # Main server file
│   ├── requirements.txt
│   └── .env
├── vercel.json       # Vercel configuration
└── README.md
```

## Usage

1. Visit the deployed application
2. Upload a health document (PDF, DOCX, or TXT)
3. Click "Analyze Document"
4. View comprehensive analysis results in organized tabs:
   - Summary
   - Medical Insights
   - Health Tips
   - Recommendations
   - Risk Assessments
   - Important Findings
5. Access analysis history from the sidebar

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the GitHub repository.