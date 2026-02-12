# 🚀 MediGuard AI - Make Backend Work Online
## Complete Step-by-Step Guide

Your backend is currently running locally on `http://localhost:8000`. Let's deploy it online so it's accessible from anywhere!

---

## ✅ What Has Been Set Up

I've configured your project with:

1. **3 Deployment Options:**
   - ✅ Railway.app (RECOMMENDED - easiest, free)
   - ✅ Render.com (free tier, good for testing)
   - ✅ Fly.io (fast, global network)

2. **Centralized API Configuration:**
   - ✅ All frontend files now use `@/lib/config.ts`
   - ✅ No more hardcoded `localhost:8000` URLs
   - ✅ Easy to switch between local and production

3. **Deployment Files Created:**
   - ✅ `railway.json` - Railway configuration
   - ✅ `render.yaml` - Render configuration
   - ✅ `fly.toml` - Fly.io configuration
   - ✅ `.env.example` - Environment variables template
   - ✅ Deployment scripts and guides

---

## 🚀 QUICKEST METHOD: Railway.app (5 minutes)

### Option A: Using Railway Dashboard (No CLI needed)

1. **Go to Railway.app**
   ```
   https://railway.app
   ```

2. **Sign in with GitHub**
   - Click "Login" → "GitHub"
   - Authorize Railway

3. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Select the `backend` folder

4. **Add PostgreSQL Database**
   - Click "+ New" → "Database" → "PostgreSQL"
   - Railway automatically connects it

5. **Set Environment Variables**
   - Click your service → "Variables" tab
   - Click "New Variable" and add:
   
   ```
   ENVIRONMENT = production
   APP_NAME = MediGuard AI Healthcare Governance Platform
   APP_VERSION = 2.0.0
   LOG_LEVEL = INFO
   ALLOWED_ORIGINS = *
   GEMINI_API_KEY = your-api-key-here
   SECRET_KEY = generate-random-32-characters
   ```

   **Get Gemini API Key:**
   - Go to: https://makersuite.google.com/app/apikey
   - Click "Create API Key"
   - Copy and paste it

   **Generate SECRET_KEY:**
   - Use this PowerShell command:
   ```powershell
   -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
   ```

6. **Deploy!**
   - Railway automatically deploys
   - Wait 2-3 minutes
   - Click "Deployments" to see progress

7. **Get Your URL**
   - Click "Settings" → "Generate Domain"
   - Copy your URL: `https://your-app.railway.app`

### Option B: Using Railway CLI (Advanced)

```powershell
# Navigate to backend
cd backend

# Run the deployment script
./deploy-railway.bat

# Or manual CLI steps:
npm install -g @railway/cli
railway login
railway init
railway add --plugin postgresql
railway variables set GEMINI_API_KEY=your-key
railway up
railway domain
```

---

## 📱 Update Frontend to Use Online Backend

1. **Create `.env.local` in frontend root:**
   ```bash
   cd ..
   # (You should be in healthcare-ai-governance-main folder now)
   ```

2. **Copy the example file:**
   ```powershell
   copy .env.local.example .env.local
   ```

3. **Edit `.env.local` and add your Railway URL:**
   ```
   NEXT_PUBLIC_API_URL=https://your-app.railway.app
   ```

4. **Restart your frontend:**
   ```powershell
   # Stop the current dev server (Ctrl+C)
   npm run dev
   ```

5. **Test the chatbot:**
   - Open: http://localhost:3000/users
   - Try asking: "What is HIPAA compliance?"
   - Should now connect to your online backend!

---

## 🌐 Deploy Frontend Online (Optional)

Deploy your frontend to Vercel (FREE):

1. **Install Vercel CLI:**
   ```powershell
   npm i -g vercel
   ```

2. **Deploy:**
   ```powershell
   vercel
   ```

3. **Add environment variable in Vercel:**
   - Go to: https://vercel.com/dashboard
   - Select your project
   - Settings → Environment Variables
   - Add: `NEXT_PUBLIC_API_URL` = `https://your-app.railway.app`
   - Redeploy

4. **Done!** Your entire app is now online at:
   - Frontend: `https://your-app.vercel.app`
   - Backend: `https://your-app.railway.app`

---

## ✅ Verify Deployment

Test your deployed backend:

```powershell
# Test health endpoint
curl https://your-app.railway.app/health

# Test chatbot API
curl -X POST https://your-app.railway.app/api/chatbot/query -H "Content-Type: application/json" -d "{\"message\":\"What is HIPAA?\"}"
```

Or visit in browser:
- API Docs: `https://your-app.railway.app/api/docs`
- Health Check: `https://your-app.railway.app/health`

---

## 🔧 Troubleshooting

### Issue: "Failed to fetch" error
**Solution:** 
- Check if backend is deployed: Visit `https://your-app.railway.app/health`
- Check CORS: Ensure `ALLOWED_ORIGINS=*` is set in Railway variables
- Check frontend `.env.local`: Ensure URL is correct

### Issue: "Application Error" on Railway
**Solution:**
- Check logs: Railway Dashboard → Your Service → "Deployments" → View Logs
- Ensure all environment variables are set (especially `GEMINI_API_KEY`)
- Check `DATABASE_URL` is automatically set by Railway

### Issue: Database connection error
**Solution:**
- Ensure PostgreSQL plugin is added in Railway
- Railway automatically sets `DATABASE_URL` - don't override it
- Check logs for specific database errors

### Issue: Chatbot not working
**Solution:**
- Verify `GEMINI_API_KEY` is set correctly
- Check Railway logs for API errors
- Ensure you have Gemini API quota remaining

### Issue: CORS error in browser console
**Solution:**
- Update Railway variable: `ALLOWED_ORIGINS=*`
- Or specific: `ALLOWED_ORIGINS=https://your-frontend.vercel.app,http://localhost:3000`
- Redeploy after changing variables

---

## 💰 Cost & Limits

### Railway Free Tier:
- ✅ $5/month credit (500 hours runtime)
- ✅ Automatic sleep after inactivity
- ✅ Wake on request
- ✅ PostgreSQL included

### Render Free Tier:
- ✅ Free web services (with cold starts)
- ✅ Spins down after 15 min inactivity
- ✅ 30-second cold start time

### Fly.io Free Tier:
- ✅ 3 shared VMs
- ✅ 3GB storage
- ✅ Always on (no cold starts)

---

## 📊 Monitoring Your Backend

### Railway Dashboard:
- Deployments: See build logs and deployment history
- Metrics: View CPU, memory, and request metrics
- Logs: Real-time application logs
- Variables: Manage environment variables

### Check Backend Status:
```powershell
# Using Railway CLI
railway status
railway logs --tail

# Using curl
curl https://your-app.railway.app/health
```

---

## 🎯 What's Next?

1. ✅ Deploy backend to Railway (done above)
2. ✅ Update frontend `.env.local` with Railway URL
3. ✅ Test chatbot with online backend
4. ⏭️ (Optional) Deploy frontend to Vercel
5. ⏭️ (Optional) Add custom domain
6. ⏭️ (Optional) Set up CI/CD for auto-deployments

---

## 📞 Need Help?

- **Railway Docs:** https://docs.railway.app
- **Render Docs:** https://render.com/docs
- **Fly.io Docs:** https://fly.io/docs

For detailed alternatives (Render, Fly.io, IBM Cloud), see:
- `DEPLOY_ONLINE.md` - All deployment options
- `IBM_CLOUD_DEPLOYMENT.md` - Enterprise deployment
- `DEPLOYMENT.md` - Production checklist

---

Your MediGuard AI chatbot is now accessible from anywhere in the world! 🌍✨
