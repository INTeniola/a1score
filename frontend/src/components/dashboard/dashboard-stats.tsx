'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { StudyStats, Document, Quiz, LearningPath } from '@/types'
import { formatDate, calculateProgress } from '@/lib/utils'

interface DashboardStatsProps {
  studyStats: StudyStats
  documents: Document[]
  quizzes: Quiz[]
  learningPaths: LearningPath[]
}

export function DashboardStats({ 
  studyStats, 
  documents, 
  quizzes, 
  learningPaths 
}: DashboardStatsProps) {
  const totalStudyTime = Math.round(studyStats.total_study_time / 60)
  const averageEfficiency = studyStats.average_efficiency
  const completedLearningPaths = learningPaths.filter(path => path.progress_percentage === 100).length
  const activeLearningPaths = learningPaths.filter(path => path.progress_percentage > 0 && path.progress_percentage < 100).length

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {/* Study Time */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Total Study Time</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{totalStudyTime}h</div>
          <p className="text-xs text-muted-foreground">
            {studyStats.total_sessions} sessions
          </p>
          <div className="mt-2">
            <Progress value={Math.min((totalStudyTime / 20) * 100, 100)} className="h-2" />
            <p className="text-xs text-muted-foreground mt-1">
              {Math.min((totalStudyTime / 20) * 100, 100).toFixed(0)}% of monthly goal
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Documents */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Documents</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{documents.length}</div>
          <p className="text-xs text-muted-foreground">
            Documents uploaded
          </p>
          <div className="mt-2 flex flex-wrap gap-1">
            {documents.slice(0, 3).map((doc, index) => (
              <Badge key={index} variant="outline" className="text-xs">
                {doc.file_type}
              </Badge>
            ))}
            {documents.length > 3 && (
              <Badge variant="outline" className="text-xs">
                +{documents.length - 3}
              </Badge>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Quizzes */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Quizzes</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{quizzes.length}</div>
          <p className="text-xs text-muted-foreground">
            Available quizzes
          </p>
          <div className="mt-2">
            <div className="flex justify-between text-xs text-muted-foreground mb-1">
              <span>Active</span>
              <span>{quizzes.filter(q => q.is_active).length}</span>
            </div>
            <Progress 
              value={quizzes.length > 0 ? (quizzes.filter(q => q.is_active).length / quizzes.length) * 100 : 0} 
              className="h-2" 
            />
          </div>
        </CardContent>
      </Card>

      {/* Learning Paths */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Learning Paths</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{learningPaths.length}</div>
          <p className="text-xs text-muted-foreground">
            Total learning paths
          </p>
          <div className="mt-2 space-y-1">
            <div className="flex justify-between text-xs">
              <span className="text-green-600">Completed</span>
              <span>{completedLearningPaths}</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-blue-600">In Progress</span>
              <span>{activeLearningPaths}</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-muted-foreground">Not Started</span>
              <span>{learningPaths.length - completedLearningPaths - activeLearningPaths}</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
