# Healthcare AI Governance Platform - Database & Governance Setup Guide

## Overview

This guide will help you set up the complete database infrastructure using **Supabase** and integrate **IBM Watsonx.governance** for immutable audit logging and AI decision governance.

---

## 🎯 Prerequisites

- Supabase account and project
- IBM Watsonx.governance API access
- Python 3.10+ installed
- PostgreSQL client (optional, for manual queries)

---

## 📊 Supabase Database Setup

### Step 1: Access Your Supabase Project

Your Supabase project details:
- **Project Reference**: `cyrwrppngkbzgjruarpr`
- **Supabase URL**: `https://cyrwrppngkbzgjruarpr.supabase.co`
- **Anon Key**: Already configured in `.env` file

### Step 2: Run the Database Migration

1. **Log in to Supabase Dashboard**
   - Go to: https://supabase.com/dashboard
   - Navigate to your project: `cyrwrppngkbzgjruarpr`

2. **Open SQL Editor**
   - In the left sidebar, click on **SQL Editor**
   - Click **New Query**

3. **Execute the Migration Script**
   - Open the file `backend/supabase_migration.sql`
   - Copy all the SQL content
   - Paste it into the Supabase SQL Editor
   - Click **Run** or press `Ctrl+Enter`

4. **Verify Tables Created**
   - Navigate to **Table Editor** in the left sidebar
   - You should see the following tables:
     - ✅ `decisions` - Main AI decisions and outputs
     - ✅ `policies` - Governance policies
     - ✅ `audit_logs` - Immutable audit trail
     - ✅ `reviews` - Human review queue
     - ✅ `documents` - Document store for RAG
     - ✅ `agent_executions` - Multi-agent tracking

### Step 3: Get Database Password

1. Go to **Settings** → **Database** in Supabase Dashboard
2. Scroll down to **Connection string**
3. Copy your database password
4. Update `.env` file:
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.cyrwrppngkbzgjruarpr.supabase.co:5432/postgres
   ```
   Replace `YOUR_PASSWORD` with your actual database password

### Step 4: Enable PGVector Extension (if not already enabled)

The migration script automatically enables PGVector, but you can verify:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

---

## 🔐 IBM Watsonx.governance Integration

### Overview

Watsonx.governance is integrated for two critical purposes:

1. **Immutable Audit Logging** - All actions are logged to Watsonx for compliance
2. **AI Decision Governance** - AI decisions are evaluated for quality and compliance

### Configuration

Your Watsonx.governance API key is already configured in `.env`:
```env
WATSONX_GOVERNANCE_API_KEY=hAXRd4BZEpS-MJLt-cHk7hFS3r9V9ssmk2iMkWrA9pzx
USE_WATSONX_AUDIT=true
USE_WATSONX_DECISION_GOVERNANCE=true
```

### How It Works

#### 1. Immutable Audit Logging

Every action in the system is logged to both:
- **Local Supabase database** (for quick queries)
- **Watsonx.governance** (for immutable compliance audit trail)

Example actions logged:
- Prompt submission
- Decision generation
- Review requests
- Approvals/rejections
- Policy applications
- Bias detection

**Code Example:**
```python
from app.services.watsonx_governance import watsonx_governance

# Log an audit event
watsonx_log_id = await watsonx_governance.log_audit_event(
    decision_id=decision.id,
    action="decision_generated",
    actor="system",
    details={
        "model": "gpt-4",
        "confidence": 0.95
    },
    success=True
)
```

#### 2. AI Decision Governance

Every AI decision is evaluated by Watsonx.governance for:
- Policy compliance
- Risk assessment
- Governance scoring
- Recommendations

**Code Example:**
```python
# Evaluate a decision
evaluation = await watsonx_governance.evaluate_decision(
    decision_id=decision.id,
    prompt=prompt,
    output=output,
    model_version="gpt-4-turbo",
    metrics={
        "confidence_score": 0.95,
        "bias_score": 0.10,
        "risk_score": 0.30
    },
    use_case="patient_diagnosis"
)
```

---

## 🚀 Installation & Setup

### Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Configure Environment

The `.env` file is already created with your credentials. Just update the database password:

```bash
# Edit .env file
# Replace [YOUR-PASSWORD] with your Supabase database password
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@db.cyrwrppngkbzgjruarpr.supabase.co:5432/postgres
```

### Step 3: Initialize Database (Optional - if using SQLAlchemy migrations)

```bash
# Create tables using SQLAlchemy (if needed)
python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"
```

### Step 4: Start the Backend Server

```bash
# Windows
start.bat

# Linux/Mac
./start.sh

# Or manually
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 5: Verify Setup

1. **Check API Health**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Check Database Connection**
   ```bash
   curl http://localhost:8000/api/v1/health/db
   ```

3. **View Supabase Tables**
   - Go to Supabase Dashboard → Table Editor
   - Verify all tables are visible

---

## 📋 Database Schema Overview

### Main Tables

#### 1. `decisions` Table
Stores all AI decisions with metrics and explainability.

**Key Columns:**
- `id` (UUID) - Primary key
- `prompt` (TEXT) - Input prompt
- `output` (TEXT) - AI-generated output
- `confidence_score` (FLOAT)
- `bias_score` (FLOAT)
- `risk_score` (FLOAT)
- `status` (ENUM) - pending, in_review, approved, rejected
- `risk_level` (ENUM) - low, medium, high, critical
- `sources` (JSONB) - Source documents
- `reasoning` (TEXT) - Explanation
- `policy_violations` (JSONB)

#### 2. `policies` Table
Governance policies and rules.

