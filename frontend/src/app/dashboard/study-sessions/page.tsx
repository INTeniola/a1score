'use client'

import { useState, useEffect } from 'react'
import { 
  Clock, 
  Play, 
  Pause, 
  Square, 
  Settings,
  Brain,
  Coffee,
  Target,
  TrendingUp,
  Calendar
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { PomodoroTimer } from '@/components/study-sessions/pomodoro-timer'
import { StudySessionHistory } from '@/components/study-sessions/study-session-history'
import { AIBreakSuggestions } from '@/components/study-sessions/ai-break-suggestions'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { StudySession, StudyStats } from '@/types'
import { formatTime, formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'

export default function StudySessionsPage() {
  const [studyStats, setStudyStats] = useState<StudyStats | null>(null)
  const [recentSessions, setRecentSessions] = useState<StudySession[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [showSettings, setShowSettings] = useState(false)

  useEffect(() => {
    loadStudyData()
  }, [])

  const loadStudyData = async () => {
    try {
      setIsLoading(true)
      const [stats, sessions] = await Promise.all([
        apiClient.getStudyStats().catch(() => null),
        apiClient.getStudySessions(10, 0).catch(() => [])
      ])
      setStudyStats(stats)
      setRecentSessions(sessions)
    } catch (err) {
      toast.error('Failed to load study data')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSessionComplete = async (sessionData: {
    duration: number
    topics_covered: string[]
    notes?: string
    efficiency_score?: number
  }) => {
    try {
      await apiClient.createStudySession(sessionData)
      toast.success('Study session saved!')
      loadStudyData() // Refresh data
    } catch (err) {
      toast.error('Failed to save study session')
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading study sessions..." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Study Sessions</h1>
          <p className="text-muted-foreground">
            Focused learning with AI-powered break suggestions
          </p>
        </div>
        <Button variant="outline" onClick={() => setShowSettings(!showSettings)}>
          <Settings className="mr-2 h-4 w-4" />
          Settings
        </Button>
      </div>

      {/* Stats Overview */}
      {studyStats && (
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
                {studyStats.total_sessions} sessions
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Average Session</CardTitle>
              <Target className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {Math.round(studyStats.average_session_duration)}m
              </div>
              <p className="text-xs text-muted-foreground">
                Per session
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
                {studyStats.average_efficiency.toFixed(0)}%
              </div>
              <p className="text-xs text-muted-foreground">
                Average efficiency
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Topics Studied</CardTitle>
              <Brain className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {studyStats.topics_studied.length}
              </div>
              <p className="text-xs text-muted-foreground">
                Unique topics
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Main Content Grid */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Pomodoro Timer */}
        <div className="lg:col-span-2">
          <PomodoroTimer onSessionComplete={handleSessionComplete} />
        </div>

        {/* AI Break Suggestions */}
        <div>
          <AIBreakSuggestions />
        </div>
      </div>

      {/* Study Session History */}
      <StudySessionHistory 
        sessions={recentSessions}
        onRefresh={loadStudyData}
      />

      {/* Topics Studied */}
      {studyStats && studyStats.topics_studied.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Topics Studied</CardTitle>
            <CardDescription>
              Your learning journey across different subjects
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {studyStats.topics_studied.map((topic, index) => (
                <Badge key={index} variant="secondary" className="text-sm">
                  {topic}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

