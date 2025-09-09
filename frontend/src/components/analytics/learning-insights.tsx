'use client'

import { useMemo } from 'react'
import { Brain, TrendingUp, Target, Lightbulb, Award, Calendar } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { StudyStats, StudySession, Document, Quiz } from '@/types'

interface LearningInsightsProps {
  studyStats: StudyStats | null
  sessions: StudySession[]
  documents: Document[]
  quizzes: Quiz[]
}

export function LearningInsights({ studyStats, sessions, documents, quizzes }: LearningInsightsProps) {
  const insights = useMemo(() => {
    if (!studyStats || sessions.length === 0) {
      return []
    }

    const totalStudyTime = sessions.reduce((sum, session) => sum + session.duration, 0)
    const averageEfficiency = sessions.length > 0
      ? sessions.reduce((sum, session) => sum + (session.efficiency_score || 0), 0) / sessions.length
      : 0

    const insightsList = []

    // Study consistency insight
    const studyDays = new Set(sessions.map(s => s.session_date.split('T')[0])).size
    const totalDays = 30 // Assuming 30-day period
    const consistencyRate = (studyDays / totalDays) * 100

    if (consistencyRate >= 70) {
      insightsList.push({
        type: 'success',
        icon: Award,
        title: 'Excellent Study Consistency',
        description: `You've studied on ${studyDays} out of ${totalDays} days (${consistencyRate.toFixed(0)}% consistency). Keep up the great work!`,
        tip: 'Maintaining consistent study habits is key to long-term learning success.'
      })
    } else if (consistencyRate >= 50) {
      insightsList.push({
        type: 'warning',
        icon: Calendar,
        title: 'Good Study Consistency',
        description: `You've studied on ${studyDays} out of ${totalDays} days (${consistencyRate.toFixed(0)}% consistency). Try to increase your study frequency.`,
        tip: 'Aim for studying at least 5 days per week for optimal results.'
      })
    } else {
      insightsList.push({
        type: 'info',
        icon: Target,
        title: 'Improve Study Consistency',
        description: `You've studied on ${studyDays} out of ${totalDays} days (${consistencyRate.toFixed(0)}% consistency). Consider setting a daily study routine.`,
        tip: 'Even 15-30 minutes of daily study can make a significant difference.'
      })
    }

    // Efficiency insight
    if (averageEfficiency >= 80) {
      insightsList.push({
        type: 'success',
        icon: TrendingUp,
        title: 'High Study Efficiency',
        description: `Your average efficiency is ${averageEfficiency.toFixed(0)}%. You're making excellent use of your study time!`,
        tip: 'Consider taking on more challenging topics to continue growing.'
      })
    } else if (averageEfficiency >= 60) {
      insightsList.push({
        type: 'warning',
        icon: Brain,
        title: 'Moderate Study Efficiency',
        description: `Your average efficiency is ${averageEfficiency.toFixed(0)}%. There's room for improvement in your study techniques.`,
        tip: 'Try the Pomodoro technique or active recall methods to boost efficiency.'
      })
    } else {
      insightsList.push({
        type: 'info',
        icon: Lightbulb,
        title: 'Study Efficiency Needs Attention',
        description: `Your average efficiency is ${averageEfficiency.toFixed(0)}%. Focus on improving your study environment and techniques.`,
        tip: 'Eliminate distractions, use active learning methods, and take regular breaks.'
      })
    }

    // Topic diversity insight
    const uniqueTopics = studyStats.topics_studied.length
    if (uniqueTopics >= 10) {
      insightsList.push({
        type: 'success',
        icon: Brain,
        title: 'Diverse Learning',
        description: `You've studied ${uniqueTopics} different topics. Great job exploring various subjects!`,
        tip: 'Consider connecting concepts across different topics for deeper understanding.'
      })
    } else if (uniqueTopics >= 5) {
      insightsList.push({
        type: 'warning',
        icon: Target,
        title: 'Moderate Topic Diversity',
        description: `You've studied ${uniqueTopics} different topics. Try exploring more diverse subjects.`,
        tip: 'Learning across different domains can enhance your overall knowledge.'
      })
    } else {
      insightsList.push({
        type: 'info',
        icon: Lightbulb,
        title: 'Expand Your Learning',
        description: `You've studied ${uniqueTopics} different topics. Consider branching out to new subjects.`,
        tip: 'Diverse learning helps develop critical thinking and creativity.'
      })
    }

    // Content utilization insight
    const contentUtilization = (documents.length + quizzes.length) / Math.max(totalStudyTime / 60, 1)
    if (contentUtilization >= 2) {
      insightsList.push({
        type: 'success',
        icon: Award,
        title: 'Excellent Content Utilization',
        description: `You have ${documents.length + quizzes.length} pieces of content for ${Math.round(totalStudyTime / 60)} hours of study. Great content-to-study ratio!`,
        tip: 'You\'re making good use of your learning materials.'
      })
    } else {
      insightsList.push({
        type: 'info',
        icon: Target,
        title: 'Consider More Learning Content',
        description: `You have ${documents.length + quizzes.length} pieces of content for ${Math.round(totalStudyTime / 60)} hours of study. More content could enhance your learning.`,
        tip: 'Upload more documents or generate additional quizzes to diversify your study materials.'
      })
    }

    return insightsList
  }, [studyStats, sessions, documents, quizzes])

  const getInsightColor = (type: string) => {
    switch (type) {
      case 'success':
        return 'border-green-200 bg-green-50 dark:border-green-800 dark:bg-green-900/20'
      case 'warning':
        return 'border-yellow-200 bg-yellow-50 dark:border-yellow-800 dark:bg-yellow-900/20'
      case 'info':
        return 'border-blue-200 bg-blue-50 dark:border-blue-800 dark:bg-blue-900/20'
      default:
        return 'border-gray-200 bg-gray-50 dark:border-gray-800 dark:bg-gray-900/20'
    }
  }

  const getInsightIconColor = (type: string) => {
    switch (type) {
      case 'success':
        return 'text-green-600 dark:text-green-400'
      case 'warning':
        return 'text-yellow-600 dark:text-yellow-400'
      case 'info':
        return 'text-blue-600 dark:text-blue-400'
      default:
        return 'text-gray-600 dark:text-gray-400'
    }
  }

  if (insights.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Brain className="h-5 w-5" />
            <span>AI Learning Insights</span>
          </CardTitle>
          <CardDescription>
            Personalized recommendations based on your study patterns
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-muted-foreground">
            <Brain className="h-12 w-12 mx-auto mb-4 opacity-50" />
            <p>Start studying to get personalized insights</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Brain className="h-5 w-5" />
          <span>AI Learning Insights</span>
        </CardTitle>
        <CardDescription>
          Personalized recommendations based on your study patterns
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {insights.map((insight, index) => {
            const Icon = insight.icon
            return (
              <div
                key={index}
                className={`p-4 rounded-lg border ${getInsightColor(insight.type)}`}
              >
                <div className="flex items-start space-x-3">
                  <div className={`flex-shrink-0 p-2 rounded-lg bg-white dark:bg-gray-800 ${getInsightIconColor(insight.type)}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <h3 className="font-medium text-sm mb-1">
                      {insight.title}
                    </h3>
                    <p className="text-sm text-muted-foreground mb-2">
                      {insight.description}
                    </p>
                    <div className="flex items-center space-x-2">
                      <Lightbulb className="h-3 w-3 text-muted-foreground" />
                      <p className="text-xs text-muted-foreground italic">
                        {insight.tip}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

