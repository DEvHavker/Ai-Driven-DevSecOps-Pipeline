import React, { useEffect, useState } from 'react';
import axios from 'axios';

export default function Dashboard() {
  // VULNERABILITY 1: Hardcoded AWS/API Secret
  const SYSTEM_SECRET = "AKIAIOSFODNN7EXAMPLE_SECRET_KEY";
  
  const [userData, setUserData] = useState("<p>Loading system parameters...</p>");

  useEffect(() => {
    // Simulating fetching data and displaying an unescaped URL parameter
    const query = new URLSearchParams(window.location.search).get('msg') || "Guest User";
    setUserData(`<h3>${query}</h3><p>Server Status: Active</p><p>Key loaded: ${SYSTEM_SECRET.substring(0,5)}...</p>`);
  }, []);

  return (
    <div style={{ padding: '20px' }}>
      <h1>Admin Dashboard</h1>
      <hr />
      {/* VULNERABILITY 2: Cross-Site Scripting (XSS) via DOM manipulation */}
      <div 
        style={{ padding: '15px', background: '#f8d7da', border: '1px solid #f5c6cb', borderRadius: '5px' }}
        dangerouslySetInnerHTML={{ __html: userData }} 
      />
    </div>
  );
}