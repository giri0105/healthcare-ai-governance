# Healthcare AI Governance Platform - Quick Start

## 🚀 Quick Setup (5 Minutes)

### Step 1: Database Setup (2 minutes)

1. **Go to Supabase SQL Editor**
   - URL: https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr/sql
   - Click "New Query"

2. **Run Migration**
   - Open `backend/supabase_migration.sql`
   - Copy all content
   - Paste into SQL Editor
   - Click "Run" (Ctrl+Enter)
   - ✅ You should see "Success" message

3. **Get Database Password**
   - Go to: Settings → Database → Connection String
   - Copy your password
   - Replace in `.env` file:
     ```
     DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.cyrwrppngkbzgjruarpr.supabase.co:5432/postgres
     ```

### Step 2: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements.txt

# Start server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ Backend running at: http://localhost:8000

### Step 3: Verify Setup (1 minute)

```bash
# Test health endpoint
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy", "timestamp": "..."}
```

### Step 4: Frontend Setup (Optional)

```bash
# Navigate to project root
cd ..

# Install dependencies
npm install
# or
pnpm install

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
echo "NEXT_PUBLIC_SUPABASE_URL=https://cyrwrppngkbzgjruarpr.supabase.co" >> .env.local
echo "NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImN5cndycHBuZ2tiemdqcnVhcnByIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzAyODc4NDIsImV4cCI6MjA4NTg2Mzg0Mn0.xadUr1bD6tw5pGHMcAEKeVAW4LFEWt3t9Q-oICwee-o" >> .env.local

# Start frontend
npm run dev
# or
pnpm dev
```

✅ Frontend running at: http://localhost:3000

---

## 🎯 What's Configured

### Database (Supabase)
- ✅ 6 tables created (decisions, policies, audit_logs, reviews, documents, agent_executions)
- ✅ PGVector extension enabled
- ✅ Row Level Security (RLS) configured
- ✅ Indexes for performance
- ✅ Sample policies inserted

### Watsonx.governance
- ✅ API key configured
- ✅ Immutable audit logging enabled
- ✅ AI decision governance enabled
- ✅ Service layer created

### Backend Features
- ✅ FastAPI server with async support
- ✅ SQLAlchemy ORM with Supabase
- ✅ Multi-agent system
- ✅ RAG with PGVector
- ✅ Bias detection
- ✅ Risk assessment
- ✅ Human-in-the-loop reviews

---

## 📊 Test the System

### 1. Create a Test Decision

```bash
curl -X POST http://localhost:8000/api/v1/decisions/create \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Diagnose patient with fever and cough",
    "use_case": "patient_diagnosis",
    "patient_id": "P12345"
  }'
```

### 2. View in Supabase

- Go to: https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr/editor
- Open `decisions` table
- You should see your test decision

### 3. Check Audit Log

```bash
curl http://localhost:8000/api/v1/audit/logs
```

---

## 🔧 Common Issues

### "Cannot connect to database"
➡️ Update database password in `.env`

### "PGVector not found"
➡️ Run in Supabase SQL Editor:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### "Port 8000 already in use"
➡️ Kill existing process or change port:
```bash
uvicorn app.main:app --reload --port 8001
```

---

## 📚 Next Steps

1. **Read Full Documentation**
   - [DATABASE_SETUP_GUIDE.md](./DATABASE_SETUP_GUIDE.md)
   - [IBM_CLOUD_DEPLOYMENT.md](./IBM_CLOUD_DEPLOYMENT.md)
   - [FRONTEND_INTEGRATION.md](./FRONTEND_INTEGRATION.md)

2. **Configure AI Models**
   - Add OpenAI API key for GPT models
   - Or configure Watsonx AI for LLM
   - Add Hugging Face key for embeddings

3. **Customize Policies**
   - Add your governance policies in Supabase
   - Configure thresholds in `.env`
   - Set up review workflows

4. **Deploy to Production**
   - Follow IBM_CLOUD_DEPLOYMENT.md
   - Or deploy to your preferred cloud provider
   - Configure production environment variables

---

## ✅ Checklist

- [ ] Supabase migration executed
- [ ] Database password configured
- [ ] Backend dependencies installed
- [ ] Backend server running
- [ ] Health check passes
- [ ] Frontend configured (optional)
- [ ] Test decision created
- [ ] Audit log working

---

## 🎉 Done!

Your Healthcare AI Governance Platform is ready!

- **Backend**: http://localhost:8000
- **Frontend**: http://localhost:3000 (if started)
- **Supabase Dashboard**: https://supabase.com/dashboard/project/cyrwrppngkbzgjruarpr
- **API Docs**: http://localhost:8000/docs

Happy governing! 🏥🤖
