'use client'

import { useState, useEffect } from 'react'
import { 
  BookOpen, 
  Plus, 
  Play, 
  Clock, 
  Target, 
  TrendingUp,
  RefreshCw,
  Filter
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { QuizList } from '@/components/quizzes/quiz-list'
import { QuizGenerationModal } from '@/components/quizzes/quiz-generation-modal'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { Quiz } from '@/types'
import { formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'

export default function QuizzesPage() {
  const [quizzes, setQuizzes] = useState<Quiz[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showGenerationModal, setShowGenerationModal] = useState(false)
  const [filterDifficulty, setFilterDifficulty] = useState<string>('all')
  const [filterStatus, setFilterStatus] = useState<string>('all')

  useEffect(() => {
    loadQuizzes()
  }, [])

  const loadQuizzes = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const quizData = await apiClient.getQuizzes()
      setQuizzes(quizData)
    } catch (err) {
      setError('Failed to load quizzes')
      console.error('Error loading quizzes:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDeleteQuiz = async (quizId: number) => {
    try {
      await apiClient.deleteQuiz(quizId)
      setQuizzes(prev => prev.filter(quiz => quiz.id !== quizId))
      toast.success('Quiz deleted successfully')
    } catch (err) {
      toast.error('Failed to delete quiz')
    }
  }

  const filteredQuizzes = quizzes.filter(quiz => {
    const difficultyMatch = filterDifficulty === 'all' || quiz.difficulty_level === filterDifficulty
    const statusMatch = filterStatus === 'all' || 
      (filterStatus === 'active' && quiz.is_active) ||
      (filterStatus === 'inactive' && !quiz.is_active)
    return difficultyMatch && statusMatch
  })

  const stats = {
    total: quizzes.length,
    active: quizzes.filter(q => q.is_active).length,
    completed: quizzes.filter(q => q.generation_status === 'completed').length,
    averageQuestions: quizzes.length > 0 
      ? Math.round(quizzes.reduce((sum, q) => sum + q.questions.length, 0) / quizzes.length)
      : 0
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading quizzes..." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Quizzes</h1>
          <p className="text-muted-foreground">
            AI-generated quizzes to test your knowledge
          </p>
        </div>
        <Button onClick={() => setShowGenerationModal(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Generate Quiz
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Quizzes</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.total}</div>
            <p className="text-xs text-muted-foreground">
              Quizzes created
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Quizzes</CardTitle>
            <Play className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.active}</div>
            <p className="text-xs text-muted-foreground">
              Ready to take
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Completed</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.completed}</div>
            <p className="text-xs text-muted-foreground">
              Generation completed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Questions</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.averageQuestions}</div>
            <p className="text-xs text-muted-foreground">
              Questions per quiz
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Filter className="h-5 w-5" />
            <span>Filters</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-4">
            <div className="flex items-center space-x-2">
              <label className="text-sm font-medium">Difficulty:</label>
              <Select value={filterDifficulty} onValueChange={setFilterDifficulty}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Levels</SelectItem>
                  <SelectItem value="beginner">Beginner</SelectItem>
                  <SelectItem value="intermediate">Intermediate</SelectItem>
                  <SelectItem value="advanced">Advanced</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="flex items-center space-x-2">
              <label className="text-sm font-medium">Status:</label>
              <Select value={filterStatus} onValueChange={setFilterStatus}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Status</SelectItem>
                  <SelectItem value="active">Active</SelectItem>
                  <SelectItem value="inactive">Inactive</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button variant="outline" size="sm" onClick={loadQuizzes}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Quizzes List */}
      <QuizList 
        quizzes={filteredQuizzes}
        onDelete={handleDeleteQuiz}
        onRefresh={loadQuizzes}
      />

      {/* Generation Modal */}
      {showGenerationModal && (
        <QuizGenerationModal
          onClose={() => setShowGenerationModal(false)}
          onQuizGenerated={(quiz) => {
            setQuizzes(prev => [quiz, ...prev])
            setShowGenerationModal(false)
          }}
        />
      )}
    </div>
  )
}

