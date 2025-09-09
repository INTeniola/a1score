'use client'

import { useState, useEffect } from 'react'
import { 
  Brain, 
  Plus, 
  Filter,
  RefreshCw,
  Search,
  BookOpen,
  Star,
  Clock
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { ExplanationList } from '@/components/explanations/explanation-list'
import { ExplanationGenerationModal } from '@/components/explanations/explanation-generation-modal'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { ContentExplanation } from '@/types'
import { formatDate } from '@/lib/utils'
import toast from 'react-hot-toast'

export default function ExplanationsPage() {
  const [explanations, setExplanations] = useState<ContentExplanation[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showGenerationModal, setShowGenerationModal] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [filterType, setFilterType] = useState<string>('all')
  const [filterComplexity, setFilterComplexity] = useState<string>('all')
  const [filterRating, setFilterRating] = useState<string>('all')

  useEffect(() => {
    loadExplanations()
  }, [])

  const loadExplanations = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const explanationData = await apiClient.getExplanations(100, 0)
      setExplanations(explanationData)
    } catch (err) {
      setError('Failed to load explanations')
      console.error('Error loading explanations:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDeleteExplanation = async (explanationId: number) => {
    try {
      // Note: You'll need to add a delete endpoint to your API
      // await apiClient.deleteExplanation(explanationId)
      setExplanations(prev => prev.filter(exp => exp.id !== explanationId))
      toast.success('Explanation deleted successfully')
    } catch (err) {
      toast.error('Failed to delete explanation')
    }
  }

  const filteredExplanations = explanations.filter(explanation => {
    const matchesSearch = searchQuery === '' || 
      explanation.simplified_explanation.toLowerCase().includes(searchQuery.toLowerCase()) ||
      explanation.key_concepts.some(concept => 
        concept.term.toLowerCase().includes(searchQuery.toLowerCase())
      )
    
    const matchesType = filterType === 'all' || explanation.explanation_type === filterType
    const matchesComplexity = filterComplexity === 'all' || explanation.complexity_level === filterComplexity
    const matchesRating = filterRating === 'all' || 
      (filterRating === 'rated' && explanation.user_rating !== null) ||
      (filterRating === 'unrated' && explanation.user_rating === null)

    return matchesSearch && matchesType && matchesComplexity && matchesRating
  })

  const stats = {
    total: explanations.length,
    feynman: explanations.filter(e => e.explanation_type === 'feynman').length,
    averageRating: explanations.length > 0 
      ? explanations
          .filter(e => e.user_rating !== null)
          .reduce((sum, e) => sum + (e.user_rating || 0), 0) / 
        explanations.filter(e => e.user_rating !== null).length || 0
      : 0,
    totalUsage: explanations.reduce((sum, e) => sum + e.usage_count, 0)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading explanations..." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Explanations</h1>
          <p className="text-muted-foreground">
            AI-powered explanations using the Feynman Technique
          </p>
        </div>
        <Button onClick={() => setShowGenerationModal(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Generate Explanation
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Explanations</CardTitle>
            <Brain className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.total}</div>
            <p className="text-xs text-muted-foreground">
              Explanations generated
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Feynman Explanations</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.feynman}</div>
            <p className="text-xs text-muted-foreground">
              Using Feynman Technique
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Average Rating</CardTitle>
            <Star className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {stats.averageRating > 0 ? stats.averageRating.toFixed(1) : 'N/A'}
            </div>
            <p className="text-xs text-muted-foreground">
              User satisfaction
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Usage</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalUsage}</div>
            <p className="text-xs text-muted-foreground">
              Times accessed
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filters and Search */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Filter className="h-5 w-5" />
            <span>Search & Filters</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search explanations or concepts..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            
            <div className="flex gap-2">
              <Select value={filterType} onValueChange={setFilterType}>
                <SelectTrigger className="w-40">
                  <SelectValue placeholder="Type" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Types</SelectItem>
                  <SelectItem value="feynman">Feynman</SelectItem>
                  <SelectItem value="analogy">Analogy</SelectItem>
                  <SelectItem value="step_by_step">Step-by-step</SelectItem>
                  <SelectItem value="visual">Visual</SelectItem>
                  <SelectItem value="comparison">Comparison</SelectItem>
                </SelectContent>
              </Select>

              <Select value={filterComplexity} onValueChange={setFilterComplexity}>
                <SelectTrigger className="w-40">
                  <SelectValue placeholder="Complexity" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Levels</SelectItem>
                  <SelectItem value="beginner">Beginner</SelectItem>
                  <SelectItem value="intermediate">Intermediate</SelectItem>
                  <SelectItem value="advanced">Advanced</SelectItem>
                  <SelectItem value="expert">Expert</SelectItem>
                </SelectContent>
              </Select>

              <Select value={filterRating} onValueChange={setFilterRating}>
                <SelectTrigger className="w-32">
                  <SelectValue placeholder="Rating" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="rated">Rated</SelectItem>
                  <SelectItem value="unrated">Unrated</SelectItem>
                </SelectContent>
              </Select>

              <Button variant="outline" size="sm" onClick={loadExplanations}>
                <RefreshCw className="mr-2 h-4 w-4" />
                Refresh
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Explanations List */}
      <ExplanationList 
        explanations={filteredExplanations}
        onDelete={handleDeleteExplanation}
        onRefresh={loadExplanations}
      />

      {/* Generation Modal */}
      {showGenerationModal && (
        <ExplanationGenerationModal
          onClose={() => setShowGenerationModal(false)}
          onExplanationGenerated={(explanation) => {
            setExplanations(prev => [explanation, ...prev])
            setShowGenerationModal(false)
          }}
        />
      )}
    </div>
  )
}

