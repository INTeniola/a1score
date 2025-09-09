'use client'

import { useState } from 'react'
import { 
  BookOpen, 
  Play, 
  Trash2, 
  MoreVertical,
  Calendar,
  Clock,
  Target,
  RefreshCw,
  CheckCircle,
  AlertCircle,
  Loader2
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
import { Quiz } from '@/types'
import { formatDate, getDifficultyColor } from '@/lib/utils'

interface QuizListProps {
  quizzes: Quiz[]
  onDelete: (id: number) => void
  onRefresh: () => void
}

export function QuizList({ quizzes, onDelete, onRefresh }: QuizListProps) {
  const [deletingId, setDeletingId] = useState<number | null>(null)

  const handleDelete = async (id: number) => {
    setDeletingId(id)
    try {
      await onDelete(id)
    } finally {
      setDeletingId(null)
    }
  }

  const getStatusIcon = (quiz: Quiz) => {
    if (quiz.generation_status === 'completed') {
      return <CheckCircle className="h-4 w-4 text-green-600" />
    } else if (quiz.generation_status === 'generating') {
      return <Loader2 className="h-4 w-4 text-blue-600 animate-spin" />
    } else if (quiz.generation_status === 'failed') {
      return <AlertCircle className="h-4 w-4 text-red-600" />
    } else {
      return <Clock className="h-4 w-4 text-yellow-600" />
    }
  }

  const getStatusText = (quiz: Quiz) => {
    if (quiz.generation_status === 'completed') {
      return 'Ready'
    } else if (quiz.generation_status === 'generating') {
      return 'Generating...'
    } else if (quiz.generation_status === 'failed') {
      return 'Failed'
    } else {
      return 'Pending'
    }
  }

  const getStatusColor = (quiz: Quiz) => {
    if (quiz.generation_status === 'completed') {
      return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
    } else if (quiz.generation_status === 'generating') {
      return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
    } else if (quiz.generation_status === 'failed') {
      return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
    } else {
      return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
    }
  }

  if (quizzes.length === 0) {
    return (
      <Card>
        <CardContent className="pt-6">
          <div className="text-center py-12">
            <div className="mx-auto w-24 h-24 bg-muted rounded-full flex items-center justify-center mb-4">
              <BookOpen className="h-12 w-12 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-semibold mb-2">No quizzes yet</h3>
            <p className="text-muted-foreground mb-6">
              Generate your first AI-powered quiz to test your knowledge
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
          <CardTitle>Your Quizzes</CardTitle>
          <CardDescription>
            {quizzes.length} quiz{quizzes.length !== 1 ? 'es' : ''} available
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" onClick={onRefresh}>
          <RefreshCw className="mr-2 h-4 w-4" />
          Refresh
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {quizzes.map((quiz) => (
            <div
              key={quiz.id}
              className="flex items-center justify-between p-4 border rounded-lg hover:bg-accent/50 transition-colors"
            >
              <div className="flex items-center space-x-4 flex-1 min-w-0">
                <div className="flex-shrink-0">
                  <div className="p-2 bg-primary/10 rounded-lg">
                    <BookOpen className="h-6 w-6 text-primary" />
                  </div>
                </div>
                
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-sm truncate">
                    {quiz.title}
                  </h3>
                  <div className="flex items-center space-x-4 mt-1">
                    <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                      <Calendar className="h-3 w-3" />
                      <span>{formatDate(quiz.created_at)}</span>
                    </div>
                    
                    <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                      <Target className="h-3 w-3" />
                      <span>{quiz.questions.length} questions</span>
                    </div>

                    {quiz.time_limit && (
                      <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                        <Clock className="h-3 w-3" />
                        <span>{quiz.time_limit}m</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
              
              <div className="flex items-center space-x-2">
                <Badge 
                  variant="outline" 
                  className={getDifficultyColor(quiz.difficulty_level)}
                >
                  {quiz.difficulty_level}
                </Badge>
                
                <Badge 
                  variant="outline" 
                  className={getStatusColor(quiz)}
                >
                  <div className="flex items-center space-x-1">
                    {getStatusIcon(quiz)}
                    <span>{getStatusText(quiz)}</span>
                  </div>
                </Badge>
                
                {quiz.is_ai_generated && (
                  <Badge variant="secondary" className="text-xs">
                    AI Generated
                  </Badge>
                )}
                
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" size="icon">
                      <MoreVertical className="h-4 w-4" />
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    {quiz.generation_status === 'completed' && quiz.is_active && (
                      <DropdownMenuItem asChild>
                        <a href={`/dashboard/quizzes/${quiz.id}/take`}>
                          <Play className="mr-2 h-4 w-4" />
                          Take Quiz
                        </a>
                      </DropdownMenuItem>
                    )}
                    <DropdownMenuItem asChild>
                      <a href={`/dashboard/quizzes/${quiz.id}`}>
                        <BookOpen className="mr-2 h-4 w-4" />
                        View Details
                      </a>
                    </DropdownMenuItem>
                    <DropdownMenuItem
                      className="text-destructive"
                      onClick={() => handleDelete(quiz.id)}
                      disabled={deletingId === quiz.id}
                    >
                      <Trash2 className="mr-2 h-4 w-4" />
                      {deletingId === quiz.id ? 'Deleting...' : 'Delete'}
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}

