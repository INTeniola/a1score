'use client'

import { useMemo } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { StudyStats, Document, Quiz } from '@/types'

interface ProgressChartProps {
  studyStats: StudyStats | null
  documents: Document[]
  quizzes: Quiz[]
}

export function ProgressChart({ studyStats, documents, quizzes }: ProgressChartProps) {
  const chartData = useMemo(() => {
    const totalStudyTime = studyStats?.total_study_time || 0
    const totalSessions = studyStats?.total_sessions || 0
    const totalDocuments = documents.length
    const totalQuizzes = quizzes.length
    const completedQuizzes = quizzes.filter(q => q.generation_status === 'completed').length
    const totalTopics = studyStats?.topics_studied.length || 0

    return [
      {
        category: 'Study Time',
        value: Math.round(totalStudyTime / 60), // Convert to hours
        max: 100, // 100 hours goal
        unit: 'hours'
      },
      {
        category: 'Sessions',
        value: totalSessions,
        max: 50, // 50 sessions goal
        unit: 'sessions'
      },
      {
        category: 'Documents',
        value: totalDocuments,
        max: 20, // 20 documents goal
        unit: 'documents'
      },
      {
        category: 'Quizzes',
        value: completedQuizzes,
        max: 30, // 30 quizzes goal
        unit: 'quizzes'
      },
      {
        category: 'Topics',
        value: totalTopics,
        max: 15, // 15 topics goal
        unit: 'topics'
      }
    ]
  }, [studyStats, documents, quizzes])

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload
      const percentage = Math.min((data.value / data.max) * 100, 100)
      return (
        <div className="bg-background border border-border rounded-lg p-3 shadow-lg">
          <p className="font-medium">{label}</p>
          <p className="text-sm text-muted-foreground">
            Progress: <span className="text-foreground font-medium">{data.value} / {data.max} {data.unit}</span>
          </p>
          <p className="text-sm text-muted-foreground">
            Completion: <span className="text-foreground font-medium">{percentage.toFixed(0)}%</span>
          </p>
        </div>
      )
    }
    return null
  }

  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--muted))" />
          <XAxis 
            dataKey="category" 
            stroke="hsl(var(--muted-foreground))"
            fontSize={12}
            angle={-45}
            textAnchor="end"
            height={60}
          />
          <YAxis 
            stroke="hsl(var(--muted-foreground))"
            fontSize={12}
          />
          <Tooltip content={<CustomTooltip />} />
          <Bar 
            dataKey="value" 
            fill="hsl(var(--primary))"
            radius={[4, 4, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

