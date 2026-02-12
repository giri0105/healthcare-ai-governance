# 🌐 Deploy MediGuard AI Backend Online - Quick Guide

Choose the easiest deployment platform for your needs. All offer free tiers!

---

## 🚀 Option 1: Railway.app (RECOMMENDED - Fastest)

**Pros:** Free tier, automatic deployments, PostgreSQL included, no credit card needed for trial

### Steps:

1. **Sign up at Railway.app**
   - Go to https://railway.app
   - Sign in with GitHub

2. **Create New Project**
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will auto-detect Python/FastAPI

3. **Add PostgreSQL Database**
   - Click "+ New" → "Database" → "PostgreSQL"
   - Railway auto-creates `DATABASE_URL` environment variable

4. **Set Environment Variables**
   - Go to your service → "Variables" tab
   - Add these:
   ```
   ENVIRONMENT=production
   APP_NAME=MediGuard AI Healthcare Governance Platform
   APP_VERSION=2.0.0
   LOG_LEVEL=INFO
   ALLOWED_ORIGINS=*
   SECRET_KEY=your-secret-key-min-32-characters-generate-random
   GEMINI_API_KEY=your-google-gemini-api-key
   SUPABASE_URL=your-supabase-url (optional)
   SUPABASE_KEY=your-supabase-key (optional)
   ```

5. **Deploy**
   - Railway automatically deploys on git push
   - Get your URL: `https://your-app.railway.app`

6. **Update Frontend**
   - In your Next.js app, update API URL
   - Create `.env.local`:
   ```
   NEXT_PUBLIC_API_URL=https://your-app.railway.app
   ```

**Cost:** Free tier includes $5/month credit (~500 hours runtime)

---

## 🎨 Option 2: Render.com

**Pros:** Free tier, easy setup, PostgreSQL included

### Steps:

1. **Sign up at Render.com**
   - Go to https://render.com
   - Sign in with GitHub

2. **Create New Web Service**
   - Dashboard → "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render detects `render.yaml` automatically

3. **Or Manual Setup:**
   - "New +" → "Web Service"
   - Connect repo
   - Settings:
     - **Name:** mediguard-ai-backend
     - **Runtime:** Python 3
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT --workers 2`
     - **Plan:** Free

4. **Add PostgreSQL Database**
   - "New +" → "PostgreSQL"
   - Name: mediguard-postgres
   - Copy connection string

5. **Environment Variables**
   - In web service → "Environment" tab:
   ```
   DATABASE_URL=<from-postgres-database>
   ENVIRONMENT=production
   LOG_LEVEL=INFO
   ALLOWED_ORIGINS=*
   SECRET_KEY=<generate-random-32-chars>
   GEMINI_API_KEY=<your-key>
   ```

6. **Deploy**
   - Click "Manual Deploy" → "Deploy latest commit"
   - URL: `https://mediguard-ai-backend.onrender.com`

**Cost:** Free tier (service spins down after 15 min inactivity, cold start ~30s)

---

## ✈️ Option 3: Fly.io

**Pros:** Fast, global edge network, generous free tier

### Steps:

1. **Install Fly CLI**
   ```powershell
   # Windows (PowerShell)
   iwr https://fly.io/install.ps1 -useb | iex
   ```

2. **Sign Up & Login**
   ```bash
   fly auth signup
   fly auth login
   ```

3. **Navigate to Backend**
   ```bash
   cd backend
   ```

4. **Launch App**
   ```bash
   fly launch --dockerfile Dockerfile --name mediguard-ai-backend
   ```
   - Choose region closest to you
   - Say "Yes" to create PostgreSQL database
   - Say "Yes" to deploy now

5. **Set Environment Variables**
   ```bash
   fly secrets set ENVIRONMENT=production
   fly secrets set GEMINI_API_KEY=your-api-key
   fly secrets set ALLOWED_ORIGINS=*
   fly secrets set SECRET_KEY=your-secret-key-32-chars
   ```

