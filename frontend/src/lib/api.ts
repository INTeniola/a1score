import axios, { AxiosInstance, AxiosResponse } from 'axios'
import Cookies from 'js-cookie'
import toast from 'react-hot-toast'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = Cookies.get('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => {
        return Promise.reject(error)
      }
    )

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          Cookies.remove('auth_token')
          window.location.href = '/login'
        } else if (error.response?.status >= 500) {
          toast.error('Server error. Please try again later.')
        } else if (error.response?.data?.detail) {
          toast.error(error.response.data.detail)
        } else {
          toast.error('An unexpected error occurred')
        }
        return Promise.reject(error)
      }
    )
  }

  // Auth endpoints
  async login(email: string, password: string) {
    const formData = new FormData()
    formData.append('username', email)
    formData.append('password', password)
    
    const response = await this.client.post('/api/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    
    const { access_token } = response.data
    Cookies.set('auth_token', access_token, { expires: 7 })
    return response.data
  }

  async register(email: string, username: string, password: string) {
    const response = await this.client.post('/api/auth/register', {
      email,
      username,
      password,
    })
    return response.data
  }

  async getCurrentUser() {
    const response = await this.client.get('/api/auth/me')
    return response.data
  }

  async logout() {
    Cookies.remove('auth_token')
  }

  // Document endpoints
  async uploadDocument(file: File, onProgress?: (progress: number) => void) {
    const formData = new FormData()
    formData.append('file', file)

    const response = await this.client.post('/api/rag/upload-and-process', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(progress)
        }
      },
    })
    return response.data
  }

  async getDocuments() {
    const response = await this.client.get('/api/documents/')
    return response.data
  }

  async getDocument(id: number) {
    const response = await this.client.get(`/api/documents/${id}`)
    return response.data
  }

  async deleteDocument(id: number) {
    const response = await this.client.delete(`/api/documents/${id}`)
    return response.data
  }

  async getProcessingStatus(documentId: number) {
    const response = await this.client.get(`/api/rag/processing-status/${documentId}`)
    return response.data
  }

  // Quiz endpoints
  async generateQuiz(documentId: number, options: {
    difficulty: string
    numQuestions: number
    topics?: string[]
  }) {
    const response = await this.client.post(`/api/quiz-generation/generate-from-document/${documentId}`, null, {
      params: options,
    })
    return response.data
  }

  async getQuizzes() {
    const response = await this.client.get('/api/quiz-generation/my-quizzes')
    return response.data
  }

  async getQuiz(id: number) {
    const response = await this.client.get(`/api/quiz-generation/status/${id}`)
    return response.data
  }

  async deleteQuiz(id: number) {
    const response = await this.client.delete(`/api/quiz-generation/${id}`)
    return response.data
  }

  // Study session endpoints
  async createStudySession(data: {
    duration: number
    topics_covered: string[]
    notes?: string
    efficiency_score?: number
  }) {
    const response = await this.client.post('/api/study-sessions/', data)
    return response.data
  }

  async getStudySessions(limit = 50, offset = 0) {
    const response = await this.client.get('/api/study-sessions/', {
      params: { limit, offset },
    })
    return response.data
  }

  async getStudyStats() {
    const response = await this.client.get('/api/study-sessions/stats/summary')
    return response.data
  }

  // Explanation endpoints
  async explainContent(data: {
    content: string
    explanation_type: string
    complexity_level: string
    document_id?: number
    target_audience: string
    use_rag_context: boolean
  }) {
    const response = await this.client.post('/api/explanations/explain', data)
    return response.data
  }

  async getExplanations(limit = 50, offset = 0) {
    const response = await this.client.get('/api/explanations/', {
      params: { limit, offset },
    })
    return response.data
  }

  async getExplanation(id: number) {
    const response = await this.client.get(`/api/explanations/${id}`)
    return response.data
  }

  async getLearningPaths(limit = 50, offset = 0) {
    const response = await this.client.get('/api/explanations/learning-paths/', {
      params: { limit, offset },
    })
    return response.data
  }

  async updateLearningProgress(learningPathId: number, completedStep: number) {
    const response = await this.client.put(`/api/explanations/learning-paths/${learningPathId}/progress`, {
      completed_step: completedStep,
    })
    return response.data
  }

  async submitFeedback(explanationId: number, feedback: {
    rating: number
    helpfulness_score: number
    clarity_score: number
    feedback_text?: string
    was_too_simple: boolean
    was_too_complex: boolean
    needed_more_examples: boolean
    needed_more_analogies: boolean
  }) {
    const response = await this.client.post(`/api/explanations/${explanationId}/feedback`, feedback)
    return response.data
  }

  // Search endpoints
  async searchDocuments(query: string, options: {
    limit?: number
    similarity_threshold?: number
    document_ids?: number[]
  } = {}) {
    const response = await this.client.post('/api/rag/search', {
      query,
      limit: options.limit || 10,
      similarity_threshold: options.similarity_threshold || 0.7,
      document_ids: options.document_ids,
    })
    return response.data
  }

  // Statistics endpoints
  async getQuizStats() {
    const response = await this.client.get('/api/quiz-generation/statistics')
    return response.data
  }

  async getExplanationStats() {
    const response = await this.client.get('/api/explanations/statistics')
    return response.data
  }

  // Health check endpoints
  async healthCheck() {
    const response = await this.client.get('/health')
    return response.data
  }

  async ragHealthCheck() {
    const response = await this.client.get('/api/rag/health')
    return response.data
  }

  async quizHealthCheck() {
    const response = await this.client.get('/api/quiz-generation/health')
    return response.data
  }

  async explanationHealthCheck() {
    const response = await this.client.get('/api/explanations/health')
    return response.data
  }
}

export const apiClient = new ApiClient()
export default apiClient
