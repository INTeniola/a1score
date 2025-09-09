'use client'

import { Plus, Upload, Brain, BookOpen, Clock, FileText } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

const quickActions = [
  {
    title: 'Upload Document',
    description: 'Add a new document for analysis',
    icon: Upload,
    href: '/dashboard/documents',
    color: 'bg-blue-100 text-blue-600 dark:bg-blue-900 dark:text-blue-400',
  },
  {
    title: 'Generate Quiz',
    description: 'Create AI-powered quizzes',
    icon: BookOpen,
    href: '/dashboard/quizzes',
    color: 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-400',
  },
  {
    title: 'Explain Content',
    description: 'Get AI explanations',
    icon: Brain,
    href: '/dashboard/explanations',
    color: 'bg-purple-100 text-purple-600 dark:bg-purple-900 dark:text-purple-400',
  },
  {
    title: 'Start Study Session',
    description: 'Begin a focused study session',
    icon: Clock,
    href: '/dashboard/study-sessions',
    color: 'bg-orange-100 text-orange-600 dark:bg-orange-900 dark:text-orange-400',
  },
]

export function QuickActions() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Quick Actions</CardTitle>
        <CardDescription>
          Get started with your learning journey
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {quickActions.map((action) => {
            const Icon = action.icon
            return (
              <Button
                key={action.title}
                variant="outline"
                className="h-auto p-4 flex flex-col items-center space-y-2 hover:bg-accent/50 transition-colors"
                asChild
              >
                <a href={action.href}>
                  <div className={`p-3 rounded-lg ${action.color}`}>
                    <Icon className="h-6 w-6" />
                  </div>
                  <div className="text-center">
                    <p className="font-medium text-sm">{action.title}</p>
                    <p className="text-xs text-muted-foreground">
                      {action.description}
                    </p>
                  </div>
                </a>
              </Button>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}