6. **Deploy**
   ```bash
   fly deploy
   ```
   - URL: `https://mediguard-ai-backend.fly.dev`

7. **Check Status**
   ```bash
   fly status
   fly logs
   ```

**Cost:** Free tier includes 3 shared VMs, 3GB storage

---

## 🔑 Required API Keys

### Google Gemini API Key (Required for Chatbot)
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Set as `GEMINI_API_KEY` environment variable

### Supabase (Optional - for advanced features)
1. Go to https://supabase.com
2. Create new project
3. Get API URL and anon key from project settings
4. Set `SUPABASE_URL` and `SUPABASE_KEY`

---

## 📱 Update Frontend to Use Online Backend

### After deploying backend, update your Next.js frontend:

1. **Create `.env.local` in frontend root:**
   ```bash
   # Railway
   NEXT_PUBLIC_API_URL=https://your-app.railway.app
   
   # Render
   NEXT_PUBLIC_API_URL=https://mediguard-ai-backend.onrender.com
   
   # Fly.io
   NEXT_PUBLIC_API_URL=https://mediguard-ai-backend.fly.dev
   ```

2. **Update API calls** (if hardcoded):
   - Find all `http://localhost:8000` references
   - Replace with `process.env.NEXT_PUBLIC_API_URL`

3. **Example update in lib/api files:**
   ```typescript
   const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
   
   export async function queryChatbot(message: string) {
     const response = await fetch(`${API_URL}/api/chatbot/query`, {
       method: 'POST',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify({ message })
     });
     return response.json();
   }
   ```

4. **Deploy Frontend to Vercel (FREE):**
   ```bash
   # Install Vercel CLI
   npm i -g vercel
   
   # Deploy
   vercel
   
   # Add environment variable in Vercel dashboard
   # Settings → Environment Variables → NEXT_PUBLIC_API_URL
   ```

---

## ✅ Verify Deployment

Test your deployed backend:

```bash
# Health check
curl https://your-deployed-url.com/health

# API docs
https://your-deployed-url.com/api/docs

# Test chatbot endpoint
curl -X POST https://your-deployed-url.com/api/chatbot/query \
  -H "Content-Type: application/json" \
  -d '{"message": "What is HIPAA compliance?"}'
```

---

## 🆘 Troubleshooting

### Issue: "Application Error" or 502 Bad Gateway
- **Solution:** Check logs in your platform dashboard
- Ensure all environment variables are set
- Verify PORT is set correctly (automatically provided by platforms)

### Issue: "Database connection failed"
- **Solution:** Check `DATABASE_URL` is set correctly
- Format: `postgresql+asyncpg://user:pass@host:5432/db`
- For Railway/Render: Use auto-generated connection string

### Issue: "CORS error" from frontend
- **Solution:** Update `ALLOWED_ORIGINS` in backend:
  ```
  ALLOWED_ORIGINS=https://your-frontend.vercel.app,http://localhost:3000,*
  ```

### Issue: Slow cold starts (Render free tier)
- **Solution:** Use Railway or Fly.io, or upgrade to Render paid plan
- Alternative: Set up a cron job to ping your app every 10 minutes

---

## 🎯 Recommendation

**For beginners:** Start with **Railway.app**
- No credit card needed for trial
- Automatic deployments
- PostgreSQL included
- Easiest setup

**For production:** Use **Fly.io**
- Faster performance
- Better free tier limits
- Global edge network

**For advanced users:** Use **IBM Cloud** (see `IBM_CLOUD_DEPLOYMENT.md`)
- Enterprise-grade
- IBM Watsonx.governance integration
- Best for compliance-heavy deployments

---

## 💡 Next Steps

1. Choose a platform (Railway recommended)
2. Deploy backend following steps above
3. Get your deployed URL
4. Update frontend `.env.local` with backend URL
5. Deploy frontend to Vercel
6. Test end-to-end

**Your MediGuard AI chatbot will be live worldwide!** 🌍
