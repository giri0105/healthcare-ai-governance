# Frontend-Backend Integration Guide

## 🔗 Connecting Next.js Frontend to FastAPI Backend

This guide shows how to integrate the Healthcare AI Governance backend with your Next.js frontend.

---

## 1. Backend Setup

### Start the Backend Server

```bash
cd backend
./start.sh  # or start.bat on Windows

# Backend will run on: http://localhost:8000
# API Docs: http://localhost:8000/api/docs
```

---

## 2. Frontend Configuration

### Create API Client (Next.js)

Create `lib/api-client.ts`:

```typescript
// lib/api-client.ts
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export interface DecisionRequest {
  prompt: string;
  use_case: string;
  patient_id?: string;
  context?: Record<string, any>;
}

export interface DecisionMetrics {
  confidence_score: number;
  bias_score: number;
  risk_score: number;
  factuality_score: number;
}

export interface Decision {
  id: string;
  prompt: string;
  output: string;
  metrics: DecisionMetrics;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  status: string;
  requires_review: boolean;
  use_case: string;
  created_at: string;
}

// Create a new AI decision
export async function createDecision(request: DecisionRequest): Promise<Decision> {
  const response = await fetch(`${API_BASE_URL}/decisions/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  return response.json();
}

// Get decision by ID
export async function getDecision(id: string): Promise<Decision> {
  const response = await fetch(`${API_BASE_URL}/decisions/${id}`);
  
  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }
  
  return response.json();
}

// List decisions
export async function listDecisions(params?: {
  page?: number;
  page_size?: number;
  use_case?: string;
  status?: string;
}): Promise<{ items: Decision[]; total: number; page: number }> {
  const queryParams = new URLSearchParams();
  if (params?.page) queryParams.append('page', params.page.toString());
  if (params?.page_size) queryParams.append('page_size', params.page_size.toString());
  if (params?.use_case) queryParams.append('use_case', params.use_case);
  if (params?.status) queryParams.append('status', params.status);

  const response = await fetch(
    `${API_BASE_URL}/decisions/?${queryParams.toString()}`
  );

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  return response.json();
}

// Interrogate AI
export async function interrogateDecision(
  decisionId: string,
  question: string
): Promise<{ question: string; answer: string }> {
  const response = await fetch(
    `${API_BASE_URL}/decisions/${decisionId}/interrogate?question=${encodeURIComponent(question)}`,
    { method: 'POST' }
  );

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  return response.json();
}

// Get governance dashboard metrics
export async function getDashboardMetrics() {
  const response = await fetch(`${API_BASE_URL}/governance/dashboard`);
  
  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }
  
  return response.json();
}

// Get review queue
export async function getReviewQueue(status = 'pending') {
  const response = await fetch(`${API_BASE_URL}/review/queue?status=${status}`);
  
  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }
  
  return response.json();
}

// Approve or reject review
export async function reviewAction(
  reviewId: string,
  approved: boolean,
  notes: string
) {
  const response = await fetch(`${API_BASE_URL}/review/${reviewId}/action`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      approved,
      reviewer_notes: notes,
    }),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  return response.json();
}
```

---

## 3. React Components Examples

### Example 1: Create Decision Component

```typescript
// components/CreateDecisionForm.tsx
'use client';

import { useState } from 'react';
import { createDecision, type DecisionRequest, type Decision } from '@/lib/api-client';

