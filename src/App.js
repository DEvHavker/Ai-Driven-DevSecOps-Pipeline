import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Dashboard from './dashboard';
import Login from './Login';

function App() {
  return (
    <Router>
      <nav style={{ padding: '15px', background: '#282c34', color: '#fff', marginBottom: '20px' }}>
        <Link to="/" style={{ color: '#61dafb', marginRight: '20px', textDecoration: 'none' }}>Login</Link>
        <Link to="/dashboard" style={{ color: '#61dafb', textDecoration: 'none' }}>Dashboard</Link>
      </nav>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </Router>
  );
}

export default App;