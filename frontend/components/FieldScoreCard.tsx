'use client'

import { motion } from 'framer-motion'

interface FieldScoreCardProps {
  fieldName: string
  score: number
}

export default function FieldScoreCard({ fieldName, score }: FieldScoreCardProps) {
  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-accept-glow'
    if (score >= 60) return 'text-review-glow'
    return 'text-reject-glow'
  }

  const getBarColor = (score: number) => {
    if (score >= 85) return 'bg-accept-base'
    if (score >= 60) return 'bg-review-base'
    return 'bg-reject-base'
  }

  const getConfidenceLabel = (score: number) => {
    if (score >= 85) return 'High'
    if (score >= 60) return 'Medium'
    return 'Low'
  }

  return (
    <div className="bg-night-800/20 rounded-lg p-4 border border-night-700/30 hover:border-night-600/50 transition-colors">
      <div className="flex items-center justify-between mb-3">
        <div className="flex-1">
          <h4 className="text-night-200 font-light tracking-wide">
            {fieldName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
          </h4>
          <p className="text-night-600 text-xs font-light mt-0.5">
            {getConfidenceLabel(score)} confidence
          </p>
        </div>
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.4, delay: 0.2 }}
          className={`text-2xl font-light ${getScoreColor(score)}`}
        >
          {score}
          <span className="text-sm text-night-500 ml-0.5">%</span>
        </motion.div>
      </div>

      {/* Score bar */}
      <div className="h-1.5 bg-night-800 rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${score}%` }}
          transition={{ duration: 0.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
          className={`h-full ${getBarColor(score)} rounded-full`}
        />
      </div>
    </div>
  )
}
