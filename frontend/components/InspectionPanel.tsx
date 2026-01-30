'use client'

import { useState, useRef } from 'react'
import { motion } from 'framer-motion'

interface InspectionPanelProps {
  onFileUpload: (file: File) => void
  isVerifying: boolean
}

export default function InspectionPanel({ onFileUpload, isVerifying }: InspectionPanelProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (file: File | null) => {
    if (!file) return
    
    // Validate file type
    const validTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg', 'image/tiff', 'image/bmp']
    if (!validTypes.includes(file.type)) {
      alert('Please upload a valid document (PDF, PNG, JPG, JPEG, TIFF, or BMP)')
      return
    }
    
    setSelectedFile(file)
  }

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0])
    }
  }

  const handleSubmit = () => {
    if (selectedFile) {
      onFileUpload(selectedFile)
    }
  }

  return (
    <div className="glass-panel p-8 space-y-8">
      {/* Panel header */}
      <div>
        <h2 className="text-2xl font-light text-night-100 mb-1">
          Document Upload
        </h2>
        <p className="text-night-500 text-sm font-light">
          Upload an invoice for automated verification
        </p>
      </div>

      {/* File Upload Area */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`
          relative border-2 border-dashed rounded-xl p-12
          transition-all duration-300
          ${dragActive 
            ? 'border-night-400 bg-night-800/50' 
            : 'border-night-700 hover:border-night-600'
          }
        `}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.png,.jpg,.jpeg,.tiff,.bmp"
          onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
          className="hidden"
        />
        
        <div className="text-center space-y-4">
          {/* Upload Icon */}
          <motion.div
            animate={{ y: dragActive ? -10 : 0 }}
            className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-night-800 border border-night-700"
          >
            <svg
              className="w-8 h-8 text-night-400"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
          </motion.div>

          {selectedFile ? (
            <div className="space-y-2">
              <p className="text-night-200 font-medium">
                {selectedFile.name}
              </p>
              <p className="text-night-500 text-sm">
                {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
              </p>
              <button
                onClick={() => fileInputRef.current?.click()}
                className="text-night-400 hover:text-night-300 text-sm underline underline-offset-4"
              >
                Change file
              </button>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="text-night-300 font-light">
                Drop your document here, or{' '}
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="text-night-400 hover:text-night-300 underline underline-offset-4"
                >
                  browse
                </button>
              </p>
              <p className="text-night-600 text-xs">
                Supports PDF, PNG, JPG, JPEG, TIFF, BMP
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Info Box */}
      <div className="bg-night-900/50 border border-night-700 rounded-lg p-4 space-y-2">
        <h3 className="text-night-300 text-sm font-medium">
          What happens next:
        </h3>
        <ol className="text-night-500 text-xs space-y-1 list-decimal list-inside font-light">
          <li>Document is processed with OCR (EasyOCR)</li>
          <li>Groq LLM extracts structured fields</li>
          <li>HallucinationJudge verifies accuracy</li>
          <li>Results displayed with trust score</li>
        </ol>
      </div>

      {/* Action Button */}
      <motion.button
        onClick={handleSubmit}
        disabled={isVerifying || !selectedFile}
        whileHover={{ scale: isVerifying || !selectedFile ? 1 : 1.02 }}
        whileTap={{ scale: isVerifying || !selectedFile ? 1 : 0.98 }}
        className={`
          w-full py-4 rounded-xl font-medium tracking-wide
          transition-all duration-300
          ${isVerifying || !selectedFile
            ? 'bg-night-700 text-night-500 cursor-not-allowed' 
            : 'bg-gradient-to-r from-night-600 to-night-700 hover:from-night-500 hover:to-night-600 text-night-100'
          }
        `}
      >
        {isVerifying ? (
          <span className="flex items-center justify-center gap-3">
            <motion.span
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
              className="inline-block w-4 h-4 border-2 border-night-500 border-t-night-400 rounded-full"
            />
            Processing document...
          </span>
        ) : (
          'Verify Document'
        )}
      </motion.button>
    </div>
  )
}
