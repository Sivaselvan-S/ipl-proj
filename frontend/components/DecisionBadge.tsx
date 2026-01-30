'use client'

import { motion } from 'framer-motion'

interface DecisionBadgeProps {
  decision: 'ACCEPT' | 'REVIEW' | 'REJECT'
}

export default function DecisionBadge({ decision }: DecisionBadgeProps) {
  const getDecisionStyles = (decision: string) => {
    switch (decision) {
      case 'ACCEPT':
        return {
          bg: 'bg-accept-dim/20',
          border: 'border-accept-base/30',
          text: 'text-accept-glow',
          glow: 'glow-accept',
          icon: '✓',
          label: 'Accept',
          description: 'High confidence — Safe to auto-commit',
        }
      case 'REVIEW':
        return {
          bg: 'bg-review-dim/20',
          border: 'border-review-base/30',
          text: 'text-review-glow',
          glow: 'glow-review',
          icon: '⚠',
          label: 'Review',
          description: 'Medium confidence — Human review needed',
        }
      case 'REJECT':
        return {
          bg: 'bg-reject-dim/20',
          border: 'border-reject-base/30',
          text: 'text-reject-glow',
          glow: 'glow-reject',
          icon: '✕',
          label: 'Reject',
          description: 'Low confidence — Likely hallucination',
        }
      default:
        return {
          bg: 'bg-review-dim/20',
          border: 'border-review-base/30',
          text: 'text-review-glow',
          glow: 'glow-review',
          icon: '⚠',
          label: 'Review',
          description: 'Medium confidence — Human review needed',
        }
    }
  }

  const styles = getDecisionStyles(decision)

  return (
    <div className="relative">
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        className={`${styles.bg} rounded-xl p-6 border ${styles.border} ${styles.glow}`}
      >
        <p className="text-night-400 text-sm font-light mb-4 tracking-wide">
          Decision
        </p>

        <div className="flex items-center gap-4">
          {/* Icon with pulse */}
          <motion.div
            animate={{
              scale: [1, 1.1, 1],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              ease: "easeInOut",
            }}
            className={`w-12 h-12 rounded-full ${styles.bg} border ${styles.border} flex items-center justify-center text-2xl ${styles.text}`}
          >
            {styles.icon}
          </motion.div>

          {/* Decision label */}
          <div>
            <motion.h3
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className={`text-3xl font-light ${styles.text} tracking-wide`}
            >
              {styles.label}
            </motion.h3>
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.5, delay: 0.3 }}
              className="text-night-500 text-xs mt-1 font-light"
            >
              {styles.description}
            </motion.p>
          </div>
        </div>

        {/* Breathing glow background */}
        <motion.div
          animate={{
            opacity: [0.2, 0.4, 0.2],
          }}
          transition={{
            duration: 3,
            repeat: Infinity,
            ease: "easeInOut",
          }}
          className={`absolute inset-0 ${styles.glow} blur-xl -z-10 rounded-xl`}
        />
      </motion.div>
    </div>
  )
}
