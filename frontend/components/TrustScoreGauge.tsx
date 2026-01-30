'use client'

import { motion } from 'framer-motion'

interface TrustScoreGaugeProps {
  score: number
}

export default function TrustScoreGauge({ score }: TrustScoreGaugeProps) {
  const getScoreColor = (score: number) => {
    if (score >= 85) return 'from-accept-base to-accept-glow'
    if (score >= 60) return 'from-review-base to-review-glow'
    return 'from-reject-base to-reject-glow'
  }

  const getGlowClass = (score: number) => {
    if (score >= 85) return 'glow-accept'
    if (score >= 60) return 'glow-review'
    return 'glow-reject'
  }

  return (
    <div className="relative">
      <div className="bg-night-800/40 rounded-xl p-6 border border-night-700/30">
        <p className="text-night-400 text-sm font-light mb-4 tracking-wide">
          Trust Score
        </p>
        
        <div className="relative">
          {/* Animated score display */}
          <motion.div
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
            className={`text-6xl font-light mb-2 bg-gradient-to-br ${getScoreColor(score)} bg-clip-text text-transparent`}
          >
            <motion.span
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 1, delay: 0.2 }}
            >
              {score.toFixed(1)}
            </motion.span>
            <span className="text-2xl text-night-500 ml-1">%</span>
          </motion.div>

          {/* Breathing glow effect */}
          <motion.div
            animate={{
              opacity: [0.3, 0.6, 0.3],
            }}
            transition={{
              duration: 3,
              repeat: Infinity,
              ease: "easeInOut",
            }}
            className={`absolute inset-0 blur-2xl ${getGlowClass(score)} -z-10`}
          />
        </div>

        {/* Visual bar */}
        <div className="mt-6 h-2 bg-night-800 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${score}%` }}
            transition={{ duration: 1, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
            className={`h-full bg-gradient-to-r ${getScoreColor(score)} rounded-full`}
          />
        </div>
      </div>
    </div>
  )
}
