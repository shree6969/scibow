import { useState, useEffect } from 'react'
import Login from './components/Login'
import QuizInterface from './components/QuizInterface'
import QuizSetSelector from './components/QuizSetSelector'
import ScoringPanel from './components/ScoringPanel'
import SessionManager from './components/SessionManager'
import AnalyticsDashboard from './components/AnalyticsDashboard'
import { QuizSet, Question, AnswerResult } from './types'
import { fetchQuizSets, fetchQuestions } from './api'
import { getApiBaseUrl } from './config'
import './App.css'

function App() {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))
  const [quizSets, setQuizSets] = useState<QuizSet[]>([])
  const [selectedQuizSet, setSelectedQuizSet] = useState<string | null>(null)
  const [questions, setQuestions] = useState<Question[]>([])
  const [filteredQuestions, setFilteredQuestions] = useState<Question[]>([])
  const [selectedSubject, setSelectedSubject] = useState<string>('')
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [answerHistory, setAnswerHistory] = useState<AnswerResult[]>([])
  const [loading, setLoading] = useState(false)
  const [sessionActive, setSessionActive] = useState(false)
  const [activeTab, setActiveTab] = useState<'quiz' | 'analytics'>('quiz')
  const [questionStartTime, setQuestionStartTime] = useState<number>(Date.now())

  useEffect(() => {
    if (token) {
      loadQuizSets()
    }
  }, [token])

  useEffect(() => {
    if (sessionActive && selectedQuizSet) {
      loadQuestions(selectedQuizSet)
    } else if (!sessionActive) {
      setQuestions([])
      setFilteredQuestions([])
      setCurrentQuestionIndex(0)
      setAnswerHistory([])
    }
  }, [sessionActive, selectedQuizSet])

  useEffect(() => {
    if (currentQuestionIndex >= 0 && currentQuestionIndex < filteredQuestions.length) {
      setQuestionStartTime(Date.now())
    }
  }, [currentQuestionIndex, filteredQuestions])

  const handleLogin = (authToken: string, authUserId: number) => {
    setToken(authToken)
    localStorage.setItem('token', authToken)
    localStorage.setItem('userId', authUserId.toString())
    setQuizSets([])
    setSelectedQuizSet(null)
    setQuestions([])
    setFilteredQuestions([])
    setSelectedSubject('')
    setCurrentQuestionIndex(0)
    setAnswerHistory([])
    setSessionActive(false)
    setActiveTab('quiz')
    setLoading(false)
  }

  const handleLogout = () => {
    setToken(null)
    localStorage.removeItem('token')
    localStorage.removeItem('userId')
    setQuizSets([])
    setSelectedQuizSet(null)
    setQuestions([])
    setFilteredQuestions([])
    setSelectedSubject('')
    setCurrentQuestionIndex(0)
    setAnswerHistory([])
    setSessionActive(false)
    setActiveTab('quiz')
    setLoading(false)
  }

  const loadQuizSets = async () => {
    try {
      const sets = await fetchQuizSets()
      setQuizSets(sets)
    } catch (error) {
      console.error('Failed to load quiz sets:', error)
    }
  }

  const loadQuestions = async (filename: string) => {
    setLoading(true)
    try {
      const qs = await fetchQuestions(filename)
      setQuestions(qs)
      setFilteredQuestions(qs)
      setCurrentQuestionIndex(0)
      setAnswerHistory([])
      setSelectedSubject('')
    } catch (error) {
      console.error('Failed to load questions:', error)
    } finally {
      setLoading(false)
    }
  }

  const getUniqueSubjects = (): string[] => {
    const subjects = new Set<string>()
    questions.forEach(q => {
      if (q.subject) {
        subjects.add(q.subject)
      }
    })
    return Array.from(subjects).sort()
  }

  const handleSubjectFilter = (subject: string) => {
    setSelectedSubject(subject)
    setCurrentQuestionIndex(0)
    setAnswerHistory([])
    
    if (subject === '') {
      setFilteredQuestions(questions)
    } else {
      const filtered = questions.filter(q => q.subject === subject)
      setFilteredQuestions(filtered)
    }
  }

  const handleQuizSetSelect = (filename: string) => {
    setSelectedQuizSet(filename)
  }

  const saveAnswerToDB = async (
    question: Question,
    selectedOption: string,
    isCorrect: boolean
  ) => {
    if (!token || !sessionActive) return

    try {
      const responseTime = Date.now() - questionStartTime
      await fetch(`${getApiBaseUrl()}/api/answers`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          question_id: question.id,
          question_text: question.question,
          selected_answer: selectedOption,
          correct_answer: question.correct_answer,
          is_correct: isCorrect,
          subject: question.subject,
          phase: question.phase,
          category: question.category,
          response_time_ms: responseTime,
        }),
      })
    } catch (error) {
      console.error('Failed to save answer to database:', error)
    }
  }

  const handleAnswer = (selectedOption: string, isCorrect: boolean) => {
    const currentQuestion = filteredQuestions[currentQuestionIndex]
    const result: AnswerResult = {
      questionId: currentQuestion.id,
      question: currentQuestion.question,
      selectedAnswer: selectedOption,
      correctAnswer: currentQuestion.correct_answer,
      isCorrect,
      timestamp: new Date().toISOString(),
    }
    setAnswerHistory([...answerHistory, result])
    
    if (sessionActive) {
      saveAnswerToDB(currentQuestion, selectedOption, isCorrect)
    }
    
    setTimeout(() => {
      if (currentQuestionIndex < filteredQuestions.length - 1) {
        setCurrentQuestionIndex(currentQuestionIndex + 1)
      }
    }, 1500)
  }

  const handleNext = () => {
    if (currentQuestionIndex < filteredQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1)
    }
  }

  const handlePrevious = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1)
    }
  }

  const handleReset = () => {
    setCurrentQuestionIndex(0)
    setAnswerHistory([])
  }

  if (!token) {
    return <Login onLogin={handleLogin} />
  }

  const currentQuestion = filteredQuestions[currentQuestionIndex]
  const uniqueSubjects = getUniqueSubjects()

  return (
    <div className="app">
      <div className="app-header">
        <div className="header-top">
          <h1>Science Bowl Quiz</h1>
          <button onClick={handleLogout} className="logout-button">Logout</button>
        </div>
        
        <SessionManager
          token={token}
          quizSet={selectedQuizSet}
          subjectFilter={selectedSubject}
          onSessionChange={setSessionActive}
        />

        <div className="header-controls">
          <QuizSetSelector
            quizSets={quizSets}
            selectedQuizSet={selectedQuizSet}
            onSelect={handleQuizSetSelect}
          />
          {selectedQuizSet && questions.length > 0 && (
            <div className="subject-filter">
              <label htmlFor="subject-select" className="selector-label">
                Filter by Subject:
              </label>
              <select
                id="subject-select"
                value={selectedSubject}
                onChange={(e) => handleSubjectFilter(e.target.value)}
                className="selector-dropdown"
              >
                <option value="">All Subjects</option>
                {uniqueSubjects.map((subject) => (
                  <option key={subject} value={subject}>
                    {subject}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        <div className="tabs">
          <button
            className={`tab-button ${activeTab === 'quiz' ? 'active' : ''}`}
            onClick={() => setActiveTab('quiz')}
          >
            Quiz
          </button>
          <button
            className={`tab-button ${activeTab === 'analytics' ? 'active' : ''}`}
            onClick={() => setActiveTab('analytics')}
          >
            Analytics Dashboard
          </button>
        </div>
      </div>

      <div className="app-content">
        {activeTab === 'quiz' && (
          <>
            {!sessionActive && (
              <div className="session-prompt">
                <p>Please select a quiz set and click "Start Science Bowl Quiz Session" to begin.</p>
              </div>
            )}
            
            {loading && sessionActive && <div className="loading">Loading questions...</div>}
            
            {!loading && sessionActive && selectedQuizSet && currentQuestion && (
              <QuizInterface
                question={currentQuestion}
                questionNumber={currentQuestionIndex + 1}
                totalQuestions={filteredQuestions.length}
                onAnswer={handleAnswer}
                onNext={handleNext}
                onPrevious={handlePrevious}
                canGoNext={currentQuestionIndex < filteredQuestions.length - 1}
                canGoPrevious={currentQuestionIndex > 0}
              />
            )}

            {!loading && sessionActive && selectedQuizSet && filteredQuestions.length > 0 && (
              <ScoringPanel
                answerHistory={answerHistory}
                totalQuestions={filteredQuestions.length}
                onReset={handleReset}
              />
            )}

            {!loading && sessionActive && selectedQuizSet && filteredQuestions.length === 0 && questions.length > 0 && (
              <div className="no-questions">
                <p>No questions found for the selected subject filter.</p>
              </div>
            )}
          </>
        )}

        {activeTab === 'analytics' && (
          <AnalyticsDashboard token={token} />
        )}
      </div>
    </div>
  )
}

export default App