**Key Columns:**
- `id` (UUID) - Primary key
- `name` (VARCHAR) - Policy name
- `description` (TEXT)
- `rules` (JSONB) - Policy rules
- `active` (BOOLEAN)
- `hipaa_relevant` (BOOLEAN)
- `watsonx_policy_id` (VARCHAR) - Link to Watsonx

#### 3. `audit_logs` Table
**Immutable audit trail** - integrated with Watsonx.governance.

**Key Columns:**
- `id` (UUID) - Primary key
- `decision_id` (UUID) - Foreign key
- `action` (ENUM) - Type of action
- `actor` (VARCHAR) - Who performed the action
- `details` (JSONB) - Additional context
- `timestamp` (TIMESTAMPTZ)
- `watsonx_log_id` (VARCHAR) - Watsonx reference

**⚠️ Important:** Audit logs are INSERT-ONLY (no updates/deletes allowed)

#### 4. `reviews` Table
Human review queue for AI decisions.

#### 5. `documents` Table
Document store with vector embeddings for RAG.

**Key Features:**
- Supports PGVector for similarity search
- 1536-dimensional embeddings (OpenAI compatible)

#### 6. `agent_executions` Table
Tracks multi-agent system executions.

---

## 🔍 Sample Queries

### Get All High-Risk Decisions
```sql
SELECT id, prompt, output, risk_level, confidence_score, status
FROM decisions
WHERE risk_level IN ('high', 'critical')
ORDER BY created_at DESC
LIMIT 50;
```

### Get Audit Trail for a Decision
```sql
SELECT 
    a.timestamp,
    a.action,
    a.actor,
    a.details,
    a.watsonx_log_id
FROM audit_logs a
WHERE a.decision_id = 'YOUR_DECISION_ID_HERE'
ORDER BY a.timestamp DESC;
```

### Get Pending Reviews
```sql
SELECT 
    r.id,
    r.decision_id,
    r.priority,
    d.use_case,
    d.risk_level
FROM reviews r
JOIN decisions d ON r.decision_id = d.id
WHERE r.status = 'pending'
ORDER BY r.priority ASC;
```

### Get Dashboard Metrics
```sql
SELECT * FROM dashboard_metrics;
```

---

## 🛡️ Security & Compliance

### Row Level Security (RLS)

All tables have RLS enabled with policies for:
- ✅ Authenticated read access
- ✅ Authenticated write access
- ✅ Audit logs are INSERT-ONLY (immutable)

### HIPAA Compliance

The system is configured for HIPAA compliance:
- `HIPAA_COMPLIANCE_MODE=true`
- `PHI_ENCRYPTION_ENABLED=true`
- Audit logs stored in Watsonx.governance (immutable)
- RLS policies enforce data access control

### Data Retention

- **Audit Logs**: Never deleted (immutable, compliance requirement)
- **Decisions**: Retained per organizational policy
- **Reviews**: Retained for audit purposes

---

## 🔧 Troubleshooting

### Issue: Cannot connect to Supabase database

**Solution:**
1. Verify DATABASE_URL in `.env` has correct password
2. Check Supabase project is active (not paused)
3. Verify database is not paused (Supabase free tier)

### Issue: PGVector extension not found

**Solution:**
Run in Supabase SQL Editor:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### Issue: Watsonx.governance API errors

**Solution:**
1. Verify `WATSONX_GOVERNANCE_API_KEY` is correct
2. Check API key has required permissions
3. Review logs for specific error messages
4. Set `USE_WATSONX_AUDIT=false` to disable temporarily

### Issue: Tables not created

**Solution:**
1. Re-run `supabase_migration.sql` in SQL Editor
2. Check for SQL errors in Supabase logs
3. Verify you have admin permissions on the project

---

## 📚 API Endpoints

### Health Check
```bash
GET /health
GET /api/v1/health/db
```

### Decisions
```bash
POST /api/v1/decisions/create
GET /api/v1/decisions/{decision_id}
GET /api/v1/decisions/list
```

### Policies
```bash
POST /api/v1/policies/create
GET /api/v1/policies/list
PUT /api/v1/policies/{policy_id}
```

### Audit
```bash
GET /api/v1/audit/logs
GET /api/v1/audit/logs/{decision_id}
```

### Reviews
```bash
POST /api/v1/review/create
GET /api/v1/review/queue
POST /api/v1/review/{review_id}/approve
POST /api/v1/review/{review_id}/reject
```

---

## 🎨 Frontend Integration

### Environment Variables for Frontend

Create a `.env.local` file in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://cyrwrppngkbzgjruarpr.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImN5cndycHBuZ2tiemdqcnVhcnByIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzAyODc4NDIsImV4cCI6MjA4NTg2Mzg0Mn0.xadUr1bD6tw5pGHMcAEKeVAW4LFEWt3t9Q-oICwee-o
```

---

## 📞 Support

For issues or questions:
1. Check Supabase Dashboard logs
2. Check backend logs in `./logs/app.log`
3. Review Watsonx.governance documentation
4. Check API error responses for details

---

## ✅ Post-Setup Checklist

- [ ] Supabase migration script executed successfully
- [ ] All 6 tables created in Supabase
- [ ] Database password updated in `.env`
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Backend server starts without errors
- [ ] `/health` endpoint returns 200 OK
- [ ] Watsonx.governance integration tested
- [ ] Sample policy created in database
- [ ] Frontend configured with Supabase credentials

---

## 🎉 You're All Set!

Your Healthcare AI Governance Platform is now configured with:
- ✅ **Supabase** - Scalable PostgreSQL database with PGVector
- ✅ **Watsonx.governance** - Immutable audit logging & AI governance
- ✅ **Complete schema** - All tables, indexes, and RLS policies
- ✅ **Security enabled** - HIPAA-compliant configuration

Start building your AI governance workflows! 🚀
