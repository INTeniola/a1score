'use client'

import { useState, useEffect } from 'react'
import { Brain, Coffee, Eye, Lightbulb, RefreshCw, Sparkles } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { LoadingSpinner } from '@/components/ui/loading-spinner'

interface BreakSuggestion {
  id: string
  type: 'physical' | 'mental' | 'creative' | 'social'
  title: string
  description: string
  duration: number
  difficulty: 'easy' | 'medium' | 'hard'
  benefits: string[]
}

const mockSuggestions: BreakSuggestion[] = [
  {
    id: '1',
    type: 'physical',
    title: 'Eye Rest & Stretching',
    description: 'Give your eyes a break and stretch your body to improve circulation and reduce fatigue.',
    duration: 5,
    difficulty: 'easy',
    benefits: ['Reduces eye strain', 'Improves circulation', 'Prevents stiffness']
  },
  {
    id: '2',
    type: 'mental',
    title: 'Mindful Breathing',
    description: 'Practice deep breathing exercises to reset your focus and reduce stress.',
    duration: 3,
    difficulty: 'easy',
    benefits: ['Reduces stress', 'Improves focus', 'Calms the mind']
  },
  {
    id: '3',
    type: 'creative',
    title: 'Quick Sketch Session',
    description: 'Doodle or sketch something creative to engage different parts of your brain.',
    duration: 7,
    difficulty: 'medium',
    benefits: ['Boosts creativity', 'Engages right brain', 'Provides mental break']
  },
  {
    id: '4',
    type: 'physical',
    title: 'Desk Yoga',
    description: 'Simple yoga poses you can do at your desk to stretch and energize.',
    duration: 10,
    difficulty: 'easy',
    benefits: ['Improves posture', 'Reduces tension', 'Increases energy']
  },
  {
    id: '5',
    type: 'mental',
    title: 'Gratitude Journaling',
    description: 'Write down three things you\'re grateful for to boost your mood and perspective.',
    duration: 5,
    difficulty: 'easy',
    benefits: ['Improves mood', 'Shifts perspective', 'Reduces negativity']
  }
]

const suggestionIcons = {
  physical: Coffee,
  mental: Brain,
  creative: Lightbulb,
  social: Eye,
}

const suggestionColors = {
  physical: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
  mental: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
  creative: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
  social: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
}

const difficultyColors = {
  easy: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
  medium: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
  hard: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
}

export function AIBreakSuggestions() {
  const [suggestions, setSuggestions] = useState<BreakSuggestion[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [currentSuggestion, setCurrentSuggestion] = useState<BreakSuggestion | null>(null)

  useEffect(() => {
    loadSuggestions()
  }, [])

  const loadSuggestions = async () => {
    setIsLoading(true)
    // Simulate API call
    setTimeout(() => {
      const shuffled = [...mockSuggestions].sort(() => Math.random() - 0.5)
      setSuggestions(shuffled.slice(0, 3))
      setCurrentSuggestion(shuffled[0])
      setIsLoading(false)
    }, 1000)
  }

  const getNewSuggestion = () => {
    const available = suggestions.filter(s => s.id !== currentSuggestion?.id)
    if (available.length > 0) {
      const random = available[Math.floor(Math.random() * available.length)]
      setCurrentSuggestion(random)
    }
  }

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Sparkles className="h-5 w-5" />
            <span>AI Break Suggestions</span>
          </CardTitle>
          <CardDescription>
            Personalized break activities for optimal focus
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center py-8">
            <LoadingSpinner size="md" text="Generating suggestions..." />
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="flex items-center space-x-2">
            <Sparkles className="h-5 w-5" />
            <span>AI Break Suggestions</span>
          </CardTitle>
          <CardDescription>
            Personalized break activities for optimal focus
          </CardDescription>
        </div>
        <Button variant="ghost" size="icon" onClick={loadSuggestions}>
          <RefreshCw className="h-4 w-4" />
        </Button>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {/* Current Suggestion */}
        {currentSuggestion && (
          <div className="p-4 border rounded-lg bg-primary/5 border-primary/20">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center space-x-2">
                {React.createElement(suggestionIcons[currentSuggestion.type], {
                  className: "h-5 w-5 text-primary"
                })}
                <h3 className="font-medium">{currentSuggestion.title}</h3>
              </div>
              <div className="flex space-x-1">
                <Badge 
                  variant="outline" 
                  className={suggestionColors[currentSuggestion.type]}
                >
                  {currentSuggestion.type}
                </Badge>
                <Badge 
                  variant="outline" 
                  className={difficultyColors[currentSuggestion.difficulty]}
                >
                  {currentSuggestion.difficulty}
                </Badge>
              </div>
            </div>
            
            <p className="text-sm text-muted-foreground mb-3">
              {currentSuggestion.description}
            </p>
            
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4 text-xs text-muted-foreground">
                <span>⏱️ {currentSuggestion.duration} min</span>
                <span>💡 {currentSuggestion.benefits.length} benefits</span>
              </div>
              <Button size="sm" onClick={getNewSuggestion}>
                Try Another
              </Button>
            </div>
          </div>
        )}

        {/* Benefits */}
        {currentSuggestion && (
          <div className="space-y-2">
            <h4 className="text-sm font-medium">Benefits:</h4>
            <div className="space-y-1">
              {currentSuggestion.benefits.map((benefit, index) => (
                <div key={index} className="flex items-center space-x-2 text-xs">
                  <div className="w-1 h-1 bg-primary rounded-full"></div>
                  <span className="text-muted-foreground">{benefit}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* All Suggestions */}
        <div className="space-y-2">
          <h4 className="text-sm font-medium">Other Suggestions:</h4>
          <div className="space-y-2">
            {suggestions
              .filter(s => s.id !== currentSuggestion?.id)
              .slice(0, 2)
              .map((suggestion) => (
                <div
                  key={suggestion.id}
                  className="flex items-center justify-between p-2 border rounded hover:bg-accent/50 transition-colors cursor-pointer"
                  onClick={() => setCurrentSuggestion(suggestion)}
                >
                  <div className="flex items-center space-x-2">
                    {React.createElement(suggestionIcons[suggestion.type], {
                      className: "h-4 w-4 text-muted-foreground"
                    })}
                    <span className="text-sm font-medium">{suggestion.title}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Badge 
                      variant="outline" 
                      className={suggestionColors[suggestion.type]}
                    >
                      {suggestion.type}
                    </Badge>
                    <span className="text-xs text-muted-foreground">
                      {suggestion.duration}m
                    </span>
                  </div>
                </div>
              ))}
          </div>
        </div>

        {/* Tips */}
        <div className="p-3 bg-muted/50 rounded-lg">
          <h4 className="text-sm font-medium mb-2">💡 Pro Tips:</h4>
          <ul className="text-xs text-muted-foreground space-y-1">
            <li>• Take breaks every 25-30 minutes for optimal focus</li>
            <li>• Mix different types of breaks throughout your day</li>
            <li>• Use longer breaks for physical activities</li>
            <li>• Short mental breaks can be just as effective</li>
          </ul>
        </div>
      </CardContent>
    </Card>
  )
}

