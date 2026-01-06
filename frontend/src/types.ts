export interface QuizSet {
  filename: string
  name: string
  question_count: number
}

export interface Question {
  id: number
  question: string
  options: string[]
  correct_answer: string
  category?: string
  phase?: string
  subject?: string
}

export interface AnswerResult {
  questionId: number
  question: string
  selectedAnswer: string
  correctAnswer: string
  isCorrect: boolean
  timestamp: string
}


