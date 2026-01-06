import axios from 'axios'
import { QuizSet, Question } from './types'
import { getApiBaseUrl } from './config'

const API_BASE_URL = getApiBaseUrl()

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const fetchQuizSets = async (): Promise<QuizSet[]> => {
  const response = await api.get<QuizSet[]>('/api/quiz-sets')
  return response.data
}

export const fetchQuestions = async (filename: string): Promise<Question[]> => {
  const response = await api.get<Question[]>(`/api/quiz-sets/${filename}/questions`)
  return response.data
}

export const fetchQuestion = async (filename: string, questionId: number): Promise<Question> => {
  const response = await api.get<Question>(`/api/quiz-sets/${filename}/questions/${questionId}`)
  return response.data
}


