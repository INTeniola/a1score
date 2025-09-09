'use client'

import { Clock, FileText, Brain, BookOpen, CheckCircle } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { formatDate, formatTime } from '@/lib/utils'

interface ActivityItem {
  id: string
  type: 'study_session' | 'document_upload' | 'explanation_view' | 'quiz_completed'
  title: string
  description: string
  timestamp: string
  metadata?: any
}

interface RecentActivityProps {
  activities?: ActivityItem[]
}

const activityIcons = {
  study_session: Clock,
  document_upload: FileText,
  explanation_view: Brain,
  quiz_completed: BookOpen,
}

const activityColors = {
  study_session: 'bg-blue-100 text-blue-600 dark:bg-blue-900 dark:text-blue-400',
  document_upload: 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-400',
  explanation_view: 'bg-purple-100 text-purple-600 dark:bg-purple-900 dark:text-purple-400',
  quiz_completed: 'bg-orange-100 text-orange-600 dark:bg-orange-900 dark:text-orange-400',
}

export function RecentActivity({ activities = [] }: RecentActivityProps) {
  // Mock data for demonstration
  const mockActivities: ActivityItem[] = [
    {
      id: '1',
      type: 'study_session',
      title: 'Completed Study Session',
      description: 'Focused on Machine Learning concepts for 45 minutes',
      timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
      metadata: { duration: 45, efficiency: 85 }
    },
    {
      id: '2',
      type: 'quiz_completed',
      title: 'Quiz Completed',
      description: 'Machine Learning Fundamentals - Score: 85%',
      timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), // 4 hours ago
      metadata: { score: 85, totalQuestions: 10 }
    },
    {
      id: '3',
      type: 'explanation_view',
      title: 'Viewed Explanation',
      description: 'Neural Networks - Feynman Technique',
      timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), // 6 hours ago
      metadata: { complexity: 'intermediate', rating: 4.5 }
    },
    {
      id: '4',
      type: 'document_upload',
      title: 'Document Uploaded',
      description: 'Deep Learning Fundamentals.pdf',
      timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString(), // 1 day ago
      metadata: { fileType: 'PDF', size: '2.3 MB' }
    },
  ]

  const displayActivities = activities.length > 0 ? activities : mockActivities

  const getTimeAgo = (timestamp: string) => {
    const now = new Date()
    const time = new Date(timestamp)
    const diffInMinutes = Math.floor((now.getTime() - time.getTime()) / (1000 * 60))
    
    if (diffInMinutes < 60) {
      return `${diffInMinutes}m ago`
    } else if (diffInMinutes < 1440) {
      return `${Math.floor(diffInMinutes / 60)}h ago`
    } else {
      return `${Math.floor(diffInMinutes / 1440)}d ago`
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Activity</CardTitle>
        <CardDescription>
          Your latest learning activities
        </CardDescription>
      </CardHeader>
      <CardContent>
        {displayActivities.length > 0 ? (
          <div className="space-y-4">
            {displayActivities.map((activity) => {
              const Icon = activityIcons[activity.type]
              return (
                <div
                  key={activity.id}
                  className="flex items-start space-x-3 p-3 rounded-lg hover:bg-accent/50 transition-colors"
                >
                  <div className={`p-2 rounded-lg ${activityColors[activity.type]}`}>
                    <Icon className="h-4 w-4" />
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="font-medium text-sm">{activity.title}</p>
                      <span className="text-xs text-muted-foreground">
                        {getTimeAgo(activity.timestamp)}
                      </span>
                    </div>
                    
                    <p className="text-sm text-muted-foreground mt-1">
                      {activity.description}
                    </p>
                    
                    {activity.metadata && (
                      <div className="flex items-center space-x-2 mt-2">
                        {activity.type === 'study_session' && (
                          <>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.duration}m
                            </Badge>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.efficiency}% efficiency
                            </Badge>
                          </>
                        )}
                        
                        {activity.type === 'quiz_completed' && (
                          <>
                            <Badge 
                              variant={activity.metadata.score >= 80 ? "default" : "secondary"}
                              className="text-xs"
                            >
                              {activity.metadata.score}% score
                            </Badge>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.totalQuestions} questions
                            </Badge>
                          </>
                        )}
                        
                        {activity.type === 'explanation_view' && (
                          <>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.complexity}
                            </Badge>
                            {activity.metadata.rating && (
                              <Badge variant="outline" className="text-xs">
                                ⭐ {activity.metadata.rating}
                              </Badge>
                            )}
                          </>
                        )}
                        
                        {activity.type === 'document_upload' && (
                          <>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.fileType}
                            </Badge>
                            <Badge variant="outline" className="text-xs">
                              {activity.metadata.size}
                            </Badge>
                          </>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="text-center py-8">
            <Clock className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-muted-foreground">No recent activity</p>
            <p className="text-sm text-muted-foreground mt-1">
              Start studying to see your activity here
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
