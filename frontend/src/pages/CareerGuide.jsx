
import { useState } from 'react'

function formatLabel(value) {
  return value
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
}

function ResultValue({ value }) {
  if (value === null || value === undefined || value === '') {
    return <p className="text-slate-500">Not provided</p>
  }

  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <p className="text-slate-500">No information available.</p>
    }

    if (value.every((item) => typeof item !== 'object' || item === null)) {
      return (
        <ul className="list-disc space-y-2 pl-6 text-slate-700">
          {value.map((item, index) => (
            <li key={index}>{String(item)}</li>
          ))}
        </ul>
      )
    }

    return (
      <div className="space-y-4">
        {value.map((item, index) => (
          <div key={index} className="rounded-lg border bg-white p-4">
            <ResultValue value={item} />
          </div>
        ))}
      </div>
    )
  }

  if (typeof value === 'object') {
    return (
      <div className="space-y-4">
        {Object.entries(value).map(([key, item]) => (
          <div key={key}>
            <h4 className="mb-2 font-semibold text-slate-800">
              {formatLabel(key)}
            </h4>
            <ResultValue value={item} />
          </div>
        ))}
      </div>
    )
  }

  return <p className="whitespace-pre-wrap text-slate-700">{String(value)}</p>
}

function CareerGuide() {
  const [resume, setResume] = useState(null)
  const [careerGoal, setCareerGoal] = useState('Software Developer')
  const [targetRole, setTargetRole] = useState('Python Developer')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()

    setError('')
    setResult(null)

    if (!resume) {
      setError('Please select your resume in PDF format.')
      return
    }

    if (resume.type !== 'application/pdf') {
      setError('Only PDF files are supported.')
      return
    }

    const token = localStorage.getItem('smart_study_companion_token')

    if (!token) {
      setError('Your login session was not found. Please log in again.')
      return
    }

    const formData = new FormData()
    formData.append('resume', resume)
    formData.append('career_goal', careerGoal)
    formData.append('target_role', targetRole)

    try {
      setLoading(true)

      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'}/career/agent`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Resume analysis failed.')
      }

      setResult(data)
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  const resultSections = [
    { key: 'resume_analysis', title: 'ðŸ” Resume Analysis' },
    { key: 'career_recommendations', title: 'ðŸŽ¯ Career Recommendations' },
    { key: 'skill_gap_analysis', title: 'ðŸ“Š Skill Gap Analysis' },
    { key: 'learning_roadmap', title: 'ðŸ›£ï¸ Learning Roadmap' },
  ]

  return (
    <main className="min-h-screen bg-slate-50 p-6 md:p-10">
      <div className="mb-8">
        <p className="text-sm font-semibold text-purple-600">
          SMART STUDY COMPANION / CAREER MODULE
        </p>

        <h1 className="mt-3 text-3xl font-bold text-slate-900">
          Resume Analyzer & Career Guide ðŸ’¼
        </h1>

        <p className="mt-3 text-slate-500">
          Discover your strengths, improve your resume and plan your career.
        </p>
      </div>

      <section className="rounded-2xl bg-gradient-to-r from-purple-700 to-indigo-600 p-8 text-white">
        <h2 className="text-2xl font-bold">
          Build Your Future Career with AI
        </h2>

        <p className="mt-3 max-w-2xl text-purple-100">
          Analyze your resume, discover suitable job roles, identify
          skill gaps and receive a personalized learning roadmap.
        </p>
      </section>

      <form onSubmit={handleSubmit}>
        <section className="mt-8 rounded-2xl border bg-white p-6 shadow-sm">
          <h2 className="text-xl font-bold text-slate-900">
            ðŸ“„ Upload Your Resume
          </h2>

          <p className="mt-2 text-slate-500">
            Select your resume in PDF format for AI-powered analysis.
          </p>

          <label
            htmlFor="resume-upload"
            className="mt-5 inline-flex cursor-pointer items-center rounded-lg bg-purple-700 px-6 py-3 font-semibold text-white transition hover:bg-purple-800"
          >
            Choose Resume PDF
          </label>

          <input
            id="resume-upload"
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => {
              setResume(e.target.files?.[0] || null)
              setError('')
              setResult(null)
            }}
            className="sr-only"
          />

          {resume && (
            <p className="mt-3 text-sm text-green-700">
              <span className="font-semibold">Selected:</span> {resume.name}
            </p>
          )}

          <div className="mt-6 grid gap-5 md:grid-cols-2">
            <div>
              <label className="mb-2 block font-semibold text-slate-700">
                Career Goal
              </label>

              <input
                type="text"
                value={careerGoal}
                onChange={(e) => setCareerGoal(e.target.value)}
                required
                className="w-full rounded-lg border border-slate-300 p-3 text-slate-800"
                placeholder="Example: Software Developer"
              />
            </div>

            <div>
              <label className="mb-2 block font-semibold text-slate-700">
                Target Job Role
              </label>

              <input
                type="text"
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                required
                className="w-full rounded-lg border border-slate-300 p-3 text-slate-800"
                placeholder="Example: Python Developer"
              />
            </div>
          </div>

          {error && (
            <p className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="mt-6 rounded-lg bg-indigo-700 px-6 py-3 font-semibold text-white transition hover:bg-indigo-800 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? 'Analyzing Resume...' : 'Analyze My Resume'}
          </button>
        </section>
      </form>

      {result && (
        <section className="mt-10">
          <div className="mb-6 rounded-xl border border-green-200 bg-green-50 p-5">
            <h2 className="text-2xl font-bold text-green-800">
              Resume Analysis Completed! ðŸŽ‰
            </h2>
            <p className="mt-2 text-green-700">
              Your AI Career Agent has analyzed your resume. Explore your
              results below.
            </p>
          </div>

          <div className="space-y-6">
            {resultSections.map((section) => (
              result[section.key] !== undefined && (
                <div
                  key={section.key}
                  className="rounded-2xl border bg-white p-6 shadow-sm"
                >
                  <h3 className="mb-5 text-xl font-bold text-purple-800">
                    {section.title}
                  </h3>

                  <ResultValue value={result[section.key]} />
                </div>
              )
            ))}
          </div>
        </section>
      )}
    </main>
  )
}

export default CareerGuide
