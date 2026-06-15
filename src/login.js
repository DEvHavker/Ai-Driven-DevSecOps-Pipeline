import React, { useState } from 'react';

export default function Login() {
  const [user, setUser] = useState('');
  
  const handleLogin = (e) => {
    e.preventDefault();
    // VULNERABILITY: Passing unencrypted data in the URL
    window.location.href = `/dashboard?msg=Welcome back, Administrator ${user}`;
  };

  return (
    <div style={{ padding: '20px', maxWidth: '300px', margin: '0 auto' }}>
      <h2>Live Portal v3.0</h2>
      <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <input 
          type="text" 
          placeholder="Enter Username" 
          onChange={e => setUser(e.target.value)} 
          style={{ padding: '8px' }}
        />
        <input type="password" placeholder="Password" style={{ padding: '8px' }} />
        <button type="submit" style={{ padding: '10px', background: '#007bff', color: 'white', border: 'none' }}>
          Login
        </button>
      </form>
    </div>
  );
}