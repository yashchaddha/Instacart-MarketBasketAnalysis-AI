import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface ChatRequest {
  message: string
  session_id: string
  include_history?: boolean
  stream?: boolean
}

export interface ChatResponse {
  response: string
  session_id: string
  query_type?: string
  data?: any
  suggestions?: string[]
  timestamp: string
}

export const sendMessage = async (message: string, sessionId: string): Promise<ChatResponse> => {
  try {
    const response = await axios.post<ChatResponse>(
      `${API_BASE_URL}/api/chat/query`,
      {
        message,
        session_id: sessionId,
        include_history: true,
        stream: false,
      }
    )
    return response.data
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

export const getConversationHistory = async (sessionId: string, limit: number = 10) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/api/chat/history/${sessionId}?limit=${limit}`
    )
    return response.data
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

export const clearHistory = async (sessionId: string) => {
  try {
    const response = await axios.delete(
      `${API_BASE_URL}/api/chat/history/${sessionId}`
    )
    return response.data
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

export const healthCheck = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/health`)
    return response.data
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

