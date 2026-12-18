
import { useState } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const features = [
  {
    id: 'pathways',
    title: 'Education Pathways',
    icon: 'ðŸ§­',
    description: 'Explore education options based on your academic background.',
  },
  {
    id: 'courses',
    title: 'Course Recommendations',
    icon: 'ðŸ“š',
    description: 'Discover courses and branches suited to your interests.',
  },
  {
    id: 'eligibility',
    title: 'Eligibility Checker',
    icon: 'âœ…',
    description: 'Understand admission eligibility and entrance requirements.',
  },
  {
    id: 'search',
    title: 'Live College Search',
    icon: 'ðŸ«',
    description: 'Find colleges based on location, course and budget.',
  },
  {
    id: 'fees',
    title: 'Fees & Admissions',
    icon: 'ðŸ’°',
    description: 'Explore available fees and admission information.',
  },
  {
    id: 'assistant',
    title: 'AI College Assistant',
    icon: 'ðŸ¤–',
    description: 'Get personalized guidance about your education.',
  },
]

const inputClass =
  'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100'

const labelClass = 'mb-2 block text-sm font-semibold text-slate-700'

function formatLabel(value) {
  return String(value)
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
}

function hasContent(value) {
  if (value === null || value === undefined || value === '') return false
  if (Array.isArray(value)) return value.length > 0
  if (typeof value === 'object') {
    return Object.values(value).some(hasContent)
  }
  return true
}

function FormField({ label, children }) {
  return (
    <div>
      <label className={labelClass}>{label}</label>
      {children}
    </div>
  )
}

function ResultValue({ value }) {
  if (!hasContent(value)) {
    return <p className="text-sm text-slate-400">Information not available.</p>
  }

  if (typeof value === 'string' && /^https?:\/\//i.test(value)) {
    return (
      <a
        href={value}
        target="_blank"
        rel="noopener noreferrer"
        className="break-all text-sm font-semibold text-indigo-600 hover:text-indigo-800"
      >
        Open source â†—
      </a>
    )
  }

  if (Array.isArray(value)) {
    if (value.every((item) => typeof item !== 'object' || item === null)) {
      return (
        <ul className="list-disc space-y-2 pl-5 text-sm leading-6 text-slate-700">
          {value.map((item, index) => (
            <li key={index}>{String(item)}</li>
          ))}
        </ul>
      )
    }

    return (
      <div className="space-y-3">
        {value.map((item, index) => (
          <div
            key={index}
            className="rounded-xl border border-slate-100 bg-slate-50 p-4"
          >
            <ResultValue value={item} />
          </div>
        ))}
      </div>
    )
  }

  if (typeof value === 'object') {
    return (
      <div className="grid gap-4 sm:grid-cols-2">
        {Object.entries(value)
          .filter(([, item]) => hasContent(item))
          .map(([key, item]) => (
            <div key={key} className="min-w-0">
              <h4 className="mb-1 text-sm font-semibold text-slate-800">
                {formatLabel(key)}
              </h4>
              <ResultValue value={item} />
            </div>
          ))}
      </div>
    )
  }

  return (
    <p className="whitespace-pre-wrap break-words text-sm leading-7 text-slate-700">
      {String(value)}
    </p>
  )
}

function firstAvailable(object, keys) {
  for (const key of keys) {
    if (hasContent(object?.[key])) return object[key]
  }
  return null
}

function TextList({ items }) {
  if (!hasContent(items)) return null

  const values = Array.isArray(items) ? items : [items]

  return (
    <ul className="space-y-2 text-sm leading-6 text-slate-700">
      {values.map((item, index) => (
        <li key={index} className="flex items-start gap-2">
          <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-indigo-500" />
          <span>
            {typeof item === 'object' ? (
              <ResultValue value={item} />
            ) : (
              String(item)
            )}
          </span>
        </li>
      ))}
    </ul>
  )
}

