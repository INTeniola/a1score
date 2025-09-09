'use client'

import { TrendingUp, Clock, Target, Award } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { StudyStats } from '@/types'
import { formatTime } from '@/lib/utils'

interface StudyProgressProps {
  studyStats: StudyStats
}

export function StudyProgress({ studyStats }: StudyProgressProps) {
  const weeklyGoal = 10 * 60 // 10 hours in minutes
  const progressPercentage = Math.min((studyStats.total_study_time / weeklyGoal) * 100, 100)

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <TrendingUp className="h-5 w-5" />
          <span>Study Progress</span>
        </CardTitle>
        <CardDescription>
          Your learning journey this week
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Weekly Goal Progress */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium">Weekly Goal</span>
            <span className="text-sm text-muted-foreground">
              {formatTime(studyStats.total_study_time * 60)} / {formatTime(weeklyGoal * 60)}
            </span>
          </div>
          <Progress value={progressPercentage} className="h-3" />
          <p className="text-xs text-muted-foreground">
            {progressPercentage.toFixed(0)}% of weekly goal completed
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <Clock className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm font-medium">Avg Session</span>
            </div>
            <p className="text-2xl font-bold">
              {Math.round(studyStats.average_session_duration)}m
            </p>
          </div>

          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <Award className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm font-medium">Efficiency</span>
            </div>
            <p className="text-2xl font-bold">
              {studyStats.average_efficiency.toFixed(0)}%
            </p>
          </div>
        </div>

        {/* Topics Studied */}
        {studyStats.topics_studied.length > 0 && (
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <Target className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm font-medium">Topics Studied</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {studyStats.topics_studied.slice(0, 5).map((topic, index) => (
                <Badge key={index} variant="secondary" className="text-xs">
                  {topic}
                </Badge>
              ))}
              {studyStats.topics_studied.length > 5 && (
                <Badge variant="outline" className="text-xs">
                  +{studyStats.topics_studied.length - 5} more
                </Badge>
              )}
            </div>
          </div>
        )}

        {/* Motivational Message */}
        <div className="p-3 bg-primary/5 rounded-lg border border-primary/20">
          <p className="text-sm text-primary font-medium">
            {progressPercentage >= 100 
              ? "🎉 Amazing! You've exceeded your weekly goal!"
              : progressPercentage >= 75
              ? "🔥 You're almost there! Keep up the great work!"
              : progressPercentage >= 50
              ? "💪 Great progress! You're halfway to your goal!"
              : "🚀 Every study session counts. Keep going!"
            }
          </p>
        </div>
      </CardContent>
    </Card>
  )
}
