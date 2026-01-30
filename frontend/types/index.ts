export interface VerificationResult {
  trust_score: number
  field_scores: Record<string, number>
  decision: 'ACCEPT' | 'REVIEW' | 'REJECT'
  extracted_fields: Record<string, string>
  ocr_text: string
}

export interface ExtractedField {
  name: string
  value: string
}
