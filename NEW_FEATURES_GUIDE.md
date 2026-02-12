# New Features Setup Guide

## 🎉 Three Major Features Implemented

This guide covers the three new features added to your Healthcare AI Governance Platform:

1. **New Policy Button with File Upload**
2. **Real-Time Notification System**
3. **AI Chatbot with Google Gemini**

---

## 1️⃣ New Policy Feature with File Upload

### Overview
Create governance policies by uploading documents (PDF, DOCX, TXT). The system automatically extracts text, intelligently parses policy content, registers with Watsonx.governance, and scans existing decisions for compliance.

### Backend Components

#### File Processor Service (`app/services/file_processor.py`)
- **File validation**: Checks file type and size (max 10MB)
- **Text extraction**: Supports PDF, DOCX, TXT using PyPDF2 and python-docx
- **Intelligent parsing**: Extracts requirements, rules, restrictions
- **Summary generation**: Creates concise policy summaries

#### Enhanced Policies Router (`app/routers/policies.py`)
- **New endpoint**: `POST /api/policies/upload`
- **Parameters**:
  - `name`: Policy name (required)
  - `domain`: Healthcare, finance, legal, general
  - `enforcement_level`: Advisory or blocking
  - `custom_requirements`: Optional additional requirements
  - `file`: PDF/DOCX/TXT file (required)
- **Features**:
  - Auto-extracts text from uploaded file
  - Parses policy content intelligently
  - Registers with Watsonx.governance
  - Triggers compliance scanning of existing decisions
  - Logs audit events

#### Compliance Scanning
Automatically scans existing decisions against new policy rules:
- Keyword matching across decision content
- Flags potential violations
- Logs to Watsonx.governance for human review

### Frontend Components

#### New Policy Dialog (`components/policies/new-policy-dialog.tsx`)
- Material design file upload interface
- Real-time validation
- Progress indicators
- Success confirmation
- Form fields:
  - Policy name
  - Domain  selection
  - Enforcement level (advisory/blocking)
  - File upload with drag-and-drop
  - Custom requirements (optional)

#### Updated Policies Page (`app/policies/page.tsx`)
- "New Policy" button opens dialog
- Integrates with backend API
- Refreshes policy list on success

### Usage

1. Navigate to **Policies** page
2. Click **"New Policy"** button
3. Fill in the form:
   - Enter policy name
   - Select domain (default: Healthcare)
   - Choose enforcement level
   - Upload a policy document (PDF, DOCX, or TXT)
   - Add custom requirements (optional)
4. Click **"Create Policy"**
5. System will:
   - Extract text from document
   - Parse policy rules automatically
   - Store in database
   - Register with Watsonx.governance
   - Scan existing decisions for compliance violations
6. Success message shows confirmation

---

## 2️⃣ Real-Time Notification System

### Overview
Displays pending requests, high-risk decisions, policy violations, and governance alerts in a real-time notification dropdown.

### Backend Components

#### Notifications Router (`app/routers/notifications.py`)
- **GET `/api/notifications`**: Fetch all notifications
  - Query params: `unread_only`, `limit`
  - Returns:
    - High-risk decisions awaiting review
    - Pending reviews
    - Policy violations (last 2 days)
    - Watsonx.governance alerts (if available)
- **POST `/api/notifications/{id}/mark-read`**: Mark notification as read
- **GET `/api/notifications/count`**: Get unread count
- **GET `/api/notifications/summary`**: Dashboard summary
- **WebSocket `/api/notifications/ws`**: Real-time updates (optional)

#### Notification Types
1. **High-Risk Decisions**: Require human review
2. **Pending Reviews**: Awaiting approval/rejection
3. **Policy Violations**: Recent compliance issues
4. **Governance Alerts**: Watsonx.governance system alerts

### Frontend Components

#### Notification Button (`components/notification-button.tsx`)
- Bell icon with unread count badge
- Dropdown menu with scrollable notification list
- Auto-polls every 30 seconds for updates
- Color-coded by priority:
  - 🔴 Critical (red border)
  - 🟡 High (yellow border)
  - 🔵 Medium (blue border)
- Click notification to navigate to relevant page
- "View All Notifications" button

#### Updated Header (`components/header.tsx`)
- Replaced static bell icon with functional NotificationButton
- Real-time unread count display

### Usage

1. Look for the **Bell icon** in the top-right header
2. Unread count badge shows number of new notifications
3. Click bell to open dropdown
4. View all pending items:
   - High-risk decisions
   - Pending approvals
   - Policy violations
   - System alerts
5. Click any notification to navigate to the relevant page
6. Notifications auto-refresh every 30 seconds

