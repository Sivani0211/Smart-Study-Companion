
import { useState } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function getErrorMessage(data) {
  if (!data) return 'Something went wrong. Please try again.'

  if (typeof data.detail === 'string') {
    return data.detail
  }

  if (Array.isArray(data.detail)) {
    return data.detail
      .map((item) => item.msg || JSON.stringify(item))
      .join(', ')
  }

  if (data.message) return data.message

  return 'Something went wrong. Please try again.'
}

function formatValue(value) {
  if (value === null || value === undefined) return 'No data available'

  if (typeof value === 'string' || typeof value === 'number') {
    return String(value)
  }

  if (typeof value === 'boolean') {
    return value ? 'Yes' : 'No'
  }

  return JSON.stringify(value, null, 2)
}

/* ---------------- MARKDOWN RENDERER ---------------- */

function MarkdownRenderer({ content }) {
  if (!content) {
    return <p className="text-slate-500">No content available.</p>
  }

  if (typeof content !== 'string') {
    return <ResultView data={content} />
  }

  const normalizedContent = content
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')

  const lines = normalizedContent.split('\n')
  const elements = []
  let index = 0

  const isTableRow = (line) =>
    line.trim().startsWith('|') && line.trim().endsWith('|')

  const isSeparator = (line) =>
    /^\|?[\s:|-]+\|?$/.test(line.trim()) && line.includes('-')

  while (index < lines.length) {
    const line = lines[index].trim()

    if (!line) {
      index++
      continue
    }

    if (line.startsWith('### ')) {
      elements.push(
        <h3
          key={index}
          className="mb-2 mt-5 text-lg font-bold text-slate-800"
        >
          {line.replace(/^###\s+/, '')}
        </h3>
      )
      index++
      continue
    }

    if (line.startsWith('## ')) {
      elements.push(
        <h2
          key={index}
          className="mb-3 mt-6 text-xl font-bold text-blue-800"
        >
          {line.replace(/^##\s+/, '')}
        </h2>
      )
      index++
      continue
    }

    if (line.startsWith('# ')) {
      elements.push(
        <h1
          key={index}
          className="mb-4 mt-5 text-2xl font-bold text-blue-900"
        >
          {line.replace(/^#\s+/, '')}
        </h1>
      )
      index++
      continue
    }

    if (isTableRow(line)) {
      const tableLines = []

      while (index < lines.length && isTableRow(lines[index].trim())) {
        const currentLine = lines[index].trim()

        if (!isSeparator(currentLine)) {
          tableLines.push(currentLine)
        }

        index++
      }

      const rows = tableLines.map((row) =>
        row
          .replace(/^\|/, '')
          .replace(/\|$/, '')
          .split('|')
          .map((cell) => cell.trim())
      )

      if (rows.length > 0) {
        const headers = rows[0]
        const bodyRows = rows.slice(1)

        elements.push(
          <div
            key={`table-${index}`}
            className="my-4 w-full overflow-x-auto rounded-xl border border-slate-200"
          >
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-blue-100 text-blue-900">
                <tr>
                  {headers.map((header, headerIndex) => (
                    <th
                      key={headerIndex}
                      className="border-b border-blue-200 px-4 py-3 font-bold"
                    >
                      {header}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {bodyRows.map((row, rowIndex) => (
                  <tr
                    key={rowIndex}
                    className={
                      rowIndex % 2 === 0 ? 'bg-white' : 'bg-slate-50'
                    }
                  >
                    {headers.map((_, cellIndex) => (
                      <td
                        key={cellIndex}
                        className="border-b border-slate-200 px-4 py-3 align-top text-slate-700"
                      >
                        {row[cellIndex] || ''}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      }

      continue
    }

    if (/^[-*]\s+/.test(line)) {
      const items = []

      while (
        index < lines.length &&
        /^[-*]\s+/.test(lines[index].trim())
      ) {
        items.push(lines[index].trim().replace(/^[-*]\s+/, ''))
        index++
      }

      elements.push(
        <ul
          key={`list-${index}`}
          className="my-3 list-disc space-y-2 pl-6 text-slate-700"
        >
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{item}</li>
          ))}
        </ul>
      )

      continue
    }

    if (/^\d+[.)]\s+/.test(line)) {
      const items = []

      while (
        index < lines.length &&
        /^\d+[.)]\s+/.test(lines[index].trim())
      ) {
        items.push(lines[index].trim().replace(/^\d+[.)]\s+/, ''))
        index++
      }

      elements.push(
        <ol
          key={`ordered-${index}`}
          className="my-3 list-decimal space-y-2 pl-6 text-slate-700"
        >
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{item}</li>
          ))}
        </ol>
      )

      continue
    }

    if (/^---+$/.test(line)) {
      elements.push(
        <hr key={index} className="my-5 border-slate-200" />
      )
      index++
      continue
    }

    elements.push(
      <p
        key={index}
        className="my-2 whitespace-pre-wrap leading-7 text-slate-700"
      >
        {line.replace(/\*\*(.*?)\*\*/g, '$1').replace(/\*(.*?)\*/g, '$1')}
      </p>
    )

    index++
  }

  return <div className="min-w-0">{elements}</div>
}

/* ---------------- RESULT VIEW ---------------- */

function ResultView({ data }) {
  if (data === null || data === undefined) return null

  if (typeof data === 'string') {
    return (
      <div className="rounded-xl bg-white p-5">
        <MarkdownRenderer content={data} />
      </div>
    )
  }

  if (typeof data !== 'object') {
    return <p className="text-slate-700">{String(data)}</p>
  }

  if (Array.isArray(data)) {
    return (
      <div className="space-y-3">
        {data.map((item, index) => (
          <div key={index} className="rounded-lg bg-white p-3">
            <ResultView data={item} />
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {Object.entries(data).map(([key, value]) => (
        <div
          key={key}
          className="rounded-lg border border-slate-200 bg-white p-4"
        >
          <h4 className="mb-2 font-semibold capitalize text-slate-800">
            {key.replace(/_/g, ' ')}
          </h4>

          {typeof value === 'object' && value !== null ? (
            <ResultView data={value} />
          ) : (
            <p className="whitespace-pre-wrap break-words text-slate-700">
              {formatValue(value)}
            </p>
          )}
        </div>
      ))}
    </div>
  )
}

/* ---------------- FEATURE CARD ---------------- */

function FeatureCard({ icon, title, description, children }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">
      <div className="mb-4 flex items-start gap-3">
        <span className="text-3xl">{icon}</span>

        <div>
          <h2 className="text-lg font-bold text-slate-800">{title}</h2>
          <p className="mt-1 text-sm text-slate-500">{description}</p>
        </div>
      </div>

      {children}
    </section>
  )
}

/* ---------------- QUIZ RESULT ---------------- */

function QuizResult({ data }) {
  const questions = data?.quiz?.questions || data?.questions || []

  const [answers, setAnswers] = useState({})
  const [submitted, setSubmitted] = useState(false)

  if (!questions.length) {
    return (
      <div className="rounded-xl bg-white p-4">
        <ResultView data={data} />
      </div>
    )
  }

  const handleAnswerSelect = (questionIndex, optionKey) => {
    if (submitted) return

    setAnswers((previous) => {
      const updatedAnswers = { ...previous }

      if (updatedAnswers[questionIndex] === optionKey) {
        delete updatedAnswers[questionIndex]
      } else {
        updatedAnswers[questionIndex] = optionKey
      }

      return updatedAnswers
    })
  }

  const handleSubmit = () => {
    if (Object.keys(answers).length !== questions.length) {
      alert('Please answer all questions before submitting.')
      return
    }

    setSubmitted(true)
  }

  const correctCount = questions.filter(
    (question, index) =>
      answers[index] === question.correct_answer
  ).length

  const percentage = Math.round(
    (correctCount / questions.length) * 100
  )

  return (
    <div className="space-y-5 rounded-xl bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-xl font-bold text-slate-800">
          Practice Quiz
        </h3>

        <span className="rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-800">
          {questions.length} Questions
        </span>
      </div>

      <p className="text-sm text-slate-500">
        Click a selected option again to deselect your answer.
      </p>

      {questions.map((question, index) => (
        <div
          key={index}
          className="rounded-xl border border-slate-200 p-4"
        >
          <p className="mb-3 font-semibold text-slate-800">
            {index + 1}. {question.question}
          </p>

          <div className="space-y-2">
            {Object.entries(question.options || {}).map(
              ([optionKey, optionValue]) => {
                const isCorrect =
                  question.correct_answer === optionKey

                const isSelected = answers[index] === optionKey

                let optionStyle =
                  'border-slate-200 hover:bg-blue-50'

                if (submitted && isCorrect) {
                  optionStyle = 'border-green-500 bg-green-50'
                } else if (submitted && isSelected && !isCorrect) {
                  optionStyle = 'border-red-500 bg-red-50'
                } else if (isSelected) {
                  optionStyle = 'border-blue-500 bg-blue-50'
                }

                return (
                  <button
                    key={optionKey}
                    type="button"
                    disabled={submitted}
                    aria-pressed={isSelected}
                    onClick={() => handleAnswerSelect(index, optionKey)}
                    className={`flex w-full items-start gap-3 rounded-lg border p-3 text-left transition ${optionStyle} ${
                      submitted ? 'cursor-default' : 'cursor-pointer'
                    }`}
                  >
                    <span
                      className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border text-xs font-bold ${
                        isSelected
                          ? 'border-blue-600 bg-blue-600 text-white'
                          : 'border-slate-400 text-transparent'
                      }`}
                    >
                      {isSelected ? 'âœ“' : ''}
                    </span>

                    <span className="text-sm text-slate-700">
                      <strong>{optionKey}.</strong>{' '}
                      {typeof optionValue === 'object'
                        ? JSON.stringify(optionValue)
                        : optionValue}
                    </span>
                  </button>
                )
              }
            )}
          </div>

          {submitted && (
            <div className="mt-3 rounded-lg bg-slate-50 p-3 text-sm">
              <p className="font-semibold text-slate-800">
                Correct answer: {question.correct_answer}
              </p>

              {question.explanation && (
                <p className="mt-1 text-slate-600">
                  {question.explanation}
                </p>
              )}
            </div>
          )}
        </div>
      ))}

      {!submitted ? (
        <div>
          <p className="mb-3 text-sm text-slate-600">
            Answered: {Object.keys(answers).length}/{questions.length}
          </p>

          <button
            type="button"
            onClick={handleSubmit}
            className="w-full rounded-lg bg-blue-600 px-5 py-3 font-semibold text-white hover:bg-blue-700"
          >
            Submit Quiz
          </button>
        </div>
      ) : (
        <div className="rounded-xl bg-blue-50 p-5 text-center">
          <h3 className="text-2xl font-bold text-blue-900">
            Your Score: {correctCount}/{questions.length}
          </h3>

          <p className="mt-2 text-lg font-semibold text-blue-700">
            {percentage}%
          </p>

          <p className="mt-1 text-sm text-slate-600">
            {correctCount} correct and {questions.length - correctCount} incorrect
          </p>

          <button
            type="button"
            onClick={() => {
              setAnswers({})
              setSubmitted(false)
            }}
            className="mt-4 rounded-lg bg-blue-600 px-5 py-2 font-semibold text-white hover:bg-blue-700"
          >
            Retake Quiz
          </button>
        </div>
      )}
    </div>
  )
}

/* ---------------- MAIN COMPONENT ---------------- */

export default function StudyAssistant() {
  const [file, setFile] = useState(null)
  const [pdfText, setPdfText] = useState('')
  const [documentId, setDocumentId] = useState('')
  const [uploadMessage, setUploadMessage] = useState('')

  const [question, setQuestion] = useState('')
  const [numberOfQuestions, setNumberOfQuestions] = useState(5)

  const [subjectName, setSubjectName] = useState('')
  const [difficulty, setDifficulty] = useState('medium')
  const [topics, setTopics] = useState('')
  const [examDate, setExamDate] = useState('')
  const [dailyHours, setDailyHours] = useState(4)

  const [progressSubject, setProgressSubject] = useState('')
  const [progressTopic, setProgressTopic] = useState('')
  const [studyDuration, setStudyDuration] = useState(30)
  const [completionStatus, setCompletionStatus] = useState('completed')

  const [results, setResults] = useState({})
  const [loading, setLoading] = useState('')
  const [error, setError] = useState('')

  const token = localStorage.getItem('smart_study_companion_token')

  /* ---------------- API HELPER ---------------- */

  const apiRequest = async (endpoint, options = {}) => {
    const headers = {
      ...(options.body instanceof FormData
        ? {}
        : { 'Content-Type': 'application/json' }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    }

    let response

    try {
      response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers,
      })
    } catch {
      throw new Error(
        'Unable to connect to the backend. Please check whether the backend server is running.'
      )
    }

    let data

    try {
      data = await response.json()
    } catch {
      data = {}
    }

    if (!response.ok) {
      throw new Error(getErrorMessage(data))
    }

    return data
  }

  const runFeature = async (featureName, callback) => {
    setLoading(featureName)
    setError('')

    try {
      const data = await callback()

      setResults((previous) => ({
        ...previous,
        [featureName]: data,
      }))
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setLoading('')
    }
  }

  /* ---------------- PDF UPLOAD ---------------- */

  const uploadPDF = async (event) => {
    event.preventDefault()

    if (!file) {
      setError('Please select a PDF file first.')
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    setLoading('upload')
    setError('')
    setUploadMessage('')

    try {
      const data = await apiRequest('/study/upload', {
        method: 'POST',
        body: formData,
      })

      setPdfText(data.extracted_text || '')
      setDocumentId(data.document_id || '')
      setUploadMessage(
        data.message || 'PDF uploaded and indexed successfully.'
      )

      setResults({})
    } catch (err) {
      setError(err.message || 'PDF upload failed.')
    } finally {
      setLoading('')
    }
  }

  /* ---------------- GENERATE NOTES ---------------- */

  const generateNotes = () =>
    runFeature('notes', () =>
      apiRequest('/study/generate-notes', {
        method: 'POST',
        body: JSON.stringify({
          pdf_text: pdfText,
        }),
      })
    )

  /* ---------------- GENERATE QUIZ ---------------- */

  const generateQuiz = () => {
    const count = Number(numberOfQuestions)

    if (
      !Number.isInteger(count) ||
      count < 1 ||
      count > 100
    ) {
      setError('Please enter a whole number between 1 and 100.')
      return
    }

    runFeature('quiz', () =>
      apiRequest('/study/generate-quiz', {
        method: 'POST',
        body: JSON.stringify({
          pdf_text: pdfText,
          number_of_questions: count,
        }),
      })
    )
  }

  /* ---------------- ASK QUESTION ---------------- */

  const askQuestion = (event) => {
    event.preventDefault()

    if (!documentId) {
      setError('Please upload a PDF before asking a question.')
      return
    }

    if (!question.trim()) {
      setError('Please enter your question.')
      return
    }

    runFeature('question', () =>
      apiRequest('/study/ask-question', {
        method: 'POST',
        body: JSON.stringify({
          document_id: documentId,
          question: question.trim(),
        }),
      })
    )
  }

  /* ---------------- GENERATE TIMETABLE ---------------- */

  const generateTimetable = (event) => {
    event.preventDefault()

    if (!examDate) {
      setError('Please select your exam date.')
      return
    }

    let requestBody

    if (documentId) {
      requestBody = {
        document_id: documentId,
        subjects: [],
        exam_date: examDate,
        daily_available_hours: Number(dailyHours),
      }
    } else {
      if (!subjectName.trim()) {
        setError('Please enter a subject name or upload a PDF.')
        return
      }

      const subjectTopics = topics
        .split(',')
        .map((topic) => topic.trim())
        .filter(Boolean)

      if (!subjectTopics.length) {
        setError('Please enter at least one topic.')
        return
      }

      requestBody = {
        subjects: [
          {
            subject_name: subjectName.trim(),
            difficulty,
            topics: subjectTopics,
          },
        ],
        exam_date: examDate,
        daily_available_hours: Number(dailyHours),
      }
    }

    runFeature('timetable', () =>
      apiRequest('/study/generate-timetable', {
        method: 'POST',
        body: JSON.stringify(requestBody),
      })
    )
  }

  /* ---------------- RECORD PROGRESS ---------------- */

  const recordProgress = (event) => {
    event.preventDefault()

    if (!progressSubject.trim() || !progressTopic.trim()) {
      setError('Please enter both subject and topic.')
      return
    }

    runFeature('progressRecord', () =>
      apiRequest('/study/record-progress', {
        method: 'POST',
        body: JSON.stringify({
          subject_name: progressSubject.trim(),
          topic_name: progressTopic.trim(),
          study_duration: Number(studyDuration),
          completion_status: completionStatus,
        }),
      })
    )
  }

  /* ---------------- LOAD PROGRESS ---------------- */

  const loadProgress = () =>
    runFeature('myProgress', () =>
      apiRequest('/study/my-progress', {
        method: 'GET',
      })
    )

  /* ---------------- LOAD ANALYTICS ---------------- */

  const loadAnalytics = () =>
    runFeature('analytics', () =>
      apiRequest('/study/analytics', {
        method: 'GET',
      })
    )

  /* ---------------- SHARED BUTTON ---------------- */

  const buttonClass =
    'rounded-lg bg-blue-600 px-4 py-2.5 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50'

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8">
      <div className="mx-auto max-w-6xl">
        <header className="mb-8">
          <p className="text-sm font-semibold uppercase tracking-wider text-blue-600">
            Smart Study Companion
          </p>

          <h1 className="mt-2 text-3xl font-bold text-slate-900">
            Smart Study Assistant ðŸ“š
          </h1>

          <p className="mt-2 text-slate-600">
            Upload study materials, generate notes and quizzes, ask questions,
            plan your preparation and track your progress.
          </p>
        </header>

        {error && (
          <div className="mb-5 flex items-start justify-between gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            <p>{error}</p>

            <button
              type="button"
              onClick={() => setError('')}
              className="font-bold"
              aria-label="Close error"
            >
              âœ•
            </button>
          </div>
        )}

        {uploadMessage && (
          <div className="mb-5 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-800">
            <p className="font-semibold">âœ“ {uploadMessage}</p>

            {documentId && (
              <p className="mt-1">
                Your PDF is ready. You can now generate notes, quizzes,
                ask questions and create your timetable.
              </p>
            )}
          </div>
        )}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">

          {/* UPLOAD STUDY MATERIALS */}

          <FeatureCard
            icon="ðŸ“„"
            title="Upload Study Materials"
            description="Upload a PDF document to extract and index its content."
          >
            <form onSubmit={uploadPDF}>
              <label
                htmlFor="study-pdf-upload"
                className="flex min-h-36 w-full cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-blue-300 bg-blue-50 p-5 text-center transition hover:border-blue-500 hover:bg-blue-100"
              >
                <span className="text-4xl">ðŸ“„</span>

                {file ? (
                  <>
                    <span className="mt-3 max-w-full break-all font-semibold text-blue-800">
                      {file.name}
                    </span>

                    <span className="mt-1 text-xs text-slate-500">
                      Click to change PDF
                    </span>
                  </>
                ) : (
                  <>
                    <span className="mt-3 font-semibold text-slate-800">
                      Click to upload PDF
                    </span>

                    <span className="mt-1 text-xs text-slate-500">
                      PDF files only
                    </span>
                  </>
                )}

                <input
                  id="study-pdf-upload"
                  type="file"
                  accept=".pdf,application/pdf"
                  className="hidden"
                  onChange={(event) => {
                    const selectedFile =
                      event.target.files?.[0] || null

                    if (!selectedFile) return

                    if (
                      selectedFile.type !== 'application/pdf' &&
                      !selectedFile.name.toLowerCase().endsWith('.pdf')
                    ) {
                      setError('Please select a valid PDF file.')
                      event.target.value = ''
                      return
                    }

                    setError('')
                    setFile(selectedFile)

                    setDocumentId('')
                    setPdfText('')
                    setUploadMessage('')
                    setResults({})
                  }}
                />
              </label>

              <button
                type="submit"
                disabled={!file || Boolean(loading)}
                className={`${buttonClass} mt-3 w-full`}
              >
                {loading === 'upload'
                  ? 'Uploading...'
                  : documentId
                    ? 'Upload Another PDF'
                    : 'Upload PDF'}
              </button>
            </form>
          </FeatureCard>

          {/* GENERATE NOTES */}

          <FeatureCard
            icon="ðŸ“"
            title="Generate Notes"
            description="Create easy-to-understand study notes from your uploaded PDF."
          >
            <button
              type="button"
              onClick={generateNotes}
              disabled={!pdfText || Boolean(loading)}
              className={`${buttonClass} w-full`}
            >
              {loading === 'notes'
                ? 'Generating Notes...'
                : 'Generate Study Notes'}
            </button>

            {results.notes && (
              <div className="mt-4">
                <h3 className="mb-3 font-bold text-slate-800">
                  Generated Study Notes
                </h3>

                <ResultView
                  data={
                    results.notes.notes ??
                    results.notes.content ??
                    results.notes
                  }
                />
              </div>
            )}
          </FeatureCard>

          {/* GENERATE QUIZ */}

          <FeatureCard
            icon="ðŸ§ "
            title="Generate Quiz"
            description="Test your understanding with AI-generated multiple-choice questions."
          >
            <label
              htmlFor="quiz-question-count"
              className="mb-2 block text-sm font-semibold text-slate-700"
            >
              Number of Questions
            </label>

            <input
              id="quiz-question-count"
              type="number"
              min="1"
              max="100"
              step="1"
              value={numberOfQuestions}
              onChange={(event) => {
                setNumberOfQuestions(event.target.value)
                setError('')
              }}
              placeholder="Enter number of questions (1â€“100)"
              className="mb-2 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
            />

            <p className="mb-3 text-xs text-slate-500">
              Enter any whole number from 1 to 100.
            </p>

            <button
              type="button"
              onClick={generateQuiz}
              disabled={!pdfText || Boolean(loading)}
              className={`${buttonClass} w-full`}
            >
              {loading === 'quiz'
                ? 'Generating Quiz...'
                : 'Generate Quiz'}
            </button>

            {results.quiz && (
              <div className="mt-4">
                <QuizResult data={results.quiz} />
              </div>
            )}
          </FeatureCard>

          {/* ASK QUESTIONS */}

          <FeatureCard
            icon="ðŸ’¬"
            title="Ask Questions"
            description="Ask questions about your uploaded study material."
          >
            <form onSubmit={askQuestion}>
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Enter your question about the PDF..."
                rows={3}
                className="w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <button
                type="submit"
                disabled={!documentId || !question.trim() || Boolean(loading)}
                className={`${buttonClass} mt-3 w-full`}
              >
                {loading === 'question'
                  ? 'Finding Answer...'
                  : 'Ask AI Assistant'}
              </button>
            </form>

            {results.question && (
              <div className="mt-4">
                <h3 className="mb-2 font-bold text-slate-800">
                  Answer
                </h3>

                <ResultView data={results.question.answer || results.question} />
              </div>
            )}
          </FeatureCard>

          {/* GENERATE TIMETABLE */}

          <FeatureCard
            icon="ðŸ“…"
            title="Generate Study Timetable"
            description="Create a personalized study schedule based on your exam date and available study hours."
          >
            {documentId ? (
              <div className="mb-4 rounded-xl border border-green-200 bg-green-50 p-4">
                <p className="font-semibold text-green-800">
                  âœ“ Uploaded PDF will be used
                </p>

                <p className="mt-1 break-all text-sm text-green-700">
                  {file?.name || 'Your uploaded study document'}
                </p>

                <p className="mt-2 text-xs text-green-700">
                  No need to enter your subjects or topics again.
                </p>
              </div>
            ) : (
              <>
                <div className="mb-4 rounded-lg bg-blue-50 p-3 text-sm text-blue-800">
                  You can either upload a PDF above or enter your subject
                  and topics manually below.
                </div>

                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Subject Name
                </label>

                <input
                  type="text"
                  value={subjectName}
                  onChange={(event) => setSubjectName(event.target.value)}
                  placeholder="Enter subject name"
                  className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
                />

                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Difficulty Level
                </label>

                <select
                  value={difficulty}
                  onChange={(event) => setDifficulty(event.target.value)}
                  className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
                >
                  <option value="easy">Easy</option>
                  <option value="medium">Medium</option>
                  <option value="hard">Hard</option>
                </select>

                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Topics (separate topics using commas)
                </label>

                <textarea
                  value={topics}
                  onChange={(event) => setTopics(event.target.value)}
                  placeholder="Example: Introduction, Unit 1, Unit 2, Important Concepts"
                  rows={3}
                  className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
                />
              </>
            )}

            <form onSubmit={generateTimetable}>
              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Exam Date
              </label>

              <input
                type="date"
                value={examDate}
                min={new Date().toLocaleDateString('en-CA')}
                onChange={(event) => setExamDate(event.target.value)}
                required
                className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Daily Available Study Hours
              </label>

              <input
                type="number"
                min="0.5"
                max="16"
                step="0.5"
                value={dailyHours}
                onChange={(event) => setDailyHours(event.target.value)}
                required
                className="mb-4 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <button
                type="submit"
                disabled={Boolean(loading)}
                className={`${buttonClass} w-full`}
              >
                {loading === 'timetable'
                  ? 'Creating Timetable...'
                  : 'Generate Study Timetable'}
              </button>
            </form>

            {results.timetable && (
              <div className="mt-5 rounded-xl border border-blue-200 bg-blue-50 p-4">
                <h3 className="mb-3 text-lg font-bold text-blue-900">
                  ðŸ“… Your Personalized Study Timetable
                </h3>

                <div className="rounded-lg bg-white p-4">
                  <MarkdownRenderer
                    content={
                      results.timetable.timetable ??
                      results.timetable
                    }
                  />
                </div>
              </div>
            )}
          </FeatureCard>

          {/* RECORD PROGRESS */}

          <FeatureCard
            icon="ðŸ“Š"
            title="Track Study Progress"
            description="Record your completed topics and study duration."
          >
            <form onSubmit={recordProgress}>
              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Subject Name
              </label>

              <input
                type="text"
                value={progressSubject}
                onChange={(event) =>
                  setProgressSubject(event.target.value)
                }
                placeholder="Enter subject name"
                required
                className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Topic Name
              </label>

              <input
                type="text"
                value={progressTopic}
                onChange={(event) =>
                  setProgressTopic(event.target.value)
                }
                placeholder="Enter topic name"
                required
                className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Study Duration (minutes)
              </label>

              <input
                type="number"
                min="1"
                max="1440"
                value={studyDuration}
                onChange={(event) =>
                  setStudyDuration(event.target.value)
                }
                required
                className="mb-3 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              />

              <label className="mb-2 block text-sm font-semibold text-slate-700">
                Completion Status
              </label>

              <select
                value={completionStatus}
                onChange={(event) =>
                  setCompletionStatus(event.target.value)
                }
                className="mb-4 w-full rounded-lg border border-slate-300 p-3 outline-none focus:border-blue-500"
              >
                <option value="completed">Completed</option>
                <option value="in_progress">In Progress</option>
              </select>

              <button
                type="submit"
                disabled={Boolean(loading)}
                className={`${buttonClass} w-full`}
              >
                {loading === 'progressRecord'
                  ? 'Saving Progress...'
                  : 'Record Progress'}
              </button>
            </form>

            {results.progressRecord && (
              <div className="mt-4 rounded-lg bg-green-50 p-3">
                <p className="font-semibold text-green-800">
                  Progress recorded successfully!
                </p>
                <ResultView data={results.progressRecord} />
              </div>
            )}
          </FeatureCard>

          {/* VIEW PROGRESS */}

          <FeatureCard
            icon="ðŸ“ˆ"
            title="My Study Progress"
            description="View your previously recorded study activities."
          >
            <button
              type="button"
              onClick={loadProgress}
              disabled={Boolean(loading)}
              className={`${buttonClass} w-full`}
            >
              {loading === 'myProgress'
                ? 'Loading Progress...'
                : 'View My Progress'}
            </button>

            {results.myProgress && (
              <div className="mt-4">
                <ResultView data={results.myProgress} />
              </div>
            )}
          </FeatureCard>

          {/* ANALYTICS */}

          <FeatureCard
            icon="ðŸ“‰"
            title="Study Analytics"
            description="View your study statistics and learning performance."
          >
            <button
              type="button"
              onClick={loadAnalytics}
              disabled={Boolean(loading)}
              className={`${buttonClass} w-full`}
            >
              {loading === 'analytics'
                ? 'Loading Analytics...'
                : 'View Study Analytics'}
            </button>

            {results.analytics && (
              <div className="mt-4">
                <ResultView data={results.analytics} />
              </div>
            )}
          </FeatureCard>

        </div>
      </div>
    </div>
  )
}