function GuidanceCard({ title, description, sections, index }) {
  const availableSections = sections.filter(([, value]) => hasContent(value))

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-start gap-3">
        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-sm font-bold text-indigo-700">
          {index}
        </span>

        <div className="min-w-0">
          <h4 className="text-base font-bold text-slate-900">{title}</h4>

          {hasContent(description) && (
            <p className="mt-2 text-sm leading-6 text-slate-600">
              {String(description)}
            </p>
          )}
        </div>
      </div>

      {availableSections.length > 0 && (
        <div className="mt-4 space-y-4 border-t border-slate-100 pt-4">
          {availableSections.map(([label, value]) => (
            <div key={label}>
              <h5 className="mb-2 text-xs font-bold uppercase tracking-wide text-slate-500">
                {label}
              </h5>
              <TextList items={value} />
            </div>
          ))}
        </div>
      )}
    </article>
  )
}

function EducationResults({ result, activeFeature }) {
  const pathwaysData = result.pathway_recommendations || {}
  const coursesData = result.course_recommendations || {}
  const eligibilityData = result.eligibility_guidance || {}
  const collegeData = result.college_recommendations || {}

  const pathways =
    firstAvailable(pathwaysData, [
      'available_pathways',
      'pathways',
      'recommended_pathways',
    ]) || []

  const courses =
    firstAvailable(coursesData, [
      'recommended_courses',
      'courses',
      'course_recommendations',
    ]) || []

  const pathwaySteps = firstAvailable(pathwaysData, [
    'recommended_next_steps',
    'next_steps',
  ])

  const courseSteps = firstAvailable(coursesData, [
    'recommended_next_steps',
    'next_steps',
  ])

  const additionalInfo = firstAvailable(pathwaysData, [
    'additional_information_needed',
    'information_needed',
  ])

  const showPathways =
    activeFeature === 'pathways' || activeFeature === 'assistant'

  const showCourses =
    activeFeature === 'courses' || activeFeature === 'assistant'

  const showEligibility =
    activeFeature === 'eligibility' || activeFeature === 'assistant'

  const showCollege = activeFeature === 'assistant'

  const eligibilityGroups = [
    [
      'General Eligibility',
      firstAvailable(eligibilityData, [
        'general_eligibility',
        'general_requirements',
      ]),
    ],
    [
      'Subject Requirements',
      firstAvailable(eligibilityData, [
        'subject_requirements',
        'required_subjects',
      ]),
    ],
    [
      'Entrance Examinations',
      firstAvailable(eligibilityData, [
        'entrance_examinations',
        'entrance_exams',
      ]),
    ],
    [
      'Admission Pathways',
      firstAvailable(eligibilityData, [
        'admission_pathways',
        'admission_routes',
      ]),
    ],
    [
      'Documents Required',
      firstAvailable(eligibilityData, [
        'documents_required',
        'required_documents',
      ]),
    ],
    [
      'Verification Required',
      firstAvailable(eligibilityData, [
        'verification_required',
        'important_notes',
      ]),
    ],
  ].filter(([, value]) => hasContent(value))

  const hasAnySelectedResult =
    (showPathways && hasContent(pathwaysData)) ||
    (showCourses && hasContent(coursesData)) ||
    (showEligibility && hasContent(eligibilityData)) ||
    (showCollege && hasContent(collegeData))

  return (
    <section className="mt-10 space-y-5">
      <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5">
        <div className="flex items-center gap-3">
          <span className="flex h-11 w-11 items-center justify-center rounded-full bg-emerald-100 text-xl">
            âœ“
          </span>

          <div>
            <h2 className="text-xl font-bold text-emerald-900">
              {activeFeature === 'assistant'
                ? 'Your Education Guidance Is Ready'
                : `${
                    features.find((item) => item.id === activeFeature)?.title ||
                    'Education Guidance'
                  } Is Ready`}
            </h2>

            <p className="mt-1 text-sm text-emerald-700">
              Showing the information relevant to your selected service.
            </p>
          </div>
        </div>
      </div>

      {showPathways && hasContent(pathwaysData) && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-7">
          <div className="mb-5 flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-xl">
              ðŸ§­
            </span>

            <div>
              <h3 className="text-lg font-bold text-slate-900">
                Education Pathways
              </h3>
              <p className="text-sm text-slate-500">
                Options based on your current education and stream.
              </p>
            </div>
          </div>

          {pathways.length > 0 ? (
            <div className="grid gap-4 lg:grid-cols-2">
              {pathways.map((item, index) => (
                <GuidanceCard
                  key={index}
                  index={index + 1}
                  title={
                    firstAvailable(item, ['pathway', 'name', 'title']) ||
                    `Pathway ${index + 1}`
                  }
                  description={firstAvailable(item, [
                    'description',
                    'overview',
                  ])}
                  sections={[
                    [
                      'Suitable Courses',
                      firstAvailable(item, ['suitable_courses', 'courses']),
                    ],
                    [
                      'Future Opportunities',
                      firstAvailable(item, [
                        'future_opportunities',
                        'career_opportunities',
                      ]),
                    ],
                    [
                      'Eligibility Notes',
                      firstAvailable(item, [
                        'eligibility_notes',
                        'eligibility',
                      ]),
                    ],
                  ]}
                />
              ))}
            </div>
          ) : (
            <ResultValue value={pathwaysData} />
          )}

          {hasContent(pathwaySteps) && (
            <div className="mt-5 rounded-xl bg-indigo-50 p-4">
              <h4 className="mb-2 text-sm font-bold text-indigo-900">
                Recommended Next Steps
              </h4>
              <TextList items={pathwaySteps} />
            </div>
          )}

          {hasContent(additionalInfo) && (
            <div className="mt-4">
              <h4 className="mb-2 text-sm font-bold text-slate-800">
                Additional Information Needed
              </h4>
              <TextList items={additionalInfo} />
            </div>
          )}
        </section>
      )}

      {showCourses && hasContent(coursesData) && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-7">
          <div className="mb-5 flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-xl">
              ðŸ“š
            </span>

            <div>
              <h3 className="text-lg font-bold text-slate-900">
                Course Recommendations
              </h3>
              <p className="text-sm text-slate-500">
                Courses matched to your academic background.
              </p>
            </div>
          </div>

          {courses.length > 0 ? (
            <div className="grid gap-4 lg:grid-cols-2">
              {courses.map((item, index) => (
                <GuidanceCard
                  key={index}
                  index={index + 1}
                  title={
                    firstAvailable(item, [
                      'course_name',
                      'course',
                      'name',
                      'title',
                    ]) || `Course ${index + 1}`
                  }
                  description={firstAvailable(item, [
                    'description',
                    'overview',
                  ])}
                  sections={[
                    [
                      'Course Level',
                      firstAvailable(item, ['course_level', 'level']),
                    ],
                    [
                      'Why This Course May Suit You',
                      firstAvailable(item, [
                        'why_suitable',
                        'suitability',
                        'reason',
                      ]),
                    ],
                    [
                      'Important Subjects',
                      firstAvailable(item, [
                        'important_subjects',
                        'subjects',
                      ]),
                    ],
                    [
                      'Career Opportunities',
                      firstAvailable(item, [
                        'career_opportunities',
                        'career_paths',
                      ]),
                    ],
                    [
                      'Eligibility Notes',
                      firstAvailable(item, [
                        'eligibility_notes',
                        'eligibility',
                      ]),
                    ],
                  ]}
                />
              ))}
            </div>
          ) : (
            <ResultValue value={coursesData} />
          )}

          {hasContent(courseSteps) && (
            <div className="mt-5 rounded-xl bg-indigo-50 p-4">
              <h4 className="mb-2 text-sm font-bold text-indigo-900">
                Recommended Next Steps
              </h4>
              <TextList items={courseSteps} />
            </div>
          )}
        </section>
      )}

      {showEligibility && hasContent(eligibilityData) && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-7">
          <div className="mb-5 flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-xl">
              âœ…
            </span>

            <div>
              <h3 className="text-lg font-bold text-slate-900">
                Eligibility Guidance
              </h3>
              <p className="text-sm text-slate-500">
                Key admission requirements and checks.
              </p>
            </div>
          </div>

          {hasContent(eligibilityData.target_course) && (
            <p className="mb-4 rounded-xl bg-indigo-50 px-4 py-3 text-sm font-semibold text-indigo-900">
              Target course: {eligibilityData.target_course}
            </p>
          )}

          {eligibilityGroups.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2">
              {eligibilityGroups.map(([title, value]) => (
                <div
                  key={title}
                  className="rounded-xl border border-slate-100 p-4"
                >
                  <h4 className="mb-3 text-sm font-bold text-slate-900">
                    {title}
                  </h4>
                  <TextList items={value} />
                </div>
              ))}
            </div>
          ) : (
            <ResultValue value={eligibilityData} />
          )}

          {hasContent(eligibilityData.eligibility_summary) && (
            <div className="mt-5 rounded-xl bg-slate-50 p-4">
              <h4 className="mb-2 text-sm font-bold text-slate-800">
                Eligibility Summary
              </h4>
              <p className="text-sm leading-7 text-slate-700">
                {eligibilityData.eligibility_summary}
              </p>
            </div>
          )}
        </section>
      )}

      {showCollege && hasContent(collegeData) && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-7">
          <div className="mb-4 flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-xl">
              ðŸ«
            </span>
            <h3 className="text-lg font-bold text-slate-900">
              College Recommendations
            </h3>
          </div>

          <ResultValue value={collegeData} />
        </section>
      )}

      {!hasAnySelectedResult && (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-600">
          No detailed information was returned for this service. Please try
          again with more academic details.
        </div>
      )}
    </section>
  )
}

