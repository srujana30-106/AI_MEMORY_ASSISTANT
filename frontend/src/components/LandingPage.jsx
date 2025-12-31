import React, { useState } from 'react';
import './LandingPage.css';
import logo from '../logo.png';


const LandingPage = ({ onSignup, onLogin }) => {
  const [showSignup, setShowSignup] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [showEmailSent, setShowEmailSent] = useState(false);
  const [signupEmail, setSignupEmail] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSignupClick = () => {
    setShowSignup(true);
    setShowLogin(false);
    setShowEmailSent(false);
    setError('');
  };

  const handleLoginClick = () => {
    setShowLogin(true);
    setShowSignup(false);
    setShowEmailSent(false);
    setError('');
  };

  const handleSignupSubmit = async (e) => {
    e.preventDefault();
    if (!email.trim()) {
      setError('Please enter your email');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await fetch('http://localhost:8000/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.trim() })
      });

      const data = await response.json();
      if (response.ok) {
        setSignupEmail(email.trim());
        setShowSignup(false);
        setShowEmailSent(true);
        setEmail('');
      } else {
        setError(data.detail || 'Signup failed');
      }
    } catch (err) {
      setError('Failed to send verification email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    if (!email.trim() || !password.trim()) {
      setError('Please enter both email and password');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          email: email.trim(), 
          password: password 
        })
      });

      const data = await response.json();
      if (response.ok) {
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_email', email.trim());
        onLogin();
      } else {
        setError(data.detail || 'Login failed');
      }
    } catch (err) {
      setError('Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="landing-page">
      <div className="landing-header">
        <div className="landing-nav">
          <div className="nav-left">
            <img src={logo} alt="Memory Assistant" className="header-logo" />
            <span className="logo-text">Memory Assistant</span>
          </div>
          <div className="nav-right">
            <button className="nav-link" onClick={handleLoginClick}>Log In</button>
            <button className="nav-button" onClick={handleSignupClick}>Sign Up</button>
          </div>
        </div>
      </div>

      <div className="landing-content">
        <div className="landing-hero">
          <h1 className="hero-title">Your Personal AI Memory Companion</h1>
          <p className="hero-description">
            Never forget important moments again. Memory Assistant uses advanced AI to help you remember, 
            organize, and retrieve your notes with semantic search. Your thoughts, synced across all devices, 
            powered by intelligent understanding.
          </p>
          <button className="hero-cta" onClick={handleSignupClick}>
            Get Started Free
          </button>
        </div>

        {/* Advantages Section */}
        <div className="advantages-section">
        <div className="advantage-card">
  <div className="advantage-icon">
    <img
      src="/images/AI_POWERED_SEARCH.jpeg"
      alt="AI Powered Search"
      style={{ width: "50px", height: "50px" }}
    />
  </div>
  <h3>AI-Powered Search</h3>
  <p>
    Find notes by meaning, not just keywords. Our semantic search understands what you're looking for.
  </p>
</div>

<div className="advantage-card">
  <div className="advantage-icon">
    <img
      src="/images/ASK_QUESTIONS.jpeg"
      alt="Ask Questions"
      style={{ width: "50px", height: "50px" }}
    />
  </div>
  <h3>Ask Questions</h3>
  <p>
    Get deeper insights from your notes. Ask questions and get intelligent answers based on your saved content.
  </p>
</div>

<div className="advantage-card">
  <div className="advantage-icon">
    <img
      src="/images/VOICE_INTERACTION.jpeg"
      alt="Voice Interaction"
      style={{ width: "50px", height: "50px" }}
    />
  </div>
  <h3>Voice Interaction</h3>
  <p>
    Speak your notes and queries naturally. Voice-first interaction makes it effortless to capture and retrieve information.
  </p>
</div>

        </div>

        {/* Testimonials Section */}
        <div className="testimonials-section">
          <h2 className="section-title">What People Are Saying</h2>
          <div className="testimonials-grid">
            <div className="testimonial-card">
              <p className="testimonial-text">
                "Memory Assistant has transformed how I keep track of important information. The semantic search is incredible!"
              </p>
              <p className="testimonial-author">- Sarah M., Student</p>
            </div>
            <div className="testimonial-card">
              <p className="testimonial-text">
                "Finally, a note-taking app that understands context. I can find notes even when I don't remember the exact words."
              </p>
              <p className="testimonial-author">- John D., Professional</p>
            </div>
            <div className="testimonial-card">
              <p className="testimonial-text">
                "The voice interaction feature is a game-changer. I can capture thoughts instantly without typing."
              </p>
              <p className="testimonial-author">- Emily R., Entrepreneur</p>
            </div>
          </div>
        </div>
      </div>

      {/* Email Sent Confirmation Modal */}
      {showEmailSent && (
        <div className="modal-overlay" onClick={() => setShowEmailSent(false)}>
          <div className="modal-content email-sent-modal" onClick={(e) => e.stopPropagation()}>
            <div className="logo-animation-container">
              <img src={logo} alt="Memory Assistant" className="animated-logo" />
            </div>
            <h2>Check Your Email</h2>
            <p className="email-sent-message">
              We've sent an email to <strong>{signupEmail}</strong>. Please check your inbox and follow the instructions.
            </p>
            <p className="email-help-text">
              Didn't get an email? There may already be an account associated with this email address. 
              Contact <a href="mailto:support@memoryassistant.com">support@memoryassistant.com</a> for help.
            </p>
            <button className="submit-button" onClick={() => setShowEmailSent(false)}>
              Got it
            </button>
          </div>
        </div>
      )}

      {/* Signup Modal */}
      {showSignup && (
        <div className="modal-overlay" onClick={() => setShowSignup(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowSignup(false)}>×</button>
            <h2>Sign Up</h2>
            <form onSubmit={handleSignupSubmit}>
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your email"
                  required
                  disabled={loading}
                />
              </div>
              {error && <div className="error-message">{error}</div>}
              <button type="submit" className="submit-button" disabled={loading}>
                {loading ? 'Sending...' : 'Send Verification Link'}
              </button>
              <p className="form-footer">
                Already have an account?{' '}
                <a href="#" onClick={(e) => { e.preventDefault(); handleLoginClick(); }}>
                  Log in
                </a>
              </p>
            </form>
          </div>
        </div>
      )}

      {/* Login Modal */}
      {showLogin && (
        <div className="modal-overlay" onClick={() => setShowLogin(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowLogin(false)}>×</button>
            <h2>Log In</h2>
            <form onSubmit={handleLoginSubmit}>
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your email"
                  required
                  disabled={loading}
                />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  required
                  disabled={loading}
                />
              </div>
              {error && <div className="error-message">{error}</div>}
              <button type="submit" className="submit-button" disabled={loading}>
                {loading ? 'Logging in...' : 'Log In'}
              </button>
              <p className="form-footer">
                Don't have an account?{' '}
                <a href="#" onClick={(e) => { e.preventDefault(); handleSignupClick(); }}>
                  Sign up
                </a>
              </p>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default LandingPage;
