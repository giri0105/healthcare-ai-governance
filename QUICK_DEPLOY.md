# 🎯 Quick Reference - Deploy Backend Online

## ⚡ FASTEST WAY (Railway - 5 minutes)

### 1. Sign Up & Deploy
```
1. Go to: https://railway.app
2. Sign in with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select: healthcare-ai-governance-main/backend
5. Click "+ New" → "Database" → "PostgreSQL"
```

### 2. Set Environment Variables
In Railway dashboard → Your Service → "Variables":
```
ENVIRONMENT = production
GEMINI_API_KEY = [Get from: https://makersuite.google.com/app/apikey]
ALLOWED_ORIGINS = *
LOG_LEVEL = INFO
```

### 3. Get Your URL
```
Settings → Generate Domain → Copy URL
Example: https://your-app.railway.app
```

### 4. Update Frontend
Edit `.env.local` in project root:
```env
NEXT_PUBLIC_API_URL=https://your-app.railway.app
```

### 5. Restart & Test
```powershell
# Restart frontend
npm run dev

# Test at:
http://localhost:3000/users
```

---

## 🔑 Required API Key

**Google Gemini API Key** (FREE):
1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Add to Railway variables as `GEMINI_API_KEY`

---

##Testing Your Deployed Backend

```powershell
# Health check
curl https://your-app.railway.app/health

# API Documentation
Start-Process https://your-app.railway.app/api/docs

# Test chatbot
curl -X POST https://your-app.railway.app/api/chatbot/query `
  -H "Content-Type: application/json" `
  -d '{\"message\":\"What is HIPAA compliance?\"}'
```

---

## 📊 Files Changed Summary

✅ **Created:**
- `lib/config.ts` - Centralized API configuration
- `backend/railway.json` - Railway deployment config
- `backend/render.yaml` - Render deployment config
- `backend/fly.toml` - Fly.io deployment config
- `.env.local` - Frontend environment variables (UPDATE THIS)
- `.env.local.example` - Frontend template
- `backend/.env.example` - Backend template
- Deployment guides and scripts

✅ **Updated (now use centralized config):**
- `app/users/page.tsx`
- `app/chatbot/page.tsx`
- `app/users-enhanced/page.tsx`
- `app/audit/page.tsx`
- `components/notification-button.tsx`
- `components/policies/new-policy-dialog.tsx`

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Failed to fetch" | Check `.env.local` has correct URL |
| CORS error | Set `ALLOWED_ORIGINS=*` in Railway |
| Backend not responding | Check Railway logs, verify deploy succeeded |
| Chatbot error | Verify `GEMINI_API_KEY` is set in Railway |
| Database error | Ensure PostgreSQL is added in Railway |

---

## 💰 Cost

**Railway Free Tier:**
- $5/month credit included
- ~500 hours runtime/month
- PostgreSQL database included
- Auto-sleep when inactive
- **100% FREE for this project!**

---

## 📖 Full Guides

- **`DEPLOY_BACKEND_ONLINE.md`** ⭐ Complete Railway guide
- `DEPLOYMENT_SETUP_COMPLETE.md` - What was changed
- `backend/DEPLOY_ONLINE.md` - All platform options
- `backend/DEPLOYMENT.md` - Production best practices

---

## ✅ Checklist

- [ ] Sign up at Railway.app
- [ ] Deploy from GitHub
- [ ] Add PostgreSQL database
- [ ] Get Gemini API key
- [ ] Set environment variables in Railway
- [ ] Generate domain in Railway
- [ ] Update `.env.local` with Railway URL
- [ ] Restart frontend (`npm run dev`)
- [ ] Test chatbot at http://localhost:3000/users
- [ ] (Optional) Deploy frontend to Vercel

---

**Your backend will be online in 5 minutes!** 🚀
