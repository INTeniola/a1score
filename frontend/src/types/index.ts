// User types
export interface User {
  id: number
  email: string
  username: string
  is_active: boolean
  study_preferences: StudyPreferences
  created_at: string
  updated_at: string
}

export interface StudyPreferences {
  preferred_difficulty?: string
  study_reminders?: boolean
  daily_goal_minutes?: number
  topics_of_interest?: string[]
  pomodoro_duration?: number
  break_duration?: number
}

// Document types
export interface Document {
  id: number
  title: string
  content: string
  user_id: number
  upload_date: string
  file_type: 'PDF' | 'DOCX' | 'TXT' | 'MD' | 'HTML'
  file_size?: number
  file_path?: string
}

export interface DocumentChunk {
  id: number
  document_id: number
  chunk_index: number
  content: string
  metadata: any
  created_at: string
}

// Quiz types
export interface Quiz {
  id: number
  document_id?: number
  title: string
  questions: QuizQuestion[]
  difficulty_level: 'beginner' | 'intermediate' | 'advanced'
  created_at: string
  is_active: boolean
  time_limit?: number
  passing_score: number
  is_ai_generated: boolean
  generation_status?: 'pending' | 'generating' | 'completed' | 'failed'
  generation_model?: string
  quality_score?: number
  generation_time?: number
}

export interface QuizQuestion {
  question: string
  options: {
    A: string
    B: string
    C: string
    D: string
  }
  correct_answer: string
  explanation: string
  quality_score?: number
}

export interface QuizAttempt {
  id: number
  quiz_id: number
  user_id: number
  answers: Record<string, string>
  score: number
  time_taken?: number
  completed_at: string
  is_passed: boolean
}

// Study session types
export interface StudySession {
  id: number
  user_id: number
  duration: number
  topics_covered: string[]
  session_date: string
  notes?: string
  efficiency_score?: number
}

export interface StudyStats {
  total_sessions: number
  total_study_time: number
  average_session_duration: number
  topics_studied: string[]
  average_efficiency: number
}

// Explanation types
export interface ContentExplanation {
  id: number
  user_id: number
  document_id?: number
  source_content: string
  explanation_type: 'feynman' | 'analogy' | 'step_by_step' | 'visual' | 'comparison'
  complexity_level: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  simplified_explanation: string
  key_concepts: KeyConcept[]
  analogies: Analogy[]
  step_by_step_breakdown: LearningStep[]
  created_at: string
  status: 'pending' | 'generating' | 'completed' | 'failed'
  generation_model?: string
  generation_time?: number
  readability_score?: number
  complexity_reduction?: number
  user_rating?: number
  usage_count: number
}

export interface KeyConcept {
  term: string
  definition: string
  importance: number
  context: string
}

export interface Analogy {
  concept: string
  analogy: string
  type: 'ai_generated' | 'rule_based'
}

export interface LearningStep {
  step_number: number
  title: string
  content: string
  concepts: string[]
  estimated_time: number
}

export interface LearningPath {
  id: number
  explanation_id: number
  user_id: number
  path_name: string
  path_description?: string
  steps: LearningStep[]
  prerequisites?: string[]
  learning_objectives?: string[]
  current_step: number
  completed_steps: number[]
  progress_percentage: number
  created_at: string
  is_active: boolean
  estimated_duration?: number
}

export interface ExplanationFeedback {
  id: number
  explanation_id: number
  user_id: number
  rating: number
  helpfulness_score: number
  clarity_score: number
  feedback_text?: string
  was_too_simple: boolean
  was_too_complex: boolean
  needed_more_examples: boolean
  needed_more_analogies: boolean
  created_at: string
}

// Search types
export interface SearchResult {
  id: number
  document_id: number
  chunk_index: number
  content: string
  metadata: any
  document_title: string
  file_type: string
  similarity: number
}

// Statistics types
export interface QuizStatistics {
  total_quizzes: number
  ai_generated_quizzes: number
  average_quality_score: number
  difficulty_distribution: Record<string, number>
  generation_success_rate: number
  model_info: any
}

export interface ExplanationStatistics {
  total_explanations: number
  average_rating: number
  average_readability: number
  complexity_distribution: Record<string, number>
  explanation_type_distribution: Record<string, number>
  total_usage: number
}

// UI State types
export interface AppState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  theme: 'light' | 'dark'
}

export interface DashboardData {
  recentDocuments: Document[]
  upcomingQuizzes: Quiz[]
  studyStats: StudyStats
  learningPaths: LearningPath[]
  recentExplanations: ContentExplanation[]
}

// Form types
export interface LoginForm {
  email: string
  password: string
}

export interface RegisterForm {
  email: string
  username: string
  password: string
  confirmPassword: string
}

export interface QuizGenerationForm {
  documentId: number
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  numQuestions: number
  topics?: string[]
  title?: string
}

export interface StudySessionForm {
  duration: number
  topics_covered: string[]
  notes?: string
  efficiency_score?: number
}

export interface ExplanationForm {
  content: string
  explanation_type: 'feynman' | 'analogy' | 'step_by_step' | 'visual' | 'comparison'
  complexity_level: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  document_id?: number
  target_audience: string
  use_rag_context: boolean
}

// Timer types
export interface PomodoroTimer {
  isRunning: boolean
  isBreak: boolean
  timeLeft: number
  totalTime: number
  cycles: number
  currentCycle: number
}

export interface TimerSettings {
  workDuration: number // in minutes
  breakDuration: number // in minutes
  longBreakDuration: number // in minutes
  longBreakInterval: number // cycles
  autoStartBreaks: boolean
  autoStartPomodoros: boolean
}

// Notification types
export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  duration?: number
  action?: {
    label: string
    onClick: () => void
  }
}

// Chart data types
export interface ChartData {
  name: string
  value: number
  color?: string
}

export interface TimeSeriesData {
  date: string
  value: number
  label?: string
}

export interface ProgressData {
  date: string
  studyTime: number
  quizzesCompleted: number
  explanationsViewed: number
  efficiency: number
}

// File upload types
export interface FileUpload {
  id: string
  file: File
  progress: number
  status: 'pending' | 'uploading' | 'processing' | 'completed' | 'error'
  error?: string
  documentId?: number
}

// API Response types
export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  message?: string
  error?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  pages: number
}

// Error types
export interface ApiError {
  detail: string
  status_code: number
  type?: string
}

// Component Props types
export interface BaseComponentProps {
  className?: string
  children?: React.ReactNode
}

export interface LoadingProps extends BaseComponentProps {
  size?: 'sm' | 'md' | 'lg'
  text?: string
}

export interface ModalProps extends BaseComponentProps {
  isOpen: boolean
  onClose: () => void
  title?: string
  description?: string
}

export interface ButtonProps extends BaseComponentProps {
  variant?: 'default' | 'destructive' | 'outline' | 'secondary' | 'ghost' | 'link'
  size?: 'default' | 'sm' | 'lg' | 'icon'
  disabled?: boolean
  loading?: boolean
  onClick?: () => void
  type?: 'button' | 'submit' | 'reset'
}
