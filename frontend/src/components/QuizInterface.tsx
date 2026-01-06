import { useState, useEffect } from 'react'
import { Question } from '../types'
import './QuizInterface.css'

interface QuizInterfaceProps {
  question: Question
  questionNumber: number
  totalQuestions: number
  onAnswer: (selectedOption: string, isCorrect: boolean) => void
  onNext: () => void
  onPrevious: () => void
  canGoNext: boolean
  canGoPrevious: boolean
}

function QuizInterface({
  question,
  questionNumber,
  totalQuestions,
  onAnswer,
  onNext,
  onPrevious,
  canGoNext,
  canGoPrevious,
}: QuizInterfaceProps) {
  const [selectedOption, setSelectedOption] = useState<string | null>(null)
  const [hasAnswered, setHasAnswered] = useState(false)
  const [isReading, setIsReading] = useState(false)
  const [buzzerPressed, setBuzzerPressed] = useState(false)
  const optionLetters = ['W', 'X', 'Y', 'Z']

  const pauseVoice = () => {
    window.speechSynthesis.cancel()
    setIsReading(false)
  }

  const startVoiceReading = () => {
    if (isReading) {
      pauseVoice()
      return
    }

    setIsReading(true)
    window.speechSynthesis.cancel()
    
    const queue: string[] = []
    
    if (question.subject) {
      queue.push(question.subject)
    }
    
    if (question.phase) {
      const phaseText = question.phase === 'toss-up' ? 'Toss up' : 'Bonus'
      queue.push(phaseText)
    }
    
    queue.push(question.question)
    
    if (question.category === 'multiple_choice' && question.options.length > 0) {
      question.options.forEach((option, index) => {
        queue.push(`${optionLetters[index]}. ${option}`)
      })
    }
    
    let currentIndex = 0
    
    const speakNext = () => {
      if (currentIndex >= queue.length) {
        setIsReading(false)
        return
      }
      
      const text = queue[currentIndex]
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.rate = 0.9
      utterance.pitch = 1
      utterance.volume = 1
      
      utterance.onend = () => {
        currentIndex++
        speakNext()
      }
      
      utterance.onerror = () => {
        setIsReading(false)
      }
      
      window.speechSynthesis.speak(utterance)
    }
    
    speakNext()
  }

  useEffect(() => {
    setSelectedOption(null)
    setHasAnswered(false)
    setBuzzerPressed(false)
    setIsReading(false)
    window.speechSynthesis.cancel()
    
    const timer = setTimeout(() => {
      startVoiceReading()
    }, 500)
    
    return () => {
      clearTimeout(timer)
      window.speechSynthesis.cancel()
    }
  }, [question.id])

  const playBeep = () => {
    try {
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)()
      const oscillator = audioContext.createOscillator()
      const gainNode = audioContext.createGain()
      
      oscillator.connect(gainNode)
      gainNode.connect(audioContext.destination)
      
      oscillator.frequency.value = 800
      oscillator.type = 'sine'
      
      const duration = 1.0
      gainNode.gain.setValueAtTime(0.3, audioContext.currentTime)
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + duration)
      
      oscillator.start(audioContext.currentTime)
      oscillator.stop(audioContext.currentTime + duration)
    } catch (error) {
      console.error('Error playing beep sound:', error)
    }
  }

  const speakFeedback = (isCorrect: boolean, correctAnswer: string): Promise<void> => {
    return new Promise((resolve) => {
      window.speechSynthesis.cancel()
      let message = ''
      if (isCorrect) {
        message = 'Correct!'
      } else {
        let displayAnswer = correctAnswer
        if (question.category === 'multiple_choice') {
          const optionLetterValues = ['W', 'X', 'Y', 'Z']
          const correctIndex = optionLetterValues.indexOf(correctAnswer.trim().toUpperCase())
          if (correctIndex >= 0 && correctIndex < question.options.length) {
            displayAnswer = question.options[correctIndex]
          }
        }
        message = `Wrong answer. Correct answer is ${displayAnswer}`
      }
      const utterance = new SpeechSynthesisUtterance(message)
      utterance.rate = 0.9
      utterance.pitch = 1
      utterance.volume = 1
      utterance.onend = () => {
        resolve()
      }
      utterance.onerror = () => {
        resolve()
      }
      window.speechSynthesis.speak(utterance)
    })
  }

  const handleBuzzer = () => {
    if (hasAnswered) return
    playBeep()
    pauseVoice()
    setBuzzerPressed(true)
  }

  const handleOptionSelect = async (option: string) => {
    if (hasAnswered) return
    pauseVoice()
    setSelectedOption(option)
    
    if (question.category === 'multiple_choice') {
      const isCorrect = checkAnswer(option, question.correct_answer)
      setHasAnswered(true)
      await speakFeedback(isCorrect, question.correct_answer)
      onAnswer(option, isCorrect)
    }
  }

  const checkAnswer = (selected: string, correct: string): boolean => {
    const selectedNorm = selected.trim().toLowerCase()
    const correctNorm = correct.trim().toUpperCase()
    
    if (selectedNorm === correctNorm.toLowerCase()) {
      return true
    }
    
    const optionLetterValues = ['W', 'X', 'Y', 'Z']
    const correctIndex = optionLetterValues.indexOf(correctNorm)
    
    if (correctIndex >= 0 && correctIndex < question.options.length) {
      const correctOption = question.options[correctIndex].trim().toLowerCase()
      if (selectedNorm === correctOption) {
        return true
      }
    }
    
    if (selectedNorm === correctNorm.toLowerCase()) {
      return true
    }
    
    return false
  }

  const handleSubmit = async () => {
    if (!selectedOption || hasAnswered) return
    
    pauseVoice()
    let isCorrect = false
    if (question.category === 'multiple_choice') {
      isCorrect = checkAnswer(selectedOption, question.correct_answer)
    } else {
      const selectedNorm = selectedOption.trim().toLowerCase()
      const correctNorm = question.correct_answer.trim().toLowerCase()
      isCorrect = selectedNorm === correctNorm
    }
    
    setHasAnswered(true)
    await speakFeedback(isCorrect, question.correct_answer)
    onAnswer(selectedOption, isCorrect)
  }

  const handleReadAloud = () => {
    startVoiceReading()
  }

  return (
    <div className="quiz-interface">
      <div className="question-header">
        <span className="question-number">
          Question {questionNumber} of {totalQuestions}
        </span>
        {question.phase && (
          <span className="question-phase">{question.phase.replace('-', ' ').toUpperCase()}</span>
        )}
        {question.subject && (
          <span className="question-category">{question.subject}</span>
        )}
      </div>

      <div className="question-content">
        <div className="buzzer-container">
          <button
            className={`buzzer-button ${buzzerPressed ? 'pressed' : ''}`}
            onClick={handleBuzzer}
            disabled={hasAnswered}
            aria-label="Buzzer"
          >
            {buzzerPressed ? '✓ BUZZED' : 'BUZZER'}
          </button>
        </div>
        
        <div className="question-text-container">
          <p className="question-text">{question.question}</p>
          <button
            className="read-aloud-btn"
            onClick={handleReadAloud}
            aria-label="Read question aloud"
          >
            {isReading ? '⏸️ Stop' : '🔊 Read Aloud'}
          </button>
        </div>

        {question.category === 'multiple_choice' && question.options.length > 0 && (
          <div className="options-container">
            {question.options.map((option, index) => {
              const optionLetter = optionLetters[index]
              const isSelected = selectedOption === option
              const isCorrect = hasAnswered && checkAnswer(option, question.correct_answer)
              const isWrong = hasAnswered && isSelected && !isCorrect

              return (
                <button
                  key={index}
                  className={`option-button ${isSelected ? 'selected' : ''} ${isCorrect ? 'correct' : ''} ${isWrong ? 'wrong' : ''}`}
                  onClick={() => handleOptionSelect(option)}
                  disabled={hasAnswered}
                >
                  <span className="option-letter">{optionLetter}.</span>
                  <span className="option-text">{option}</span>
                </button>
              )
            })}
          </div>
        )}
        
        {question.category === 'short_answer' && (
          <div className="short-answer-container">
            <p className="short-answer-note">This is a short answer question. The correct answer will be shown after submission.</p>
            <input
              type="text"
              className="short-answer-input"
              placeholder="Enter your answer..."
              value={selectedOption || ''}
              onChange={(e) => setSelectedOption(e.target.value)}
              disabled={hasAnswered}
            />
          </div>
        )}

        {hasAnswered && (
          <div className="answer-feedback">
            <div className={`feedback-message ${
              question.category === 'multiple_choice' 
                ? (selectedOption && checkAnswer(selectedOption, question.correct_answer) ? 'correct' : 'wrong')
                : (selectedOption && selectedOption.trim().toLowerCase() === question.correct_answer.trim().toLowerCase() ? 'correct' : 'wrong')
            }`}>
              {question.category === 'multiple_choice' 
                ? (selectedOption && checkAnswer(selectedOption, question.correct_answer)
                    ? '✓ Correct!' 
                    : `✗ Incorrect. Correct answer: ${question.correct_answer}`)
                : (selectedOption && selectedOption.trim().toLowerCase() === question.correct_answer.trim().toLowerCase()
                    ? '✓ Correct!' 
                    : `✗ Incorrect. Correct answer: ${question.correct_answer}`)
              }
            </div>
          </div>
        )}

        {!hasAnswered && question.category === 'short_answer' && (
          <button className="submit-button" onClick={handleSubmit} disabled={!selectedOption || !selectedOption.trim()}>
            Submit Answer
          </button>
        )}

        <div className="navigation-buttons">
          <button
            className="nav-button"
            onClick={onPrevious}
            disabled={!canGoPrevious}
          >
            ← Previous
          </button>
          <button
            className="nav-button"
            onClick={onNext}
            disabled={!canGoNext}
          >
            Next →
          </button>
        </div>
      </div>
    </div>
  )
}

export default QuizInterface

