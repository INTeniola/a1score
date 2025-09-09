'use client'

import { useEffect, useState } from 'react'
import { 
  FileText, 
  Brain, 
  BookOpen, 
  Clock, 
  TrendingUp, 
  Target,
  Calendar,
  Award,
  Plus,
  ArrowRight
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import { DashboardStats } from '@/components/dashboard/dashboard-stats'
import { RecentActivity } from '@/components/dashboard/recent-activity'
import { QuickActions } from '@/components/dashboard/quick-actions'
import { StudyProgress } from '@/components/dashboard/study-progress'
import apiClient from '@/lib/api'
import { DashboardData, Document, Quiz, StudyStats, LearningPath, ContentExplanation } from '@/types'
import { formatDate, calculateProgress } from '@/lib/utils'

export default function DashboardPage() {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setIsLoading(true)
      setError(null)

      // Load all dashboard data in parallel
      const [documents, quizzes, studyStats, learningPaths, explanations] = await Promise.all([
        apiClient.getDocuments().catch(() => []),
        apiClient.getQuizzes().catch(() => []),
        apiClient.getStudyStats().catch(() => null),
        apiClient.getLearningPaths().catch(() => []),
        apiClient.getExplanations().catch(() => [])
      ])

      // Get recent items
      const recentDocuments = documents.slice(0, 5)
      const upcomingQuizzes = quizzes.filter(quiz => quiz.is_active).slice(0, 3)
      const recentExplanations = explanations.slice(0, 5)

      setDashboardData({
        recentDocuments,
        upcomingQuizzes,
        studyStats: studyStats || {
          total_sessions: 0,
          total_study_time: 0,
          average_session_duration: 0,
          topics_studied: [],
          average_efficiency: 0
        },
        learningPaths,
        recentExplanations
      })
    } catch (err) {
      setError('Failed to load dashboard data')
      console.error('Dashboard data loading error:', err)
    } finally {
      setIsLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading dashboard..." />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Card className="w-full max-w-md">
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-destructive mb-4">{error}</p>
              <Button onClick={loadDashboardData}>Try Again</Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (!dashboardData) {
    return null
  }

  const { recentDocuments, upcomingQuizzes, studyStats, learningPaths, recentExplanations } = dashboardData

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Study Time</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round(studyStats.total_study_time / 60)}h
            </div>
            <p className="text-xs text-muted-foreground">
              {studyStats.total_sessions} sessions completed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Documents</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{recentDocuments.length}</div>
            <p className="text-xs text-muted-foreground">
              Documents uploaded
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Quizzes</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{upcomingQuizzes.length}</div>
            <p className="text-xs text-muted-foreground">
              Available quizzes
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Learning Paths</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{learningPaths.length}</div>
            <p className="text-xs text-muted-foreground">
              Active learning paths
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <QuickActions />

      {/* Main Content Grid */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Left Column */}
        <div className="lg:col-span-2 space-y-6">
          {/* Study Progress */}
          <StudyProgress studyStats={studyStats} />

          {/* Recent Documents */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Recent Documents</CardTitle>
                <CardDescription>
                  Your latest uploaded documents
                </CardDescription>
              </div>
              <Button variant="outline" size="sm" asChild>
                <a href="/dashboard/documents">
                  View All
                  <ArrowRight className="ml-2 h-4 w-4" />
                </a>
              </Button>
            </CardHeader>
            <CardContent>
              {recentDocuments.length > 0 ? (
                <div className="space-y-4">
                  {recentDocuments.map((doc) => (
                    <div
                      key={doc.id}
                      className="flex items-center justify-between p-3 border rounded-lg hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-primary/10 rounded-lg">
                          <FileText className="h-4 w-4 text-primary" />
                        </div>
                        <div>
                          <p className="font-medium text-sm">{doc.title}</p>
                          <p className="text-xs text-muted-foreground">
                            {formatDate(doc.upload_date)} • {doc.file_type}
                          </p>
                        </div>
                      </div>
                      <Badge variant="secondary">{doc.file_type}</Badge>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground mb-4">No documents yet</p>
                  <Button asChild>
                    <a href="/dashboard/documents">
                      <Plus className="mr-2 h-4 w-4" />
                      Upload Document
                    </a>
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Recent Explanations */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Recent Explanations</CardTitle>
                <CardDescription>
                  AI-generated explanations you've viewed
                </CardDescription>
              </div>
              <Button variant="outline" size="sm" asChild>
                <a href="/dashboard/explanations">
                  View All
                  <ArrowRight className="ml-2 h-4 w-4" />
                </a>
              </Button>
            </CardHeader>
            <CardContent>
              {recentExplanations.length > 0 ? (
                <div className="space-y-4">
                  {recentExplanations.map((explanation) => (
                    <div
                      key={explanation.id}
                      className="flex items-center justify-between p-3 border rounded-lg hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg">
                          <Brain className="h-4 w-4 text-blue-600 dark:text-blue-400" />
                        </div>
                        <div>
                          <p className="font-medium text-sm">
                            {explanation.explanation_type.charAt(0).toUpperCase() + explanation.explanation_type.slice(1)} Explanation
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {formatDate(explanation.created_at)} • {explanation.complexity_level}
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Badge variant="outline">{explanation.complexity_level}</Badge>
                        {explanation.user_rating && (
                          <div className="flex items-center space-x-1">
                            <Award className="h-3 w-3 text-yellow-500" />
                            <span className="text-xs text-muted-foreground">
                              {explanation.user_rating.toFixed(1)}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Brain className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground mb-4">No explanations yet</p>
                  <Button asChild>
                    <a href="/dashboard/explanations">
                      <Plus className="mr-2 h-4 w-4" />
                      Generate Explanation
                    </a>
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          {/* Upcoming Quizzes */}
          <Card>
            <CardHeader>
              <CardTitle>Upcoming Quizzes</CardTitle>
              <CardDescription>
                Quizzes ready to take
              </CardDescription>
            </CardHeader>
            <CardContent>
              {upcomingQuizzes.length > 0 ? (
                <div className="space-y-4">
                  {upcomingQuizzes.map((quiz) => (
                    <div
                      key={quiz.id}
                      className="p-3 border rounded-lg hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <p className="font-medium text-sm">{quiz.title}</p>
                        <Badge variant="outline">{quiz.difficulty_level}</Badge>
                      </div>
                      <p className="text-xs text-muted-foreground mb-3">
                        {quiz.questions.length} questions
                      </p>
                      <Button size="sm" className="w-full" asChild>
                        <a href={`/dashboard/quizzes/${quiz.id}`}>
                          Start Quiz
                        </a>
                      </Button>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <BookOpen className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground mb-4">No quizzes available</p>
                  <Button size="sm" asChild>
                    <a href="/dashboard/quizzes">
                      <Plus className="mr-2 h-4 w-4" />
                      Generate Quiz
                    </a>
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Learning Paths Progress */}
          <Card>
            <CardHeader>
              <CardTitle>Learning Paths</CardTitle>
              <CardDescription>
                Track your learning progress
              </CardDescription>
            </CardHeader>
            <CardContent>
              {learningPaths.length > 0 ? (
                <div className="space-y-4">
                  {learningPaths.slice(0, 3).map((path) => (
                    <div key={path.id} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <p className="font-medium text-sm">{path.path_name}</p>
                        <span className="text-xs text-muted-foreground">
                          {path.progress_percentage.toFixed(0)}%
                        </span>
                      </div>
                      <Progress value={path.progress_percentage} className="h-2" />
                      <p className="text-xs text-muted-foreground">
                        Step {path.current_step} of {path.steps.length}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Target className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground">No learning paths yet</p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Study Streak */}
          <Card>
            <CardHeader>
              <CardTitle>Study Streak</CardTitle>
              <CardDescription>
                Keep your momentum going
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-center">
                <div className="text-3xl font-bold text-primary mb-2">
                  {studyStats.total_sessions > 0 ? Math.min(studyStats.total_sessions, 30) : 0}
                </div>
                <p className="text-sm text-muted-foreground">days streak</p>
                <div className="mt-4">
                  <Button size="sm" className="w-full" asChild>
                    <a href="/dashboard/study-sessions">
                      Start Study Session
                    </a>
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