function CollegeEnquiry() {
  const [activeFeature, setActiveFeature] = useState('pathways')

  const [educationLevel, setEducationLevel] = useState('Intermediate')
  const [stream, setStream] = useState('MPC')
  const [academicScore, setAcademicScore] = useState('')
  const [preferredCourse, setPreferredCourse] = useState('')
  const [preferredLocation, setPreferredLocation] = useState('')
  const [budget, setBudget] = useState('')

  const [category, setCategory] = useState('Engineering')
  const [course, setCourse] = useState('B.Tech')
  const [branch, setBranch] = useState('')
  const [state, setState] = useState('Telangana')
  const [district, setDistrict] = useState('')
  const [collegeType, setCollegeType] = useState('')
  const [entranceExam, setEntranceExam] = useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [resultType, setResultType] = useState('')

  const selectedFeature = features.find(
    (feature) => feature.id === activeFeature
  )

  const clearResult = () => {
    setError('')
    setResult(null)
    setResultType('')
  }

  const handleEducationSubmit = async (event) => {
    event.preventDefault()
    clearResult()

    if (!educationLevel.trim()) {
      setError('Please select your current education level.')
      return
    }

    const token = localStorage.getItem('smart_study_companion_token')

    if (!token) {
      setError('Your login session was not found. Please log in again.')
      return
    }

    const payload = {
      education_level: educationLevel,
      stream: stream.trim() || null,
      academic_score: academicScore.trim() || null,
      preferred_course: preferredCourse.trim() || null,
      preferred_location: preferredLocation.trim() || null,
      budget: budget.trim() || null,
    }

    try {
      setLoading(true)

      const response = await fetch(`${API_URL}/education/agent`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Education guidance could not be generated.'
        )
      }

      setResult(data)
      setResultType('education')
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  const handleCollegeSearch = async (event) => {
    event.preventDefault()
    clearResult()

    if (
      !category.trim() &&
      !course.trim() &&
      !branch.trim() &&
      !state.trim() &&
      !district.trim() &&
      !collegeType.trim() &&
      !budget.trim() &&
      !entranceExam.trim()
    ) {
      setError('Please enter at least one college search preference.')
      return
    }

    const token = localStorage.getItem('smart_study_companion_token')

    if (!token) {
      setError('Your login session was not found. Please log in again.')
      return
    }

    const payload = {
      category: category.trim() || null,
      course: course.trim() || null,
      branch: branch.trim() || null,
      state: state.trim() || null,
      district: district.trim() || null,
      college_type: collegeType.trim() || null,
      budget: budget.trim() || null,
      entrance_exam: entranceExam.trim() || null,
    }

    try {
      setLoading(true)

      const response = await fetch(
        `${API_URL}/education/college-search`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(payload),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'College search failed.'
        )
      }

      setResult(data)
      setResultType('college')
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  const selectFeature = (featureId) => {
    setActiveFeature(featureId)
    clearResult()
  }

  const isEducationFeature = [
    'pathways',
    'courses',
    'eligibility',
    'assistant',
  ].includes(activeFeature)

  const isSearchFeature = activeFeature === 'search'
  const isFeesFeature = activeFeature === 'fees'

  const collegeSections = [
    ['courses_overview', 'Courses Offered'],
    ['popular_courses', 'Popular Courses and Branches'],
    ['course_links', 'Course Information Links'],
    ['admission_information', 'Admission Information'],
    ['placement_information', 'Placement Information'],
    ['placement_statistics', 'Placement Statistics'],
    ['overview', 'College Overview'],
    ['facilities', 'Campus Facilities'],
    ['contact_information', 'Contact Information'],
  ]

  const collegeFacts = (college) =>
    [
      [
        'Courses & Branches',
        college.popular_courses ||
          college.courses_overview ||
          college.courses ||
          college.branches,
      ],
      ['Location', college.location || college.city || college.address],
      [
        'Fees',
        college.fees || college.fee_structure || college.fee_details,
      ],
      [
        'Entrance Exams',
        college.entrance_exams || college.entrance_exam,
      ],
      ['College Type', college.college_type],
      [
        'College State Rank',
        college.state_rank_label ||
          (college.state_rank ? `Telangana Rank #${college.state_rank}` : 'Not ranked'),
      ],
    ].filter(([, value]) => hasContent(value))

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-6 md:px-8 md:py-10">
      <div className="mx-auto max-w-7xl">
        {/* Page heading */}
        <header className="mb-8">
          <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-indigo-100 bg-indigo-50 px-3 py-1.5 text-xs font-bold text-indigo-700">
            <span>ðŸŽ“</span>
            <span>YOUR EDUCATION JOURNEY STARTS HERE</span>
          </div>

          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 md:text-4xl">
            College Enquiry
          </h1>

          <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-500 md:text-base">
            Discover the right educational pathway, explore courses,
            understand admission requirements and find colleges that match
            your goals.
          </p>
        </header>

        {/* Hero section */}
        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-indigo-600 to-teal-600 p-7 text-white shadow-lg md:p-10">
          <div className="relative z-10 max-w-2xl">
            <p className="text-sm font-semibold tracking-wide text-indigo-100">
              PLAN YOUR FUTURE WITH CONFIDENCE
            </p>

            <h2 className="mt-3 text-2xl font-extrabold leading-tight md:text-3xl">
              Discover the path that takes you forward.
            </h2>

            <p className="mt-4 text-sm leading-7 text-indigo-100 md:text-base">
              Get personalized education guidance, explore suitable courses,
              check eligibility and discover colleges using live web search.
            </p>
          </div>

          <div className="pointer-events-none absolute -right-10 -top-16 h-64 w-64 rounded-full border-[35px] border-white/10" />
          <div className="pointer-events-none absolute -bottom-28 right-32 h-64 w-64 rounded-full bg-white/5" />
        </section>

        {/* Feature selection */}
        <section className="mt-10">
          <div className="mb-5">
            <h2 className="text-xl font-bold text-slate-900">
              Explore Education Services
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Select a service to get started.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {features.map((feature) => {
              const isActive = activeFeature === feature.id

              return (
                <button
                  key={feature.id}
                  type="button"
                  onClick={() => selectFeature(feature.id)}
                  className={`group rounded-2xl border p-5 text-left transition duration-200 hover:-translate-y-1 hover:shadow-lg ${
                    isActive
                      ? 'border-indigo-400 bg-indigo-50 shadow-md ring-2 ring-indigo-100'
                      : 'border-slate-200 bg-white shadow-sm hover:border-indigo-200'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <span className="flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-100 text-2xl">
                      {feature.icon}
                    </span>

                    <span
                      className={`rounded-full px-3 py-1 text-xs font-semibold ${
                        isActive
                          ? 'bg-indigo-600 text-white'
                          : 'bg-slate-100 text-slate-500'
                      }`}
                    >
                      {isActive ? 'Selected' : 'Explore'}
                    </span>
                  </div>

                  <h3 className="mt-4 text-lg font-bold text-slate-900">
                    {feature.title}
                  </h3>

                  <p className="mt-2 text-sm leading-6 text-slate-500">
                    {feature.description}
                  </p>

                  <p className="mt-4 text-sm font-bold text-indigo-700 transition group-hover:text-indigo-900">
                    Open service â†’
                  </p>
                </button>
              )
            })}
          </div>
        </section>

        {/* Forms */}
        <section className="mt-10 rounded-3xl border border-slate-200 bg-white p-5 shadow-sm md:p-8">
          <div className="mb-7 flex items-start gap-4 border-b border-slate-100 pb-6">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-indigo-50 text-2xl">
              {selectedFeature?.icon}
            </div>

            <div>
              <h2 className="text-xl font-bold text-slate-900 md:text-2xl">
                {selectedFeature?.title}
              </h2>
              <p className="mt-1 text-sm leading-6 text-slate-500">
                {selectedFeature?.description}
              </p>
            </div>
          </div>

          {isEducationFeature && (
            <form onSubmit={handleEducationSubmit} className="space-y-6">
              {activeFeature === 'assistant' && (
                <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm leading-6 text-blue-800">
                  Enter your academic details to receive personalized AI
                  education guidance. Conversational questions are not
                  supported by the current backend yet.
                </div>
              )}

              <div className="grid gap-5 md:grid-cols-2">
                <FormField label="Current Education Level *">
                  <select
                    value={educationLevel}
                    onChange={(event) => setEducationLevel(event.target.value)}
                    required
                    className={inputClass}
                  >
                    <option value="10th">10th</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Diploma">Diploma</option>
                    <option value="Degree">Degree</option>
                    <option value="B.Tech">B.Tech</option>
                    <option value="Postgraduate">Postgraduate</option>
                  </select>
                </FormField>

                <FormField label="Stream">
                  <input
                    value={stream}
                    onChange={(event) => setStream(event.target.value)}
                    placeholder="Example: MPC, BiPC, CSE"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Academic Score">
                  <input
                    value={academicScore}
                    onChange={(event) => setAcademicScore(event.target.value)}
                    placeholder="Example: 85% or 9.0 CGPA"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Preferred Course">
                  <input
                    value={preferredCourse}
                    onChange={(event) => setPreferredCourse(event.target.value)}
                    placeholder="Example: B.Tech Computer Science"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Preferred Location">
                  <input
                    value={preferredLocation}
                    onChange={(event) => setPreferredLocation(event.target.value)}
                    placeholder="Example: Hyderabad, Telangana"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Annual Budget">
                  <input
                    value={budget}
                    onChange={(event) => setBudget(event.target.value)}
                    placeholder="Example: Below â‚¹1 lakh per year"
                    className={inputClass}
                  />
                </FormField>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-7 py-3.5 text-sm font-bold text-white shadow-md transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? 'Generating Guidance...' : 'Get AI Guidance'}
                {!loading && <span>â†’</span>}
              </button>
            </form>
          )}

          {(isSearchFeature || isFeesFeature) && (
            <form onSubmit={handleCollegeSearch} className="space-y-6">
              {isFeesFeature && (
                <div className="rounded-xl border border-amber-100 bg-amber-50 p-4 text-sm leading-6 text-amber-800">
                  Search for colleges to view available course, fee and
                  admission information. Details may not be available for
                  every college.
                </div>
              )}

              <div className="grid gap-5 md:grid-cols-2">
                <FormField label="Category">
                  <input
                    value={category}
                    onChange={(event) => setCategory(event.target.value)}
                    placeholder="Example: Engineering"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Course">
                  <input
                    value={course}
                    onChange={(event) => setCourse(event.target.value)}
                    placeholder="Example: B.Tech"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Branch">
                  <input
                    value={branch}
                    onChange={(event) => setBranch(event.target.value)}
                    placeholder="Example: Computer Science"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="State">
                  <input
                    value={state}
                    onChange={(event) => setState(event.target.value)}
                    placeholder="Example: Telangana"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="District">
                  <input
                    value={district}
                    onChange={(event) => setDistrict(event.target.value)}
                    placeholder="Example: Hyderabad"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="College Type">
                  <select
                    value={collegeType}
                    onChange={(event) => setCollegeType(event.target.value)}
                    className={inputClass}
                  >
                    <option value="">Any type</option>
                    <option value="Government">Government</option>
                    <option value="Private">Private</option>
                    <option value="Deemed University">Deemed University</option>
                    <option value="Autonomous">Autonomous</option>
                  </select>
                </FormField>

                <FormField label="Budget">
                  <input
                    value={budget}
                    onChange={(event) => setBudget(event.target.value)}
                    placeholder="Example: Below â‚¹1 lakh per year"
                    className={inputClass}
                  />
                </FormField>

                <FormField label="Entrance Exam">
                  <input
                    value={entranceExam}
                    onChange={(event) => setEntranceExam(event.target.value)}
                    placeholder="Example: EAMCET, JEE Main"
                    className={inputClass}
                  />
                </FormField>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-7 py-3.5 text-sm font-bold text-white shadow-md transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading
                  ? 'Searching Colleges...'
                  : isFeesFeature
                    ? 'Find Fees & Admission Information'
                    : 'Search Colleges'}
                {!loading && <span>â†’</span>}
              </button>
            </form>
          )}

          {error && (
            <div className="mt-6 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              <span className="text-lg">âš ï¸</span>
              <p className="leading-6">{error}</p>
            </div>
          )}
        </section>

        {/* Loading state */}
        {loading && (
          <div className="mt-8 rounded-2xl border border-indigo-100 bg-white p-8 text-center shadow-sm">
            <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-indigo-100 border-t-indigo-600" />

            <p className="mt-4 font-semibold text-slate-800">
              {resultType === 'college'
                ? 'Finding college information...'
                : isSearchFeature || isFeesFeature
                  ? 'Searching for colleges...'
                  : 'Preparing your education guidance...'}
            </p>

            <p className="mt-1 text-sm text-slate-500">
              Please wait while we process your request.
            </p>
          </div>
        )}

        {/* Education results: only render the selected service's section */}
        {result && resultType === 'education' && (
          <EducationResults result={result} activeFeature={activeFeature} />
        )}

        {/* College search results */}
        {result && resultType === 'college' && (
          <section className="mt-10 space-y-5">
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5">
              <h2 className="text-xl font-bold text-emerald-900">
                College Search Completed
              </h2>

              <p className="mt-1 text-sm text-emerald-700">
                {result.total_results ?? result.colleges?.length ?? 0} search
                results found for your preferences.
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Your Search
              </p>

              <p className="mt-2 text-sm leading-6 text-slate-700">
                {result.search_query || 'College search'}
              </p>

              <p className="mt-2 text-xs text-slate-400">
                Source: {result.search_provider || 'Live web search'}
              </p>

              <p className="mt-2 text-xs leading-5 text-slate-500">
                College state ranks are displayed when an individual rank is
                available from the ranking source. No category closing ranks are
                displayed. Colleges without an available state rank are marked
                as not ranked.
              </p>
            </div>

            {Array.isArray(result.colleges) &&
              result.colleges.map((college, index) => {
                const facts = collegeFacts(college)

                const isDirectoryResult =
                  college.source_type === 'web_search_result'

                const description =
                  college.description || college.overview

                return (
                  <article
                    key={
                      college.college_profile_url ||
                      college.website_url ||
                      index
                    }
                    className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:shadow-md"
                  >
                    <div className="p-5 md:p-7">
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0 flex-1">
                          <p className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                            {isDirectoryResult
                              ? 'Web Search Result'
                              : `College Result ${index + 1}`}
                          </p>

                          <h3 className="mt-2 text-lg font-bold leading-7 text-slate-900 md:text-xl">
                            {college.college_name ||
                              college.title ||
                              `Search Result ${index + 1}`}
                          </h3>

                          {college.source_domain && (
                            <p className="mt-1 text-sm text-slate-500">
                              {college.source_domain}
                            </p>
                          )}
                        </div>

                        <span className="shrink-0 rounded-full bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-700">
                          Not independently verified
                        </span>
                      </div>

                      {description && (
                        <div className="mt-4 rounded-xl bg-slate-50 p-4">
                          <p className="text-sm leading-7 text-slate-600">
                            {String(description)
                              .replace(/\s+/g, ' ')
                              .slice(0, 420)}
                            {String(description).length > 420 ? '...' : ''}
                          </p>
                        </div>
                      )}

                      {facts.length > 0 && (
                        <div className="mt-5 grid gap-3 sm:grid-cols-2">
                          {facts.map(([label, value]) => (
                            <div
                              key={label}
                              className="rounded-xl border border-slate-100 bg-slate-50 p-4"
                            >
                              <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                                {label}
                              </p>

                              <div className="mt-1 text-sm font-medium text-slate-800">
                                <ResultValue value={value} />
                              </div>
                            </div>
                          ))}
                        </div>
                      )}

                      {college.information_source && (
                        <p className="mt-4 text-xs text-slate-500">
                          Information source: {college.information_source}
                        </p>
                      )}

                      {/* Detailed information is hidden until requested */}
                      {collegeSections.some(([key]) =>
                        hasContent(college[key])
                      ) && (
                        <div className="mt-5 border-t border-slate-100 pt-4">
                          <details className="group">
                            <summary className="flex cursor-pointer list-none items-center justify-between gap-3 rounded-xl bg-indigo-50 px-4 py-3 text-sm font-semibold text-indigo-800 transition hover:bg-indigo-100">
                              <span>View Detailed College Information</span>
                              <span className="transition group-open:rotate-180">
                                â†“
                              </span>
                            </summary>

                            <div className="mt-4 space-y-5">
                              {collegeSections.map(([key, title]) =>
                                hasContent(college[key]) ? (
                                  <div
                                    key={key}
                                    className="rounded-xl border border-slate-100 p-4"
                                  >
                                    <h4 className="mb-3 font-semibold text-slate-900">
                                      {title}
                                    </h4>

                                    <ResultValue value={college[key]} />
                                  </div>
                                ) : null
                              )}
                            </div>
                          </details>
                        </div>
                      )}

                      <div className="mt-5 flex flex-wrap gap-3 border-t border-slate-100 pt-5">
                        {college.college_profile_url && (
                          <a
                            href={college.college_profile_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700"
                          >
                            View College Profile â†—
                          </a>
                        )}

                        {college.official_website && (
                          <a
                            href={college.official_website}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="rounded-lg border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
                          >
                            Official Website â†—
                          </a>
                        )}

                        {college.website_url && (
                          <a
                            href={college.website_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="rounded-lg border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
                          >
                            Visit Source â†—
                          </a>
                        )}
                      </div>
                    </div>
                  </article>
                )
              })}

            {(!result.colleges || result.colleges.length === 0) && (
              <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center shadow-sm">
                <div className="text-4xl">ðŸ«</div>

                <h3 className="mt-4 text-lg font-bold text-slate-900">
                  No colleges found
                </h3>

                <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-500">
                  No results were found for these preferences. Try changing
                  your location, course or other search filters.
                </p>
              </div>
            )}
          </section>
        )}
      </div>
    </main>
  )
}

export default CollegeEnquiry
