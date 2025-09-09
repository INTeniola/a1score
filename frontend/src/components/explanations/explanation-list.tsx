'use client'

import { useState } from 'react'
import { 
  Brain, 
  Trash2, 
  MoreVertical,
  Calendar,
  Star,
  Eye,
  RefreshCw,
  BookOpen,
  Lightbulb,
  Target,
  TrendingUp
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
import { ContentExplanation } from '@/types'
import { formatDate, getDifficultyColor } from '@/lib/utils'

interface ExplanationListProps {
  explanations: ContentExplanation[]
  onDelete: (id: number) => void
  onRefresh: () => void
}

export function ExplanationList({ explanations, onDelete, onRefresh }: ExplanationListProps) {
  const [deletingId, setDeletingId] = useState<number | null>(null)
  const [expandedId, setExpandedId] = useState<number | null>(null)

  const handleDelete = async (id: number) => {
    setDeletingId(id)
    try {
      await onDelete(id)
    } finally {
      setDeletingId(null)
    }
  }

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'feynman':
        return Brain
      case 'analogy':
        return Lightbulb
      case 'step_by_step':
        return Target
      case 'visual':
        return Eye
      case 'comparison':
        return TrendingUp
      default:
        return BookOpen
    }
  }

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'feynman':
        return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
      case 'analogy':
        return 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200'
      case 'step_by_step':
        return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
      case 'visual':
        return 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200'
      case 'comparison':
        return 'bg-pink-100 text-pink-800 dark:bg-pink-900 dark:text-pink-200'
      default:
        return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
      case 'generating':
        return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
      case 'failed':
        return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
      default:
        return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
    }
  }

  if (explanations.length === 0) {
    return (
      <Card>
        <CardContent className="pt-6">
          <div className="text-center py-12">
            <div className="mx-auto w-24 h-24 bg-muted rounded-full flex items-center justify-center mb-4">
              <Brain className="h-12 w-12 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-semibold mb-2">No explanations yet</h3>
            <p className="text-muted-foreground mb-6">
              Generate your first AI-powered explanation to get started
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
          <CardTitle>Your Explanations</CardTitle>
          <CardDescription>
            {explanations.length} explanation{explanations.length !== 1 ? 's' : ''} available
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" onClick={onRefresh}>
          <RefreshCw className="mr-2 h-4 w-4" />
          Refresh
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {explanations.map((explanation) => {
            const TypeIcon = getTypeIcon(explanation.explanation_type)
            return (
              <div
                key={explanation.id}
                className="border rounded-lg p-4 hover:bg-accent/50 transition-colors"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4 flex-1 min-w-0">
                    <div className="flex-shrink-0">
                      <div className="p-2 bg-primary/10 rounded-lg">
                        <TypeIcon className="h-5 w-5 text-primary" />
                      </div>
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-2 mb-2">
                        <h3 className="font-medium text-sm">
                          {explanation.explanation_type.charAt(0).toUpperCase() + explanation.explanation_type.slice(1)} Explanation
                        </h3>
                        <Badge 
                          variant="outline" 
                          className={getTypeColor(explanation.explanation_type)}
                        >
                          {explanation.explanation_type}
                        </Badge>
                        <Badge 
                          variant="outline" 
                          className={getDifficultyColor(explanation.complexity_level)}
                        >
                          {explanation.complexity_level}
                        </Badge>
                        <Badge 
                          variant="outline" 
                          className={getStatusColor(explanation.status)}
                        >
                          {explanation.status}
                        </Badge>
                      </div>
                      
                      <p className="text-sm text-muted-foreground mb-2 line-clamp-2">
                        {explanation.simplified_explanation}
                      </p>
                      
                      <div className="flex items-center space-x-4 text-xs text-muted-foreground">
                        <div className="flex items-center space-x-1">
                          <Calendar className="h-3 w-3" />
                          <span>{formatDate(explanation.created_at)}</span>
                        </div>
                        
                        <div className="flex items-center space-x-1">
                          <Eye className="h-3 w-3" />
                          <span>{explanation.usage_count} views</span>
                        </div>
                        
                        {explanation.user_rating && (
                          <div className="flex items-center space-x-1">
                            <Star className="h-3 w-3 text-yellow-500" />
                            <span>{explanation.user_rating.toFixed(1)}</span>
                          </div>
                        )}
                        
                        {explanation.readability_score && (
                          <div className="flex items-center space-x-1">
                            <BookOpen className="h-3 w-3" />
                            <span>{explanation.readability_score.toFixed(0)} readability</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => setExpandedId(
                        expandedId === explanation.id ? null : explanation.id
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
                        <DropdownMenuItem asChild>
                          <a href={`/dashboard/explanations/${explanation.id}`}>
                            <Eye className="mr-2 h-4 w-4" />
                            View Details
                          </a>
                        </DropdownMenuItem>
                        <DropdownMenuItem>
                          <Star className="mr-2 h-4 w-4" />
                          Rate Explanation
                        </DropdownMenuItem>
                        <DropdownMenuItem
                          className="text-destructive"
                          onClick={() => handleDelete(explanation.id)}
                          disabled={deletingId === explanation.id}
                        >
                          <Trash2 className="mr-2 h-4 w-4" />
                          {deletingId === explanation.id ? 'Deleting...' : 'Delete'}
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                </div>

                {/* Expanded Details */}
                {expandedId === explanation.id && (
                  <div className="mt-4 pt-4 border-t space-y-3">
                    {/* Key Concepts */}
                    {explanation.key_concepts.length > 0 && (
                      <div>
                        <h4 className="text-sm font-medium mb-2">Key Concepts:</h4>
                        <div className="space-y-2">
                          {explanation.key_concepts.slice(0, 3).map((concept, index) => (
                            <div key={index} className="text-sm">
                              <span className="font-medium">{concept.term}:</span>
                              <span className="text-muted-foreground ml-2">{concept.definition}</span>
                            </div>
                          ))}
                          {explanation.key_concepts.length > 3 && (
                            <p className="text-xs text-muted-foreground">
                              +{explanation.key_concepts.length - 3} more concepts
                            </p>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Analogies */}
                    {explanation.analogies.length > 0 && (
                      <div>
                        <h4 className="text-sm font-medium mb-2">Analogies:</h4>
                        <div className="space-y-2">
                          {explanation.analogies.slice(0, 2).map((analogy, index) => (
                            <div key={index} className="text-sm bg-muted/50 p-2 rounded">
                              <span className="font-medium">{analogy.concept}:</span>
                              <span className="text-muted-foreground ml-2">{analogy.analogy}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Quality Metrics */}
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      {explanation.readability_score && (
                        <div>
                          <span className="text-muted-foreground">Readability:</span>
                          <span className="ml-2 font-medium">{explanation.readability_score.toFixed(0)}</span>
                        </div>
                      )}
                      {explanation.complexity_reduction && (
                        <div>
                          <span className="text-muted-foreground">Complexity Reduction:</span>
                          <span className="ml-2 font-medium">{(explanation.complexity_reduction * 100).toFixed(0)}%</span>
                        </div>
                      )}
                      {explanation.generation_time && (
                        <div>
                          <span className="text-muted-foreground">Generation Time:</span>
                          <span className="ml-2 font-medium">{explanation.generation_time.toFixed(1)}s</span>
                        </div>
                      )}
                      {explanation.generation_model && (
                        <div>
                          <span className="text-muted-foreground">Model:</span>
                          <span className="ml-2 font-medium">{explanation.generation_model}</span>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

