'use client'

import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { X, FileText, Brain, BookOpen } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import apiClient from '@/lib/api'
import { Document, Quiz } from '@/types'
import toast from 'react-hot-toast'

const quizGenerationSchema = z.object({
  documentId: z.number().min(1, 'Please select a document'),
  difficulty: z.enum(['beginner', 'intermediate', 'advanced']),
  numQuestions: z.number().min(1).max(20),
  title: z.string().min(1, 'Title is required').max(100),
  topics: z.string().optional(),
})

type QuizGenerationForm = z.infer<typeof quizGenerationSchema>

interface QuizGenerationModalProps {
  onClose: () => void
  onQuizGenerated: (quiz: Quiz) => void
}

export function QuizGenerationModal({ onClose, onQuizGenerated }: QuizGenerationModalProps) {
  const [documents, setDocuments] = useState<Document[]>([])
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true)
  const [isGenerating, setIsGenerating] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
  } = useForm<QuizGenerationForm>({
    resolver: zodResolver(quizGenerationSchema),
    defaultValues: {
      difficulty: 'intermediate',
      numQuestions: 10,
    },
  })

  const selectedDocumentId = watch('documentId')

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

  const onSubmit = async (data: QuizGenerationForm) => {
    try {
      setIsGenerating(true)
      
      const result = await apiClient.generateQuiz(data.documentId, {
        difficulty: data.difficulty,
        numQuestions: data.numQuestions,
        topics: data.topics ? data.topics.split(',').map(t => t.trim()) : undefined,
      })

      toast.success('Quiz generated successfully!')
      onQuizGenerated(result)
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to generate quiz')
    } finally {
      setIsGenerating(false)
    }
  }

  const selectedDocument = documents.find(doc => doc.id === selectedDocumentId)

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <Card className="w-full max-w-2xl mx-4 max-h-[90vh] overflow-y-auto">
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Generate AI Quiz</CardTitle>
            <CardDescription>
              Create a personalized quiz from your documents
            </CardDescription>
          </div>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        </CardHeader>
        
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            {/* Document Selection */}
            <div className="space-y-2">
              <Label htmlFor="document">Select Document</Label>
              {isLoadingDocuments ? (
                <div className="flex items-center justify-center p-8">
                  <LoadingSpinner size="md" text="Loading documents..." />
                </div>
              ) : (
                <Select
                  value={selectedDocumentId?.toString() || ''}
                  onValueChange={(value) => setValue('documentId', parseInt(value))}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Choose a document" />
                  </SelectTrigger>
                  <SelectContent>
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
              {errors.documentId && (
                <p className="text-sm text-destructive">{errors.documentId.message}</p>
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
                  Uploaded on {new Date(selectedDocument.upload_date).toLocaleDateString()}
                </p>
              </div>
            )}

            {/* Quiz Title */}
            <div className="space-y-2">
              <Label htmlFor="title">Quiz Title</Label>
              <Input
                id="title"
                placeholder="Enter quiz title"
                {...register('title')}
                className={errors.title ? 'border-destructive' : ''}
              />
              {errors.title && (
                <p className="text-sm text-destructive">{errors.title.message}</p>
              )}
            </div>

            {/* Difficulty Level */}
            <div className="space-y-2">
              <Label>Difficulty Level</Label>
              <Select
                value={watch('difficulty')}
                onValueChange={(value) => setValue('difficulty', value as any)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="beginner">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                      <span>Beginner</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="intermediate">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                      <span>Intermediate</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="advanced">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                      <span>Advanced</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Number of Questions */}
            <div className="space-y-2">
              <Label htmlFor="numQuestions">Number of Questions</Label>
              <Input
                id="numQuestions"
                type="number"
                min="1"
                max="20"
                placeholder="10"
                {...register('numQuestions', { valueAsNumber: true })}
                className={errors.numQuestions ? 'border-destructive' : ''}
              />
              {errors.numQuestions && (
                <p className="text-sm text-destructive">{errors.numQuestions.message}</p>
              )}
              <p className="text-xs text-muted-foreground">
                Choose between 1-20 questions
              </p>
            </div>

            {/* Topics (Optional) */}
            <div className="space-y-2">
              <Label htmlFor="topics">Specific Topics (Optional)</Label>
              <Input
                id="topics"
                placeholder="e.g., machine learning, neural networks, algorithms"
                {...register('topics')}
              />
              <p className="text-xs text-muted-foreground">
                Comma-separated topics to focus on
              </p>
            </div>

            {/* AI Generation Info */}
            <div className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
              <div className="flex items-center space-x-2 mb-2">
                <Brain className="h-4 w-4 text-blue-600" />
                <span className="font-medium text-sm text-blue-900 dark:text-blue-100">
                  AI-Powered Generation
                </span>
              </div>
              <p className="text-xs text-blue-700 dark:text-blue-300">
                Our AI will analyze your document and generate high-quality, relevant questions 
                based on the content and your specified difficulty level.
              </p>
            </div>

            {/* Actions */}
            <div className="flex justify-end space-x-2">
              <Button variant="outline" onClick={onClose} disabled={isGenerating}>
                Cancel
              </Button>
              <Button 
                type="submit" 
                disabled={isGenerating || !selectedDocumentId}
                loading={isGenerating}
              >
                {isGenerating ? (
                  <>
                    <Brain className="mr-2 h-4 w-4 animate-pulse" />
                    Generating...
                  </>
                ) : (
                  <>
                    <BookOpen className="mr-2 h-4 w-4" />
                    Generate Quiz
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

