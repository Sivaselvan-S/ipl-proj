'use client'

import { motion } from 'framer-motion'
import { VerificationResult } from '@/types'
import TrustScoreGauge from './TrustScoreGauge'
import DecisionBadge from './DecisionBadge'
import FieldScoreCard from './FieldScoreCard'

interface VerificationResultsProps {
  result: VerificationResult
  isVerifying: boolean
}

export default function VerificationResults({ result, isVerifying }: VerificationResultsProps) {
  const fieldEntries = Object.entries(result.field_scores)

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      className="glass-panel p-8 space-y-8"
    >
      {/* Results header */}
      <div>
        <h2 className="text-2xl font-light text-night-100 mb-1">
          Verification Analysis
        </h2>
        <p className="text-night-500 text-sm font-light">
          End-to-end document processing complete
        </p>
      </div>

      {/* Trust Score + Decision */}
      <div className="grid md:grid-cols-2 gap-6">
        <TrustScoreGauge score={result.trust_score} />
        <DecisionBadge decision={result.decision} />
      </div>

      {/* Extracted Fields Preview */}
      <div className="space-y-3">
        <h3 className="text-lg font-light text-night-200">
          Extracted Fields
        </h3>
        <div className="bg-night-900/50 border border-night-700 rounded-lg p-4 font-mono text-sm">
          <pre className="text-night-300 whitespace-pre-wrap break-words">
            {JSON.stringify(result.extracted_fields, null, 2)}
          </pre>
        </div>
      </div>

      {/* Field breakdown */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-light text-night-200">
            Field Confidence Breakdown
          </h3>
          <span className="text-night-600 text-sm font-light">
            {fieldEntries.length} fields analyzed
          </span>
        </div>

        <div className="space-y-3">
          {fieldEntries.map(([fieldName, score], index) => (
            <motion.div
              key={fieldName}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{
                duration: 0.5,
                delay: 0.1 + index * 0.1,
                ease: [0.16, 1, 0.3, 1],
              }}
            >
              <FieldScoreCard
                fieldName={fieldName}
                score={score}
              />
            </motion.div>
          ))}
        </div>
      </div>

      {/* OCR Text Preview */}
      {result.ocr_text && (
        <div className="space-y-3">
          <h3 className="text-lg font-light text-night-200">
            OCR Ground Truth
          </h3>
          <div className="bg-night-900/50 border border-night-700 rounded-lg p-4 max-h-48 overflow-y-auto">
            <pre className="text-night-400 text-xs whitespace-pre-wrap break-words font-mono">
              {result.ocr_text}
            </pre>
          </div>
        </div>
      )}

      {/* Interpretation guide */}
      <div className="pt-6 border-t border-night-700/50">
        <h4 className="text-sm font-medium text-night-400 mb-3 tracking-wide">
          Decision Guide
        </h4>
        <div className="space-y-2 text-xs font-light text-night-500">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accept-base" />
            <span>ACCEPT (≥85%) — High confidence, safe to auto-commit</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-review-base" />
            <span>REVIEW (60-84%) — Medium confidence, human review needed</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-reject-base" />
            <span>REJECT (&lt;60%) — Low confidence, likely hallucination</span>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
