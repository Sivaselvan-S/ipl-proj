'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import InspectionPanel from '@/components/InspectionPanel'
import VerificationResults from '@/components/VerificationResults'
import { VerificationResult } from '@/types'

export default function Home() {
  const [verificationResult, setVerificationResult] = useState<VerificationResult | null>(null)
  const [isVerifying, setIsVerifying] = useState(false)

  const handleFileUpload = async (file: File) => {
    setIsVerifying(true)
    setVerificationResult(null)
    
    try {
      // Create FormData with the uploaded file
      const formData = new FormData()
      formData.append('file', file)

      // Call the real document verification endpoint
      const response = await fetch('http://localhost:8000/verify-document', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Verification failed' }))
        throw new Error(error.detail || 'Verification failed')
      }

      const result = await response.json()
      
      // Smooth delay for premium feel
      setTimeout(() => {
        setVerificationResult(result)
        setIsVerifying(false)
      }, 800)
    } catch (error) {
      console.error('Verification error:', error)
      setIsVerifying(false)
      
      const message = error instanceof Error ? error.message : 'Unable to connect to verification service'
      alert(message)
    }
  }

  return (
    <main className="min-h-screen animated-gradient grain-texture relative">
      {/* Ambient orbs for depth - very subtle */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <motion.div
          className="absolute top-1/4 -left-32 w-96 h-96 bg-night-600/10 rounded-full blur-3xl"
          animate={{
            x: [0, 50, 0],
            y: [0, -30, 0],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
        <motion.div
          className="absolute bottom-1/4 -right-32 w-96 h-96 bg-night-500/10 rounded-full blur-3xl"
          animate={{
            x: [0, -50, 0],
            y: [0, 30, 0],
          }}
          transition={{
            duration: 25,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      </div>

      <div className="relative z-10 container mx-auto px-6 py-12 max-w-7xl">
        {/* Header - editorial style */}
        <motion.header
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          className="mb-16"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="w-1 h-8 bg-gradient-to-b from-night-400 to-night-600 rounded-full" />
            <h1 className="text-4xl font-light tracking-tight text-night-50">
              Sentinel <span className="font-medium">IDP</span>
            </h1>
          </div>
          <p className="text-night-400 text-lg font-light ml-4 tracking-wide">
            Forensic validation of LLM extractions
          </p>
        </motion.header>

        {/* Main content grid */}
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left panel - Input/Inspection */}
          <motion.div
            initial={{ opacity: 0, x: -40 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
          >
            <InspectionPanel
              onFileUpload={handleFileUpload}
              isVerifying={isVerifying}
            />
          </motion.div>

          {/* Right panel - Results */}
          <motion.div
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
          >
            <AnimatePresence mode="wait">
              {verificationResult ? (
                <VerificationResults
                  key="results"
                  result={verificationResult}
                  isVerifying={isVerifying}
                />
              ) : (
                <motion.div
                  key="placeholder"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="glass-panel h-full min-h-[600px] flex items-center justify-center"
                >
                  <div className="text-center space-y-4">
                    <motion.div
                      animate={{
                        scale: [1, 1.1, 1],
                        opacity: [0.3, 0.5, 0.3],
                      }}
                      transition={{
                        duration: 4,
                        repeat: Infinity,
                        ease: "easeInOut",
                      }}
                      className="w-24 h-24 mx-auto rounded-full border-2 border-night-600/30"
                    />
                    <p className="text-night-500 font-light text-lg">
                      Awaiting verification request
                    </p>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        </div>

        {/* Footer - subtle branding */}
        <motion.footer
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 1 }}
          className="mt-20 text-center"
        >
          <p className="text-night-600 text-sm font-light tracking-wider">
            Phase 1 • Core Logic • Hallucination Detection Engine
          </p>
        </motion.footer>
      </div>
    </main>
  )
}
