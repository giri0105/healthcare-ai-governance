/**
 * API Configuration for MediGuard AI
 * Centralized API URL management for all frontend API calls
 */

// Get API URL from environment variable or use localhost as fallback
export const API_BASE_URL = 
  process.env.NEXT_PUBLIC_API_URL || 
  'http://localhost:8000';

// Get WebSocket URL (convert http to ws/wss)
export const WS_BASE_URL = API_BASE_URL
  .replace('https://', 'wss://')
  .replace('http://', 'ws://');

// API Endpoints
export const API_ENDPOINTS = {
  // Chatbot
  chatbot: {
    query: `${API_BASE_URL}/api/chatbot/query`,
    queryWithPatientInfo: `${API_BASE_URL}/api/chatbot/query-with-patient-info`,
    status: `${API_BASE_URL}/api/chatbot/status`,
    feedback: `${API_BASE_URL}/api/chatbot/feedback`,
  },
  
  // Notifications
  notifications: {
    list: `${API_BASE_URL}/api/notifications`,
    markRead: (id: string) => `${API_BASE_URL}/api/notifications/${id}/mark-read`,
    ws: (userId: string) => `${WS_BASE_URL}/api/notifications/ws?user_id=${userId}`,
  },
  
  // Policies
  policies: {
    upload: `${API_BASE_URL}/api/policies/upload`,
    list: `${API_BASE_URL}/api/policies`,
  },
  
  // Audits
  audits: {
    deleteAll: `${API_BASE_URL}/api/audits/delete-all`,
    list: `${API_BASE_URL}/api/audits`,
  },
  
  // Doctor Approval
  doctor: {
    approvalStatus: (id: string) => `${API_BASE_URL}/api/doctor/approval-status/${id}`,
  },
  
  // Health Check
  health: `${API_BASE_URL}/health`,
};

// Helper function to check if backend is online
export async function checkBackendHealth(): Promise<boolean> {
  try {
    const response = await fetch(API_ENDPOINTS.health, {
      method: 'GET',
      cache: 'no-store',
    });
    return response.ok;
  } catch {
    return false;
  }
}

// Helper function for API calls with error handling
export async function apiCall<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  try {
    const response = await fetch(endpoint, {
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error('API call failed:', error);
    throw error;
  }
}

export default {
  API_BASE_URL,
  WS_BASE_URL,
  API_ENDPOINTS,
  checkBackendHealth,
  apiCall,
};