### Priority Levels
- **Critical**: Blocking issues, immediate action required
- **High**: High-risk decisions, violations
- **Medium**: Standard reviews, notifications
- **Low**: Informational alerts

---

## 3️⃣ AI Chatbot with Google Gemini

### Overview
End-user chatbot interface powered by Google Gemini with RAG (Retrieval-Augmented Generation), truth metrics, bias detection, and source citation.

### Backend Components

#### Chatbot Router (`app/routers/chatbot_gemini.py`)
- **POST `/api/chatbot/query`**: Handle chat queries
  - Request: `{ "query": "your question" }`
  - Response:
    ```json
    {
      "response": "AI generated answer",
      "metrics": {
        "factuality": 95,
        "factuality_label": "High",
        "confidence": "high",
        "bias_percentage": 5,
        "bias_label": "Low",
        "grounded_in_evidence": true
      },
      "sources": [
        {
          "name": "Document name",
          "type": "document|policy",
          "relevance": 85.5
        }
      ],
      "metadata": {
        "model": "gemini-pro",
        "timestamp": "2026-02-05T...",
        "governance_logged": true
      }
    }
    ```
- **POST `/api/chatbot/feedback`**: Submit feedback (thumbs up/down)
- **GET `/api/chatbot/status`**: Check service status

#### ChatbotService Features
1. **RAG (Retrieval-Augmented Generation)**:
   - Searches database for relevant documents
   - Finds applicable policies
   - Retrieves past decisions
   - Builds context for accurate responses

2. **Truth Metrics Calculation**:
   - Factuality percentage (60-95%)
   - Confidence level (high/medium/low)
   - Evidence grounding verification
   - Citation counting

3. **Bias Detection**:
   - Gender bias analysis
   - Age stereotype detection
   - Racial bias checking
   - Overall bias percentage (0-50%)

4. **Google Gemini Integration**:
   - Uses `gemini-pro` model
   - Context-aware prompting
   - Healthcare ethics guidelines
   - Fallback responses when Gemini unavailable

5. **Governance Logging**:
   - All interactions logged to Watsonx
   - Tracks queries, responses, metrics
   - Audit trail for compliance

### Frontend Components

#### Chatbot Page (`app/chatbot/page.tsx`)
- Full-page chat interface
- Features:
  - Message history with timestamps
  - User/assistant message differentiation
  - Real-time typing indicators
  - Error handling
  - Welcome message

- **Metrics Display**:
  - ✅ Truth Level badge (green if ≥80%)
  - ⚠️ Bias Risk badge (green if <15%)
  - 🔵 Confidence level
  - ✓ Evidence-based indicator

- **Source Citation**:
  - Expandable accordion showing all sources
  - Document/policy names
  - Relevance percentages
  - Source types

- **Feedback System**:
  - 👍 Helpful button
  - 👎 Not Helpful button
  - Sends feedback to backend

#### Updated Sidebar (`components/app-sidebar.tsx`)
- Added "AI Chatbot" link with MessageCircle icon
- Positioned between "AI Decisions" and "Evidence Viewer"

### Usage

1. Navigate to **"AI Chatbot"** from sidebar
2. Type your question in the input box
3. Press **Send** or hit Enter
4. Wait for AI response (shows loading indicator)
5. Review response with:
   - **Truth Level**: How factually accurate (higher is better)
   - **Bias Risk**: Potential bias percentage (lower is better)
   - **Confidence**: AI's confidence in the answer
   - **Sources**: Click to see what documents informed the response
6. Provide feedback:
   - Click 👍 if the response was helpful
   - Click 👎 if it wasn't
7. Continue conversation - full history is maintained

### Example Queries
- "What are HIPAA requirements for patient data?"
- "Explain bias detection in AI diagnosis models"
- "What policies apply to treatment recommendations?"
- "How do we ensure AI decision explainability?"

---

## 🔧 Installation & Setup

### 1. Install Backend Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

New dependencies added:
- `PyPDF2==3.0.1` - PDF text extraction
- `python-docx==1.1.0` - DOCX file processing
- `python-magic-bin==0.4.14` - File type detection
- `google-generativeai==0.3.2` - Google Gemini API

### 2. Configure Environment Variables

Add to `backend/.env`:

```env
# Google Gemini API Key (required for chatbot)
GEMINI_API_KEY=your_gemini_api_key_here

# Watsonx configuration (already set up)
WATSONX_GOVERNANCE_API_KEY=hAXRd4BZEpS-MJLt-cHk7hFS3r9V9ssmk2iMkWrA9pzx
USE_WATSONX_AUDIT=true
USE_WATSONX_DECISION_GOVERNANCE=true

# Database (already set up)
SUPABASE_URL=https://cyrwrppngkbzgjruarpr.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key
```

