import React, { useState } from "react";
import axios from "axios";
import "./Login.css";

const api = axios.create({
  baseURL: "http://localhost:8000",
});

function Login({ onLoginSuccess }) {
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [isSignup, setIsSignup] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("username", email);
      formData.append("password", password);

      const res = await api.post("/auth/login", formData);
      
      // Store token and user data in localStorage
      localStorage.setItem("token", res.data.access_token);
      localStorage.setItem("user", JSON.stringify(res.data.user));
      
      // Set default authorization header
      api.defaults.headers.common["Authorization"] = `Bearer ${res.data.access_token}`;
      
      setEmail("");
      setPassword("");
      onLoginSuccess(res.data.user);
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed");
    }
    setLoading(false);
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      // Register new user
      await api.post("/auth/register", {
        username: username,
        useremail: email,
        password: password,
      });

      // Auto-login after signup
      const loginFormData = new FormData();
      loginFormData.append("username", email);
      loginFormData.append("password", password);

      const loginRes = await api.post("/auth/login", loginFormData);
      
      localStorage.setItem("token", loginRes.data.access_token);
      localStorage.setItem("user", JSON.stringify(loginRes.data.user));
      
      api.defaults.headers.common["Authorization"] = `Bearer ${loginRes.data.access_token}`;
      
      setEmail("");
      setUsername("");
      setPassword("");
      onLoginSuccess(loginRes.data.user);
    } catch (err) {
      setError(err.response?.data?.detail || "Signup failed");
    }
    setLoading(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (isSignup) {
      await handleSignup(e);
    } else {
      await handleLogin(e);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <span className="login-badge">{isSignup ? "📝" : "🔐"}</span>
          <h1>{isSignup ? "Create Account" : "Welcome Back"}</h1>
          <p>{isSignup ? "Join us and start sharing your thoughts" : "Login to manage your posts"}</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          {isSignup && (
            <div className="form-group">
              <label>Username</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter your username"
                required
                disabled={loading}
              />
            </div>
          )}

          <div className="form-group">
            <label>{isSignup ? "Email" : "Email"}</label>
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

          {error && <div className="error-msg-login">{error}</div>}

          <button
            type="submit"
            className="btn-login"
            disabled={loading}
          >
            {loading ? "Loading..." : isSignup ? "Sign Up" : "Login"}
          </button>

          <div className="toggle-auth">
            <span>
              {isSignup ? "Already have an account? " : "Don't have an account? "}
            </span>
            <button
              type="button"
              className="toggle-btn"
              onClick={() => {
                setIsSignup(!isSignup);
                setError("");
              }}
              disabled={loading}
            >
              {isSignup ? "Login" : "Sign Up"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default Login;
