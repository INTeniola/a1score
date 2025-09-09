'use client'

import { useState, useEffect } from 'react'
import { 
  BarChart3, 
  TrendingUp, 
  Calendar, 
  Target,
  Brain,
  BookOpen,
  Clock,
  Award
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { ProgressChart } from '@/components/analytics/progress-chart'
import { StudyTimeChart } from '@/components/analytics/study-time-chart'
import { TopicDistributionChart } from '@/components/analytics/topic-distribution-chart'
import { EfficiencyTrendsChart } from '@/components/analytics/efficiency-trends-chart'
import { LearningInsights } from '@/components/analytics/learning-insights'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { StudyStats, StudySession, Document, Quiz } from '@/types'
import { formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'

type TimeRange = '7d' | '30d' | '90d' | '1y'

export default function AnalyticsPage() {
  const [timeRange, setTimeRange] = useState<TimeRange>('30d')
  const [studyStats, setStudyStats] = useState<StudyStats | null>(null)
  const [studySessions, setStudySessions] = useState<StudySession[]>([])
  const [documents, setDocuments] = useState<Document[]>([])
  const [quizzes, setQuizzes] = useState<Quiz[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    loadAnalyticsData()
  }, [timeRange])

  const loadAnalyticsData = async () => {
    try {
      setIsLoading(true)
      
      const [stats, sessions, docs, quizData] = await Promise.all([
        apiClient.getStudyStats().catch(() => null),
        apiClient.getStudySessions(100, 0).catch(() => []),
        apiClient.getDocuments().catch(() => []),
        apiClient.getQuizzes().catch(() => [])
      ])

      setStudyStats(stats)
      setStudySessions(sessions)
      setDocuments(docs)
      setQuizzes(quizData)
    } catch (err) {
      toast.error('Failed to load analytics data')
    } finally {
      setIsLoading(false)
    }
  }

  const getTimeRangeLabel = (range: TimeRange) => {
    switch (range) {
      case '7d': return 'Last 7 days'
      case '30d': return 'Last 30 days'
      case '90d': return 'Last 90 days'
      case '1y': return 'Last year'
    }
  }

  const getFilteredSessions = () => {
    const now = new Date()
    const daysBack = timeRange === '7d' ? 7 : timeRange === '30d' ? 30 : timeRange === '90d' ? 90 : 365
    const cutoffDate = new Date(now.getTime() - daysBack * 24 * 60 * 60 * 1000)
    
    return studySessions.filter(session => 
      new Date(session.session_date) >= cutoffDate
    )
  }

  const calculateInsights = () => {
    const filteredSessions = getFilteredSessions()
    const totalStudyTime = filteredSessions.reduce((sum, session) => sum + session.duration, 0)
    const averageEfficiency = filteredSessions.length > 0 
      ? filteredSessions.reduce((sum, session) => sum + (session.efficiency_score || 0), 0) / filteredSessions.length
      : 0
    
    const mostStudiedTopics = studyStats?.topics_studied || []
    const totalDocuments = documents.length
    const totalQuizzes = quizzes.length
    const completedQuizzes = quizzes.filter(q => q.generation_status === 'completed').length

    return {
      totalStudyTime,
      averageEfficiency,
      mostStudiedTopics,
      totalDocuments,
      totalQuizzes,
      completedQuizzes,
      sessionCount: filteredSessions.length
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading analytics..." />
      </div>
    )
  }

  const insights = calculateInsights()

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Analytics</h1>
          <p className="text-muted-foreground">
            Track your learning progress and insights
          </p>
        </div>
        <Select value={timeRange} onValueChange={(value: TimeRange) => setTimeRange(value)}>
          <SelectTrigger className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="7d">Last 7 days</SelectItem>
            <SelectItem value="30d">Last 30 days</SelectItem>
            <SelectItem value="90d">Last 90 days</SelectItem>
            <SelectItem value="1y">Last year</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Overview Stats */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Study Time</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round(insights.totalStudyTime / 60)}h
            </div>
            <p className="text-xs text-muted-foreground">
              {getTimeRangeLabel(timeRange)}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Sessions</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{insights.sessionCount}</div>
            <p className="text-xs text-muted-foreground">
              Study sessions completed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Efficiency</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {insights.averageEfficiency.toFixed(0)}%
            </div>
            <p className="text-xs text-muted-foreground">
              Average efficiency score
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Content</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {insights.totalDocuments + insights.totalQuizzes}
            </div>
            <p className="text-xs text-muted-foreground">
              Documents & quizzes
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Charts Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Study Time Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Study Time Trends</CardTitle>
            <CardDescription>
              Your daily study time over {getTimeRangeLabel(timeRange).toLowerCase()}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <StudyTimeChart sessions={getFilteredSessions()} timeRange={timeRange} />
          </CardContent>
        </Card>

        {/* Efficiency Trends */}
        <Card>
          <CardHeader>
            <CardTitle>Efficiency Trends</CardTitle>
            <CardDescription>
              How your study efficiency has changed over time
            </CardDescription>
          </CardHeader>
          <CardContent>
            <EfficiencyTrendsChart sessions={getFilteredSessions()} timeRange={timeRange} />
          </CardContent>
        </Card>

        {/* Topic Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Topic Distribution</CardTitle>
            <CardDescription>
              What subjects you've been studying most
            </CardDescription>
          </CardHeader>
          <CardContent>
            <TopicDistributionChart topics={insights.mostStudiedTopics} />
          </CardContent>
        </Card>

        {/* Progress Overview */}
        <Card>
          <CardHeader>
            <CardTitle>Learning Progress</CardTitle>
            <CardDescription>
              Your overall learning journey
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ProgressChart 
              studyStats={studyStats}
              documents={documents}
              quizzes={quizzes}
            />
          </CardContent>
        </Card>
      </div>

      {/* AI Learning Insights */}
      <LearningInsights 
        studyStats={studyStats}
        sessions={getFilteredSessions()}
        documents={documents}
        quizzes={quizzes}
      />
    </div>
  )
}