**Get Google Gemini API Key**:
1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key and add to `.env`

### 3. Start Backend Server

```powershell
cd backend
python -m uvicorn main:app --reload
```

Server will start on http://localhost:8000

### 4. Install Frontend Dependencies

```powershell
# From project root
npm install
```

### 5. Start Frontend

```powershell
npm run dev
```

Frontend will start on http://localhost:3000

### 6. Verify Setup

1. **Backend API**: Visit http://localhost:8000/api/docs
   - Should see all 3 new routers:
     - `/api/policies/upload`
     - `/api/notifications`
     - `/api/chatbot/query`

2. **Test Chatbot Status**: http://localhost:8000/api/chatbot/status
   - Should show: `"gemini_configured": true` if API key is set

3. **Frontend**: Visit http://localhost:3000
   - Notification bell should appear in header
   - "AI Chatbot" link in sidebar
   - "New Policy" button in Policies page

---

## 📊 Feature Highlights

### Policy Upload
✅ Supports PDF, DOCX, TXT (max 10MB)
✅ Auto-extracts and parses text
✅ Intelligent rule detection
✅ Watsonx.governance registration
✅ Automatic compliance scanning
✅ Audit logging

### Notifications
✅ Real-time updates (30s polling)
✅ Unread count badge
✅ Priority-based sorting
✅ One-click navigation
✅ Mark as read functionality
✅ WebSocket support (optional)

### Chatbot
✅ Google Gemini AI
✅ RAG with database search
✅ Truth metrics (60-95% factuality)
✅ Bias detection (0-50%)
✅ Source citation
✅ Feedback system
✅ Full conversation history
✅ Watsonx governance logging

---

## 🔐 Security Features

- **File upload validation**: Size limits, type checking
- **Input sanitization**: XSS prevention
- **Rate limiting**: Prevent abuse (TODO: add to production)
- **Audit logging**: All actions logged to Watsonx
- **RLS policies**: Database-level security
- **API key protection**: Environment variables only

---

## 🚀 API Documentation

### Policies API

```bash
# Upload new policy
POST http://localhost:8000/api/policies/upload
Content-Type: multipart/form-data

name=HIPAA Compliance Policy
domain=healthcare
enforcement_level=blocking
custom_requirements=Additional custom requirements...
file=@policy.pdf

# Response
{
  "id": "uuid",
  "name": "HIPAA Compliance Policy",
  "description": "Auto-generated summary...",
  "category": "compliance",
  "rules": ["Rule 1", "Rule 2", ...],
  "watsonx_policy_id": "watsonx_id",
  "created_at": "2026-02-05T..."
}
```

### Notifications API

```bash
# Get all notifications
GET http://localhost:8000/api/notifications?limit=20

# Get notification count
GET http://localhost:8000/api/notifications/count

# Mark as read
POST http://localhost:8000/api/notifications/{id}/mark-read
```

### Chatbot API

```bash
# Send chat query
POST http://localhost:8000/api/chatbot/query
Content-Type: application/json

{
  "query": "What are HIPAA requirements?"
}

# Submit feedback
POST http://localhost:8000/api/chatbot/feedback
Content-Type: application/json

{
  "message_id": "12345",
  "rating": 5
}
```

---

## 🎯 Next Steps

1. **Get Google Gemini API Key**: Required for chatbot functionality
2. **Run Fix RLS**: Execute `fix_rls_for_dev.sql` in Supabase to enable data insertion
3. **Test Policy Upload**: Upload a sample policy document
4. **Try Chatbot**: Ask questions to test Gemini integration
5. **Monitor Notifications**: Check for pending items
6. **Add Sample Data**: Create policies and decisions to populate the system

---

## 📝 Troubleshooting

### Chatbot not working
- Check `GEMINI_API_KEY` in `.env`
- Run: http://localhost:8000/api/chatbot/status
- Verify API key at https://makersuite.google.com/app/apikey

### Policy upload fails
- Check file size (<10MB)
- Verify file type (PDF, DOCX, TXT)
- Check backend logs for parsing errors

### Notifications not loading
- Verify backend is running
- Check browser console for errors
- Ensure database connection is working

### File extraction errors
- Install PyPDF2: `pip install PyPDF2==3.0.1`
- Install python-docx: `pip install python-docx==1.1.0`
- Check file is not password-protected

---

## 🎉 Summary

You now have three powerful new features:

1. **Smart Policy Management**: Upload documents, auto-parse rules, scan for compliance
2. **Real-Time Notifications**: Stay informed of high-risk decisions and violations
3. **AI-Powered Chatbot**: Get instant answers with truth metrics and bias detection

All features integrate with Watsonx.governance for comprehensive audit trails and compliance tracking!