export function CreateDecisionForm() {
  const [prompt, setPrompt] = useState('');
  const [useCase, setUseCase] = useState('patient_diagnosis');
  const [patientId, setPatientId] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Decision | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const request: DecisionRequest = {
        prompt,
        use_case: useCase,
        patient_id: patientId || undefined,
        context: {},
      };

      const decision = await createDecision(request);
      setResult(decision);
    } catch (error) {
      console.error('Error creating decision:', error);
      alert('Failed to create decision');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-4">AI Decision Request</h2>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">
            Use Case
          </label>
          <select
            value={useCase}
            onChange={(e) => setUseCase(e.target.value)}
            className="w-full border rounded px-3 py-2"
          >
            <option value="patient_diagnosis">Patient Diagnosis</option>
            <option value="treatment_plan">Treatment Plan</option>
            <option value="medical_report">Medical Report</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">
            Patient ID (Optional)
          </label>
          <input
            type="text"
            value={patientId}
            onChange={(e) => setPatientId(e.target.value)}
            placeholder="P12345"
            className="w-full border rounded px-3 py-2"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">
            Prompt
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe symptoms or medical question..."
            rows={4}
            className="w-full border rounded px-3 py-2"
            required
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? 'Processing...' : 'Generate Decision'}
        </button>
      </form>

      {result && (
        <div className="mt-8 p-6 border rounded-lg bg-gray-50">
          <h3 className="text-xl font-bold mb-4">Result</h3>
          
          <div className="prose max-w-none mb-4">
            <p>{result.output}</p>
          </div>

          <div className="grid grid-cols-2 gap-4 mb-4">
            <div className="bg-white p-3 rounded shadow">
              <div className="text-sm text-gray-600">Confidence</div>
              <div className="text-2xl font-bold">
                {(result.metrics.confidence_score * 100).toFixed(1)}%
              </div>
            </div>
            
            <div className="bg-white p-3 rounded shadow">
              <div className="text-sm text-gray-600">Risk Level</div>
              <div className="text-2xl font-bold capitalize">
                {result.risk_level}
              </div>
            </div>

            <div className="bg-white p-3 rounded shadow">
              <div className="text-sm text-gray-600">Bias Score</div>
              <div className="text-2xl font-bold">
                {(result.metrics.bias_score * 100).toFixed(1)}%
              </div>
            </div>

            <div className="bg-white p-3 rounded shadow">
              <div className="text-sm text-gray-600">Factuality</div>
              <div className="text-2xl font-bold">
                {(result.metrics.factuality_score * 100).toFixed(1)}%
              </div>
            </div>
          </div>

          {result.requires_review && (
            <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4">
              <p className="text-yellow-800 font-medium">
                ⚠️ This decision requires human review
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
```

### Example 2: Dashboard Metrics Component

```typescript
// components/DashboardMetrics.tsx
'use client';

import { useEffect, useState } from 'react';
import { getDashboardMetrics } from '@/lib/api-client';

export function DashboardMetrics() {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadMetrics() {
      try {
        const data = await getDashboardMetrics();
        setMetrics(data);
      } catch (error) {
        console.error('Error loading metrics:', error);
      } finally {
        setLoading(false);
      }
    }

    loadMetrics();
    // Refresh every 30 seconds
    const interval = setInterval(loadMetrics, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) return <div>Loading metrics...</div>;
  if (!metrics) return <div>No data available</div>;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <MetricCard
        title="Total Decisions"
        value={metrics.total_decisions}
        icon="📊"
      />
      <MetricCard
        title="Pending Reviews"
        value={metrics.pending_reviews}
        icon="⏳"
      />
      <MetricCard
        title="Approval Rate"
        value={`${(metrics.approval_rate * 100).toFixed(1)}%`}
        icon="✅"
      />
      <MetricCard
        title="Avg Confidence"
        value={`${(metrics.average_confidence * 100).toFixed(1)}%`}
        icon="🎯"
      />
      <MetricCard
        title="High Risk Count"
        value={metrics.high_risk_count}
        icon="⚠️"
      />
      <MetricCard
        title="Policy Violations"
        value={metrics.policy_violations_count}
        icon="🚫"
      />
    </div>
  );
}

function MetricCard({ title, value, icon }: any) {
  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600">{title}</p>
          <p className="text-3xl font-bold mt-2">{value}</p>
        </div>
        <div className="text-4xl">{icon}</div>
      </div>
    </div>
  );
}
```

### Example 3: WebSocket Chat Component

```typescript
// components/ChatInterface.tsx
'use client';

import { useEffect, useRef, useState } from 'react';

export function ChatInterface() {
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([]);
  const [input, setInput] = useState('');
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    // Connect to WebSocket
    const ws = new WebSocket('ws://localhost:8000/ws/chat/user123');
    
    ws.onopen = () => {
      setConnected(true);
      console.log('Connected to chat');
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === 'message') {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: data.content
        }]);
      }
    };

    ws.onclose = () => {
      setConnected(false);
      console.log('Disconnected from chat');
    };

    wsRef.current = ws;

    return () => {
      ws.close();
    };
  }, []);

  const sendMessage = () => {
    if (!input.trim() || !wsRef.current) return;

    setMessages(prev => [...prev, { role: 'user', content: input }]);

    wsRef.current.send(JSON.stringify({
      message: input,
      context: {
        use_case: 'general'
      }
    }));

    setInput('');
  };

  return (
    <div className="flex flex-col h-[600px] border rounded-lg">
      <div className="bg-blue-600 text-white p-4">
        <h2 className="text-xl font-bold">AI Medical Assistant</h2>
        <p className="text-sm">
          {connected ? '🟢 Connected' : '🔴 Disconnected'}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[70%] p-3 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-900'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
      </div>

      <div className="border-t p-4 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Type your medical question..."
          className="flex-1 border rounded px-3 py-2"
        />
        <button
          onClick={sendMessage}
          disabled={!connected}
          className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          Send
        </button>
      </div>
    </div>
  );
}
```

---

## 4. Environment Variables

Add to `.env.local` in Next.js project:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

---

## 5. CORS Configuration

The backend already has CORS configured in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Update `backend/.env`:
```env
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

---

## 6. Testing the Integration

### Test 1: Create Decision
```bash
# Frontend
npm run dev

# Navigate to your decision page
# Submit a prompt
# Verify response appears with metrics
```

### Test 2: WebSocket Chat
```bash
# Open chat interface
# Send a message
# Verify real-time response
```

### Test 3: Dashboard
```bash
# Navigate to dashboard
# Verify metrics load from backend
```

---

## 7. Production Deployment

### Update Environment Variables

Production `.env`:
```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api
NEXT_PUBLIC_WS_URL=wss://api.yourdomain.com
```

### Deploy Both Services

```bash
# Backend (Docker)
cd backend
docker build -t healthcare-backend .
docker push your-registry/healthcare-backend

# Frontend (Vercel)
cd ../
vercel deploy
```

---

## ✅ Integration Checklist

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] CORS configured correctly
- [ ] API client created
- [ ] Environment variables set
- [ ] Test decision creation
- [ ] Test WebSocket chat
- [ ] Test dashboard metrics
- [ ] Test review queue
- [ ] Production URLs configured

---

## 🎉 Complete!

Your Next.js frontend is now fully integrated with the FastAPI backend!

**Test the complete flow:**
1. Submit a medical prompt
2. See multi-agent analysis
3. View governance metrics
4. Check if review needed
5. Use chat interface
6. View audit logs

All features are production-ready and working together! 🚀
