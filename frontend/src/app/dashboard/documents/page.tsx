'use client'

import { useState, useEffect, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { 
  Upload, 
  FileText, 
  Trash2, 
  Download, 
  Eye, 
  Clock,
  CheckCircle,
  AlertCircle,
  X
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import { DocumentUpload } from '@/components/documents/document-upload'
import { DocumentList } from '@/components/documents/document-list'
import apiClient from '@/lib/api'
import { Document, FileUpload } from '@/types'
import { formatDate, formatFileSize, getFileTypeIcon } from '@/lib/utils'
import toast from 'react-hot-toast'

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [uploadQueue, setUploadQueue] = useState<FileUpload[]>([])
  const [showUploadModal, setShowUploadModal] = useState(false)

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const docs = await apiClient.getDocuments()
      setDocuments(docs)
    } catch (err) {
      setError('Failed to load documents')
      console.error('Error loading documents:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = useCallback(async (files: File[]) => {
    const newUploads: FileUpload[] = files.map(file => ({
      id: Math.random().toString(36).substr(2, 9),
      file,
      progress: 0,
      status: 'pending' as const,
    }))

    setUploadQueue(prev => [...prev, ...newUploads])

    // Process each file
    for (const upload of newUploads) {
      try {
        // Update status to uploading
        setUploadQueue(prev => 
          prev.map(u => 
            u.id === upload.id 
              ? { ...u, status: 'uploading' as const }
              : u
          )
        )

        // Upload file with progress tracking
        const result = await apiClient.uploadDocument(
          upload.file,
          (progress) => {
            setUploadQueue(prev => 
              prev.map(u => 
                u.id === upload.id 
                  ? { ...u, progress }
                  : u
              )
            )
          }
        )

        // Update status to processing
        setUploadQueue(prev => 
          prev.map(u => 
            u.id === upload.id 
              ? { ...u, status: 'processing' as const, progress: 100 }
              : u
          )
        )

        // Poll for processing completion
        const pollProcessingStatus = async () => {
          try {
            const status = await apiClient.getProcessingStatus(result.document_id)
            if (status.status === 'completed') {
              setUploadQueue(prev => 
                prev.map(u => 
                  u.id === upload.id 
                    ? { ...u, status: 'completed' as const, documentId: result.document_id }
                    : u
                )
              )
              toast.success(`${upload.file.name} processed successfully!`)
              loadDocuments() // Refresh documents list
            } else if (status.status === 'failed') {
              setUploadQueue(prev => 
                prev.map(u => 
                  u.id === upload.id 
                    ? { ...u, status: 'error' as const, error: 'Processing failed' }
                    : u
                )
              )
              toast.error(`Failed to process ${upload.file.name}`)
            } else {
              // Still processing, check again in 2 seconds
              setTimeout(pollProcessingStatus, 2000)
            }
          } catch (err) {
            setUploadQueue(prev => 
              prev.map(u => 
                u.id === upload.id 
                  ? { ...u, status: 'error' as const, error: 'Status check failed' }
                  : u
              )
            )
          }
        }

        // Start polling after a short delay
        setTimeout(pollProcessingStatus, 1000)

      } catch (err: any) {
        setUploadQueue(prev => 
          prev.map(u => 
            u.id === upload.id 
              ? { 
                  ...u, 
                  status: 'error' as const, 
                  error: err.response?.data?.detail || 'Upload failed' 
                }
              : u
          )
        )
        toast.error(`Failed to upload ${upload.file.name}`)
      }
    }
  }, [])

  const removeFromQueue = (uploadId: string) => {
    setUploadQueue(prev => prev.filter(u => u.id !== uploadId))
  }

  const handleDeleteDocument = async (documentId: number) => {
    try {
      await apiClient.deleteDocument(documentId)
      setDocuments(prev => prev.filter(doc => doc.id !== documentId))
      toast.success('Document deleted successfully')
    } catch (err) {
      toast.error('Failed to delete document')
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <LoadingSpinner size="lg" text="Loading documents..." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Documents</h1>
          <p className="text-muted-foreground">
            Upload and manage your study documents
          </p>
        </div>
        <Button onClick={() => setShowUploadModal(true)}>
          <Upload className="mr-2 h-4 w-4" />
          Upload Document
        </Button>
      </div>

      {/* Upload Queue */}
      {uploadQueue.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Queue</CardTitle>
            <CardDescription>
              Files being uploaded and processed
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {uploadQueue.map((upload) => (
                <div
                  key={upload.id}
                  className="flex items-center space-x-4 p-4 border rounded-lg"
                >
                  <div className="flex-shrink-0">
                    {upload.status === 'completed' ? (
                      <CheckCircle className="h-8 w-8 text-green-600" />
                    ) : upload.status === 'error' ? (
                      <AlertCircle className="h-8 w-8 text-red-600" />
                    ) : (
                      <FileText className="h-8 w-8 text-muted-foreground" />
                    )}
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">
                      {upload.file.name}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {formatFileSize(upload.file.size)}
                    </p>
                    
                    {upload.status === 'uploading' || upload.status === 'processing' ? (
                      <div className="mt-2">
                        <Progress value={upload.progress} className="h-2" />
                        <p className="text-xs text-muted-foreground mt-1">
                          {upload.status === 'uploading' ? 'Uploading...' : 'Processing...'}
                        </p>
                      </div>
                    ) : upload.status === 'error' ? (
                      <p className="text-xs text-red-600 mt-1">
                        {upload.error}
                      </p>
                    ) : upload.status === 'completed' ? (
                      <p className="text-xs text-green-600 mt-1">
                        Ready for use
                      </p>
                    ) : null}
                  </div>
                  
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => removeFromQueue(upload.id)}
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Documents List */}
      <DocumentList 
        documents={documents}
        onDelete={handleDeleteDocument}
        onRefresh={loadDocuments}
      />

      {/* Upload Modal */}
      {showUploadModal && (
        <DocumentUpload
          onUpload={handleFileUpload}
          onClose={() => setShowUploadModal(false)}
        />
      )}
    </div>
  )
}
