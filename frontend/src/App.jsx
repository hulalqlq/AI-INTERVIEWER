import { useState, useEffect } from "react";
import {
  BrainCircuit,
  Sparkles,
  Target,
  MessageSquare,
  ArrowRight,
  CheckCircle2,
  User,
  Briefcase,
  GraduationCap,
  Clock,
  Send,
  Loader2,
  Trophy,
  AlertCircle,
  Zap,
  ShieldCheck,
  Bot,
  BarChart3,
} from "lucide-react";

import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [screen, setScreen] = useState("home");

  const [candidate, setCandidate] = useState({
    name: "",
    role: "",
    experience: "",
    education: "",
  });

  const [sessionId, setSessionId] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [questionNumber, setQuestionNumber] = useState(1);

  // --------------------------------------------------
  // HANDLE FORM
  // --------------------------------------------------

  const handleChange = (e) => {
    setCandidate({
      ...candidate,
      [e.target.name]: e.target.value,
    });
  };

  // --------------------------------------------------
  // START SETUP
  // --------------------------------------------------

  const startSetup = () => {
    setScreen("setup");
    setError("");
  };

  // --------------------------------------------------
  // START INTERVIEW
  // --------------------------------------------------

  const startInterview = async () => {
    if (!candidate.name.trim()) {
      alert("Please enter your name.");
      return;
    }

    if (!candidate.role.trim()) {
      alert("Please enter your role or specialization.");
      return;
    }

    setLoading(true);
    setError("");

    const newSessionId = crypto.randomUUID();

    try {
      const response = await fetch(`${API_URL}/api/interview`, {
        method: "POST",

        headers: {
          "Content-Type": "application/json",
        },

        body: JSON.stringify({
          sessionId: newSessionId,

          candidate: {
            name: candidate.name,
            role: candidate.role,
            experience: candidate.experience,
            education: candidate.education,
          },
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to start interview."
        );
      }

      setSessionId(newSessionId);
      setQuestion(data.reply);
      setQuestionNumber(1);
      setAnswer("");
      setScreen("interview");
    } catch (err) {
      console.error(err);

      setError(
        err.message ||
          "Unable to connect to the backend."
      );
    } finally {
      setLoading(false);
    }
  };

  // --------------------------------------------------
  // SUBMIT ANSWER
  // --------------------------------------------------

  const submitAnswer = async () => {
    if (!answer.trim() || loading) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/api/interview`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            sessionId: sessionId,
            message: answer,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to submit answer."
        );
      }

      if (data.done) {
        setFeedback(data.feedback);
        setScreen("feedback");
        setAnswer("");
      } else {
        setQuestion(data.reply);

        setQuestionNumber(
          (previous) => previous + 1
        );

        setAnswer("");
      }
    } catch (err) {
      console.error(err);

      setError(
        err.message ||
          "Unable to submit your answer."
      );
    } finally {
      setLoading(false);
    }
  };

  // --------------------------------------------------
  // KEYBOARD SHORTCUT
  // --------------------------------------------------

  useEffect(() => {
    const handleKeyboard = (event) => {
      if (
        screen === "interview" &&
        event.ctrlKey &&
        event.key === "Enter"
      ) {
        event.preventDefault();

        if (!loading && answer.trim()) {
          submitAnswer();
        }
      }
    };

    window.addEventListener(
      "keydown",
      handleKeyboard
    );

    return () => {
      window.removeEventListener(
        "keydown",
        handleKeyboard
      );
    };
  }, [screen, answer, loading]);

  // ==================================================
  // HOME
  // ==================================================

  if (screen === "home") {
    return (
      <div className="app">
        <div className="glow glow-one"></div>
        <div className="glow glow-two"></div>

        <nav className="navbar">
          <div className="logo">
            <div className="logo-icon">
              <BrainCircuit size={24} />
            </div>

            <span>AI Interviewer</span>
          </div>

          <div className="nav-status">
            <span className="status-dot"></span>
            AI Powered
          </div>
        </nav>

        <main className="hero">
          <div className="hero-badge">
            <Sparkles size={16} />
            Adaptive Technical Interview
          </div>

          <h1>
            Your Interview.
            <br />
            <span>Powered by AI.</span>
          </h1>

          <p className="hero-description">
            Experience a personalized technical
            interview that adapts to your answers,
            follows your learning journey, and provides
            meaningful feedback at the end.
          </p>

          <button
            className="start-button"
            onClick={startSetup}
          >
            Start Interview
            <ArrowRight size={20} />
          </button>

          <section className="features">
            <div className="feature-card">
              <div className="feature-icon">
                <Target size={24} />
              </div>

              <h3>Personalized</h3>

              <p>
                Questions are selected according
                to your learning progress.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">
                <MessageSquare size={24} />
              </div>

              <h3>Adaptive</h3>

              <p>
                Questions adapt according to
                the quality of your answers.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">
                <CheckCircle2 size={24} />
              </div>

              <h3>Detailed Feedback</h3>

              <p>
                Receive strengths, gaps and
                actionable next steps.
              </p>
            </div>
          </section>

          <div className="bottom-info">
            <span>
              <ShieldCheck size={15} />
              Personalized sessions
            </span>

            <span>
              <Zap size={15} />
              Adaptive questioning
            </span>

            <span>
              <BarChart3 size={15} />
              Performance insights
            </span>
          </div>
        </main>

        <footer>
          AI Interviewer • ViCodathon 2026
        </footer>
      </div>
    );
  }

  // ==================================================
  // SETUP
  // ==================================================

  if (screen === "setup") {
    return (
      <div className="app">
        <div className="glow glow-one"></div>
        <div className="glow glow-two"></div>

        <nav className="navbar">
          <div className="logo">
            <div className="logo-icon">
              <BrainCircuit size={24} />
            </div>

            <span>AI Interviewer</span>
          </div>

          <div className="nav-status">
            <span className="status-dot"></span>
            Ready
          </div>
        </nav>

        <main className="setup-page">
          <div className="setup-card">
            <div className="setup-icon">
              <User size={28} />
            </div>

            <div className="setup-heading">
              <div className="section-eyebrow">
                <Sparkles size={14} />
                PERSONALIZED SESSION
              </div>

              <h1>
                Let's get to know you
              </h1>

              <p>
                Tell us about yourself so the AI
                can personalize your interview.
              </p>
            </div>

            <div className="form-grid">
              <div className="input-group">
                <label>
                  <User size={15} />
                  Your Name
                </label>

                <input
                  name="name"
                  value={candidate.name}
                  onChange={handleChange}
                  placeholder="Enter your name"
                />
              </div>

              <div className="input-group">
                <label>
                  <Briefcase size={15} />
                  Role / Specialization
                </label>

                <input
                  name="role"
                  value={candidate.role}
                  onChange={handleChange}
                  placeholder="e.g. AI Engineer"
                />
              </div>

              <div className="input-group">
                <label>
                  <Clock size={15} />
                  Experience
                </label>

                <select
                  name="experience"
                  value={candidate.experience}
                  onChange={handleChange}
                >
                  <option value="">
                    Select experience
                  </option>

                  <option value="Beginner">
                    Beginner
                  </option>

                  <option value="Intermediate">
                    Intermediate
                  </option>

                  <option value="Advanced">
                    Advanced
                  </option>
                </select>
              </div>

              <div className="input-group">
                <label>
                  <GraduationCap size={15} />
                  Education
                </label>

                <input
                  name="education"
                  value={candidate.education}
                  onChange={handleChange}
                  placeholder="e.g. B.Tech CSE"
                />
              </div>
            </div>

            {error && (
              <div className="error-message">
                <AlertCircle size={18} />
                {error}
              </div>
            )}

            <div className="setup-actions">
              <button
                className="secondary-button"
                onClick={() => setScreen("home")}
                disabled={loading}
              >
                Back
              </button>

              <button
                className="start-button"
                onClick={startInterview}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <Loader2
                      size={19}
                      className="spin"
                    />
                    Preparing...
                  </>
                ) : (
                  <>
                    Start AI Interview
                    <ArrowRight size={19} />
                  </>
                )}
              </button>
            </div>
          </div>
        </main>
      </div>
    );
  }

  // ==================================================
  // INTERVIEW
  // ==================================================

  if (screen === "interview") {
    const progress = Math.min(
      (questionNumber / 8) * 100,
      100
    );

    return (
      <div className="app interview-app">
        <div className="glow glow-one"></div>
        <div className="glow glow-two"></div>

        <nav className="navbar">
          <div className="logo">
            <div className="logo-icon">
              <BrainCircuit size={24} />
            </div>

            <span>AI Interviewer</span>
          </div>

          <div className="nav-status interview-status">
            <span className="status-dot"></span>
            Interview in progress
          </div>
        </nav>

        <main className="interview-page">
          <div className="interview-container">

            {/* TOP BAR */}

            <div className="interview-top">
              <div>
                <span className="small-label">
                  TECHNICAL INTERVIEW
                </span>

                <h2>
                  Question {questionNumber}
                  <span className="question-total">
                    / 8
                  </span>
                </h2>
              </div>

              <div className="candidate-mini">
                <User size={16} />
                {candidate.name}
              </div>
            </div>

            {/* PROGRESS */}

            <div className="progress-wrapper">
              <div className="progress-info">
                <span>
                  Interview progress
                </span>

                <span>
                  {Math.min(
                    questionNumber,
                    8
                  )} / 8
                </span>
              </div>

              <div className="progress-bar">
                <div
                  className="progress-fill"
                  style={{
                    width: `${progress}%`,
                  }}
                ></div>
              </div>
            </div>

            {/* AI STATUS */}

            <div className="ai-status-card">
              <div className="ai-avatar">
                <Bot size={24} />
                <span className="avatar-pulse"></span>
              </div>

              <div className="ai-status-content">
                <strong>
                  Adaptive AI Interviewer
                </strong>

                <span>
                  {loading
                    ? "Analyzing your response..."
                    : "Listening to your answer"}
                </span>
              </div>

              <div className="ai-live">
                <span></span>
                LIVE
              </div>
            </div>

            {/* QUESTION */}

            <div className="question-card">
              <div className="question-top-line">
                <div className="question-icon">
                  <BrainCircuit size={26} />
                </div>

                <div>
                  <span className="question-label">
                    AI INTERVIEWER
                  </span>

                  <div className="adaptive-label">
                    <Sparkles size={13} />
                    Adaptive Question
                  </div>
                </div>
              </div>

              <div
                className="question-content"
                key={question}
              >
                <h1>{question}</h1>
              </div>
            </div>

            {/* ANSWER */}

            <div className="answer-section">
              <div className="answer-heading">
                <div>
                  <label>
                    Your Answer
                  </label>

                  <span>
                    Explain your reasoning clearly
                    and include examples when useful.
                  </span>
                </div>

                <div className="answer-icon">
                  <MessageSquare size={18} />
                </div>
              </div>

              <textarea
                value={answer}
                onChange={(e) =>
                  setAnswer(e.target.value)
                }
                placeholder="Type your answer here..."
                disabled={loading}
              />

              <div className="answer-bottom">
                <span>
                  {answer.length} characters
                </span>

                <span className="keyboard-hint">
                  Ctrl + Enter to submit
                </span>

                <button
                  className="submit-button"
                  onClick={submitAnswer}
                  disabled={
                    loading ||
                    !answer.trim()
                  }
                >
                  {loading ? (
                    <>
                      <Loader2
                        size={18}
                        className="spin"
                      />
                      AI is evaluating...
                    </>
                  ) : (
                    <>
                      Submit Answer
                      <Send size={18} />
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* LOADING */}

            {loading && (
              <div className="evaluation-bar">
                <div className="evaluation-loader">
                  <Loader2
                    size={17}
                    className="spin"
                  />
                </div>

                <div>
                  <strong>
                    AI is evaluating your response
                  </strong>

                  <span>
                    Preparing your next adaptive
                    question...
                  </span>
                </div>
              </div>
            )}

            {error && (
              <div className="error-message">
                <AlertCircle size={18} />
                {error}
              </div>
            )}

          </div>
        </main>
      </div>
    );
  }

  // ==================================================
  // FEEDBACK
  // ==================================================

  return (
    <div className="app feedback-app">
      <div className="glow glow-one"></div>
      <div className="glow glow-two"></div>

      <nav className="navbar">
        <div className="logo">
          <div className="logo-icon">
            <BrainCircuit size={24} />
          </div>

          <span>AI Interviewer</span>
        </div>

        <div className="nav-status">
          <CheckCircle2 size={15} />
          Interview completed
        </div>
      </nav>

      <main className="feedback-page">
        <div className="feedback-container">

          <div className="feedback-hero">
            <div className="trophy-icon">
              <Trophy size={32} />
            </div>

            <span className="hero-badge">
              <CheckCircle2 size={15} />
              Interview Completed
            </span>

            <h1>
              Great job, {candidate.name}! 🎉
            </h1>

            <p>
              Here's your personalized interview
              feedback.
            </p>
          </div>

          {feedback && (
            <>
              <div className="feedback-summary">
                <h2>
                  <Sparkles size={20} />
                  Interview Summary
                </h2>

                <p>
                  {feedback.summary}
                </p>
              </div>

              <div className="feedback-grid">
                <div className="feedback-card strengths-card">
                  <div className="feedback-card-title">
                    <CheckCircle2 size={20} />
                    <h3>Strengths</h3>
                  </div>

                  <ul>
                    {feedback.strengths?.map(
                      (item, index) => (
                        <li key={index}>
                          {item}
                        </li>
                      )
                    )}
                  </ul>
                </div>

                <div className="feedback-card gaps-card">
                  <div className="feedback-card-title">
                    <Target size={20} />
                    <h3>Areas to Improve</h3>
                  </div>

                  <ul>
                    {feedback.gaps?.map(
                      (item, index) => (
                        <li key={index}>
                          {item}
                        </li>
                      )
                    )}
                  </ul>
                </div>
              </div>

              <div className="next-steps">
                <h2>
                  <ArrowRight size={20} />
                  Recommended Next Steps
                </h2>

                <div className="next-list">
                  {feedback.next?.map(
                    (item, index) => (
                      <div
                        className="next-item"
                        key={index}
                      >
                        <span>
                          {index + 1}
                        </span>

                        <p>{item}</p>
                      </div>
                    )
                  )}
                </div>
              </div>
            </>
          )}

          <button
            className="start-button"
            onClick={() => {
              setScreen("home");
              setFeedback(null);
              setQuestion("");
              setAnswer("");
              setSessionId("");
              setQuestionNumber(1);
              setError("");
            }}
          >
            Start New Interview
            <ArrowRight size={19} />
          </button>
        </div>
      </main>
    </div>
  );
}

export default App;