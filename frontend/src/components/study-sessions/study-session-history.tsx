'use client'

import { useState } from 'react'
import { 
  Clock, 
  Target, 
  TrendingUp, 
  Calendar,
  RefreshCw,
  MoreVertical,
  Eye
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { 
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { StudySession } from '@/types'
import { formatDate, formatTime } from '@/lib/utils'

interface StudySessionHistoryProps {
  sessions: StudySession[]
  onRefresh: () => void
}

export function StudySessionHistory({ sessions, onRefresh }: StudySessionHistoryProps) {
  const [expandedSession, setExpandedSession] = useState<number | null>(null)

  const getEfficiencyColor = (efficiency?: number) => {
    if (!efficiency) return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200'
    if (efficiency >= 80) return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
    if (efficiency >= 60) return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
    return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
  }

  const getEfficiencyLabel = (efficiency?: number) => {
    if (!efficiency) return 'N/A'
    if (efficiency >= 80) return 'Excellent'
    if (efficiency >= 60) return 'Good'
    if (efficiency >= 40) return 'Fair'
    return 'Poor'
  }

  if (sessions.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Study Session History</CardTitle>
          <CardDescription>
            Track your learning progress over time
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <Clock className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">No study sessions yet</h3>
            <p className="text-muted-foreground mb-4">
              Start your first study session to see your progress here
            </p>
            <Button onClick={onRefresh}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle>Study Session History</CardTitle>
          <CardDescription>
            {sessions.length} session{sessions.length !== 1 ? 's' : ''} completed
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" onClick={onRefresh}>
          <RefreshCw className="mr-2 h-4 w-4" />
          Refresh
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {sessions.map((session) => (
            <div
              key={session.id}
              className="border rounded-lg p-4 hover:bg-accent/50 transition-colors"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4 flex-1 min-w-0">
                  <div className="flex-shrink-0">
                    <div className="p-2 bg-primary/10 rounded-lg">
                      <Clock className="h-5 w-5 text-primary" />
                    </div>
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <h3 className="font-medium text-sm">
                        {formatTime(session.duration * 60)} Study Session
                      </h3>
                      <Badge 
                        variant="outline" 
                        className={getEfficiencyColor(session.efficiency_score)}
                      >
                        {getEfficiencyLabel(session.efficiency_score)}
                      </Badge>
                    </div>
                    
                    <div className="flex items-center space-x-4 text-xs text-muted-foreground">
                      <div className="flex items-center space-x-1">
                        <Calendar className="h-3 w-3" />
                        <span>{formatDate(session.session_date)}</span>
                      </div>
                      
                      <div className="flex items-center space-x-1">
                        <Target className="h-3 w-3" />
                        <span>{session.topics_covered.length} topics</span>
                      </div>
                      
                      {session.efficiency_score && (
                        <div className="flex items-center space-x-1">
                          <TrendingUp className="h-3 w-3" />
                          <span>{session.efficiency_score}% efficiency</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setExpandedSession(
                      expandedSession === session.id ? null : session.id
                    )}
                  >
                    <Eye className="h-4 w-4" />
                  </Button>
                  
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button variant="ghost" size="icon">
                        <MoreVertical className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuItem>
                        View Details
                      </DropdownMenuItem>
                      <DropdownMenuItem>
                        Export Session
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </div>
              </div>

              {/* Expanded Details */}
              {expandedSession === session.id && (
                <div className="mt-4 pt-4 border-t space-y-3">
                  {/* Topics Covered */}
                  {session.topics_covered.length > 0 && (
                    <div>
                      <h4 className="text-sm font-medium mb-2">Topics Studied:</h4>
                      <div className="flex flex-wrap gap-2">
                        {session.topics_covered.map((topic, index) => (
                          <Badge key={index} variant="secondary" className="text-xs">
                            {topic}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Notes */}
                  {session.notes && (
                    <div>
                      <h4 className="text-sm font-medium mb-2">Notes:</h4>
                      <p className="text-sm text-muted-foreground bg-muted/50 p-3 rounded">
                        {session.notes}
                      </p>
                    </div>
                  )}

                  {/* Session Stats */}
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="text-muted-foreground">Duration:</span>
                      <span className="ml-2 font-medium">
                        {formatTime(session.duration * 60)}
                      </span>
                    </div>
                    <div>
                      <span className="text-muted-foreground">Efficiency:</span>
                      <span className="ml-2 font-medium">
                        {session.efficiency_score ? `${session.efficiency_score}%` : 'N/A'}
                      </span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}

