'use client'

import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { X, Brain, FileText, Target, Users, Lightbulb } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { Document, ContentExplanation } from '@/types'
import toast from 'react-hot-toast'

const explanationSchema = z.object({
  content: z.string().min(50, 'Content must be at least 50 characters'),
  explanation_type: z.enum(['feynman', 'analogy', 'step_by_step', 'visual', 'comparison']),
  complexity_level: z.enum(['beginner', 'intermediate', 'advanced', 'expert']),
  document_id: z.number().optional(),
  target_audience: z.string().min(1, 'Target audience is required'),
  use_rag_context: z.boolean().default(true),
})

type ExplanationForm = z.infer<typeof explanationSchema>

interface ExplanationGenerationModalProps {
  onClose: () => void
  onExplanationGenerated: (explanation: ContentExplanation) => void
}

export function ExplanationGenerationModal({ onClose, onExplanationGenerated }: ExplanationGenerationModalProps) {
  const [documents, setDocuments] = useState<Document[]>([])
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true)
  const [isGenerating, setIsGenerating] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
  } = useForm<ExplanationForm>({
    resolver: zodResolver(explanationSchema),
    defaultValues: {
      explanation_type: 'feynman',
      complexity_level: 'intermediate',
      target_audience: 'student',
      use_rag_context: true,
    },
  })

  const selectedDocumentId = watch('document_id')
  const explanationType = watch('explanation_type')

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      setIsLoadingDocuments(true)
      const docs = await apiClient.getDocuments()
      setDocuments(docs)
    } catch (err) {
      toast.error('Failed to load documents')
    } finally {
      setIsLoadingDocuments(false)
    }
  }

  const onSubmit = async (data: ExplanationForm) => {
    try {
      setIsGenerating(true)
      
      const result = await apiClient.explainContent({
        content: data.content,
        explanation_type: data.explanation_type,
        complexity_level: data.complexity_level,
        document_id: data.document_id,
        target_audience: data.target_audience,
        use_rag_context: data.use_rag_context,
      })

      toast.success('Explanation generated successfully!')
      onExplanationGenerated(result)
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to generate explanation')
    } finally {
      setIsGenerating(false)
    }
  }

  const selectedDocument = documents.find(doc => doc.id === selectedDocumentId)

  const explanationTypes = [
    {
      value: 'feynman',
      label: 'Feynman Technique',
      description: 'Explain complex concepts in simple terms',
      icon: Brain,
      color: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
    },
    {
      value: 'analogy',
      label: 'Analogy-Based',
      description: 'Use relatable comparisons and metaphors',
      icon: Lightbulb,
      color: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200'
    },
    {
      value: 'step_by_step',
      label: 'Step-by-Step',
      description: 'Break down into logical sequential steps',
      icon: Target,
      color: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
    },
    {
      value: 'visual',
      label: 'Visual',
      description: 'Focus on visual representations and diagrams',
      icon: FileText,
      color: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200'
    },
    {
      value: 'comparison',
      label: 'Comparison',
      description: 'Compare and contrast with similar concepts',
      icon: Users,
      color: 'bg-pink-100 text-pink-800 dark:bg-pink-900 dark:text-pink-200'
    }
  ]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <Card className="w-full max-w-4xl mx-4 max-h-[90vh] overflow-y-auto">
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Generate AI Explanation</CardTitle>
            <CardDescription>
              Create personalized explanations using advanced AI techniques
            </CardDescription>
          </div>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        </CardHeader>
        
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            {/* Content Input */}
            <div className="space-y-2">
              <Label htmlFor="content">Content to Explain</Label>
              <textarea
                id="content"
                placeholder="Enter the complex content you want explained..."
                {...register('content')}
                className={`w-full px-3 py-2 border border-input bg-background rounded-md text-sm min-h-[120px] resize-none focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 ${
                  errors.content ? 'border-destructive' : ''
                }`}
              />
              {errors.content && (
                <p className="text-sm text-destructive">{errors.content.message}</p>
              )}
              <p className="text-xs text-muted-foreground">
                Minimum 50 characters. The more detailed your input, the better the explanation.
              </p>
            </div>

            {/* Document Selection (Optional) */}
            <div className="space-y-2">
              <Label htmlFor="document">Reference Document (Optional)</Label>
              {isLoadingDocuments ? (
                <div className="flex items-center justify-center p-4">
                  <LoadingSpinner size="sm" text="Loading documents..." />
                </div>
              ) : (
                <Select
                  value={selectedDocumentId?.toString() || ''}
                  onValueChange={(value) => setValue('document_id', value ? parseInt(value) : undefined)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Choose a document for additional context" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">No document</SelectItem>
                    {documents.map((doc) => (
                      <SelectItem key={doc.id} value={doc.id.toString()}>
                        <div className="flex items-center space-x-2">
                          <FileText className="h-4 w-4" />
                          <span>{doc.title}</span>
                          <Badge variant="outline" className="text-xs">
                            {doc.file_type}
                          </Badge>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </div>

            {/* Selected Document Preview */}
            {selectedDocument && (
              <div className="p-4 bg-muted/50 rounded-lg">
                <div className="flex items-center space-x-2 mb-2">
                  <FileText className="h-4 w-4 text-muted-foreground" />
                  <span className="font-medium text-sm">{selectedDocument.title}</span>
                  <Badge variant="outline" className="text-xs">
                    {selectedDocument.file_type}
                  </Badge>
                </div>
                <p className="text-xs text-muted-foreground">
                  This document will provide additional context for the explanation
                </p>
              </div>
            )}

            {/* Explanation Type */}
            <div className="space-y-2">
              <Label>Explanation Type</Label>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {explanationTypes.map((type) => {
                  const Icon = type.icon
                  return (
                    <div
                      key={type.value}
                      className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                        explanationType === type.value
                          ? 'border-primary bg-primary/5'
                          : 'border-border hover:bg-accent/50'
                      }`}
                      onClick={() => setValue('explanation_type', type.value as any)}
                    >
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-primary/10 rounded-lg">
                          <Icon className="h-4 w-4 text-primary" />
                        </div>
                        <div className="flex-1">
                          <h3 className="font-medium text-sm">{type.label}</h3>
                          <p className="text-xs text-muted-foreground">{type.description}</p>
                        </div>
                        {explanationType === type.value && (
                          <div className="w-2 h-2 bg-primary rounded-full"></div>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>

            {/* Complexity Level */}
            <div className="space-y-2">
              <Label>Complexity Level</Label>
              <Select
                value={watch('complexity_level')}
                onValueChange={(value) => setValue('complexity_level', value as any)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="beginner">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                      <span>Beginner - Simple, everyday language</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="intermediate">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                      <span>Intermediate - Moderate complexity</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="advanced">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
                      <span>Advanced - Technical terminology</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="expert">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                      <span>Expert - Precise technical language</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Target Audience */}
            <div className="space-y-2">
              <Label htmlFor="target_audience">Target Audience</Label>
              <Input
                id="target_audience"
                placeholder="e.g., student, professional, general audience"
                {...register('target_audience')}
                className={errors.target_audience ? 'border-destructive' : ''}
              />
              {errors.target_audience && (
                <p className="text-sm text-destructive">{errors.target_audience.message}</p>
              )}
            </div>

            {/* RAG Context Toggle */}
            <div className="flex items-center justify-between p-3 border rounded-lg">
              <div>
                <h3 className="font-medium text-sm">Use RAG Context</h3>
                <p className="text-xs text-muted-foreground">
                  Include relevant information from your documents
                </p>
              </div>
              <input
                type="checkbox"
                checked={watch('use_rag_context')}
                onChange={(e) => setValue('use_rag_context', e.target.checked)}
                className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
              />
            </div>

            {/* AI Generation Info */}
            <div className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
              <div className="flex items-center space-x-2 mb-2">
                <Brain className="h-4 w-4 text-blue-600" />
                <span className="font-medium text-sm text-blue-900 dark:text-blue-100">
                  AI-Powered Explanation
                </span>
              </div>
              <p className="text-xs text-blue-700 dark:text-blue-300">
                Our AI will analyze your content and generate a comprehensive explanation using the selected technique. 
                The explanation will be tailored to your specified complexity level and target audience.
              </p>
            </div>

            {/* Actions */}
            <div className="flex justify-end space-x-2">
              <Button variant="outline" onClick={onClose} disabled={isGenerating}>
                Cancel
              </Button>
              <Button 
                type="submit" 
                disabled={isGenerating}
                loading={isGenerating}
              >
                {isGenerating ? (
                  <>
                    <Brain className="mr-2 h-4 w-4 animate-pulse" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Brain className="mr-2 h-4 w-4" />
                    Generate Explanation
                  </>
                )}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}

