import './QuizSetSelector.css'

interface QuizSet {
  filename: string
  name: string
  question_count: number
}

interface QuizSetSelectorProps {
  quizSets: QuizSet[]
  selectedQuizSet: string | null
  onSelect: (filename: string) => void
}

function QuizSetSelector({ quizSets, selectedQuizSet, onSelect }: QuizSetSelectorProps) {
  return (
    <div className="quiz-set-selector">
      <label htmlFor="quiz-set-select" className="selector-label">
        Select Quiz Set:
      </label>
      <select
        id="quiz-set-select"
        value={selectedQuizSet || ''}
        onChange={(e) => onSelect(e.target.value)}
        className="selector-dropdown"
      >
        <option value="">-- Choose a quiz set --</option>
        {quizSets.map((set) => (
          <option key={set.filename} value={set.filename}>
            {set.name} ({set.question_count} questions)
          </option>
        ))}
      </select>
    </div>
  )
}

export default QuizSetSelector


