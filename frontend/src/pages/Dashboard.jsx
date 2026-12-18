
import { Link } from 'react-router-dom'

function Dashboard() {
  const modules = [
    {
      number: '01',
      title: 'Smart Study Assistant',
      description:
        'Upload study materials, generate notes and quizzes, and get AI-powered answers.',
      icon: '📚',
      color: 'bg-blue-100',
      textColor: 'text-blue-700',
      path: '/study',
    },
    {
      number: '02',
      title: 'Resume Analyzer & Career Guide',
      description:
        'Analyze your resume, discover career opportunities, and identify skill gaps.',
      icon: '💼',
      color: 'bg-purple-100',
      textColor: 'text-purple-700',
      path: '/career',
    },
    {
      number: '03',
      title: 'College Enquiry Agent',
      description:
        'Explore educational pathways, find colleges, and discover courses across India.',
      icon: '🎓',
      color: 'bg-emerald-100',
      textColor: 'text-emerald-700',
      path: '/college',
    },
  ]

  return (
    <main className="min-w-0 flex-1 p-5 md:p-10">

      <header className="mb-10">
        <p className="text-sm font-medium text-blue-600">
          YOUR PERSONAL AI LEARNING PLATFORM
        </p>

        <h2 className="mt-2 text-3xl font-bold text-slate-900">
          Welcome to Smart Study Companion!
        </h2>

        <p className="mt-2 text-slate-500">
          Everything you need to learn, grow and achieve more.
        </p>
      </header>

      <section className="mb-10 rounded-2xl bg-gradient-to-r from-blue-700 to-indigo-600 p-8 text-white shadow-lg">
        <p className="text-sm font-medium text-blue-100">
          LEARN SMARTER WITH AI
        </p>

        <h3 className="mt-3 text-3xl font-bold">
          Learn Smarter, Grow Faster,
          <br className="hidden sm:block" /> Achieve More.
        </h3>

        <p className="mt-4 max-w-2xl text-blue-100">
          Your all-in-one AI companion for academic learning,
          career development and educational guidance.
        </p>

        <Link
          to="/study"
          className="mt-6 inline-block rounded-lg bg-white px-6 py-3 font-semibold text-blue-700 hover:bg-blue-50"
        >
          Get Started →
        </Link>
      </section>

      <section>
        <h3 className="text-2xl font-bold text-slate-900">
          Explore Your Modules
        </h3>

        <p className="mt-2 mb-6 text-slate-500">
          Choose an AI-powered assistant to get started.
        </p>

        <div className="grid gap-6 lg:grid-cols-2 xl:grid-cols-3">
          {modules.map((module) => (
            <article
              key={module.number}
              className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg"
            >
              <div className="mb-5 flex items-center justify-between">
                <div className={`flex h-14 w-14 items-center justify-center rounded-xl text-3xl ${module.color}`}>
                  {module.icon}
                </div>

                <span className="text-sm font-semibold text-slate-400">
                  {module.number}
                </span>
              </div>

              <h4 className="text-xl font-bold text-slate-900">
                {module.title}
              </h4>

              <p className="mt-3 min-h-20 leading-7 text-slate-500">
                {module.description}
              </p>

              <Link
                to={module.path}
                className={`mt-5 inline-block font-semibold ${module.textColor}`}
              >
                Open Module →
              </Link>
            </article>
          ))}
        </div>
      </section>

      <footer className="mt-12 border-t border-slate-200 py-6 text-center text-sm text-slate-400">
        © 2026 Smart Study Companion. All rights reserved.
      </footer>

    </main>
  )
}

export default Dashboard
