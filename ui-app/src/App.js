import React, { useState } from 'react';
import logo from './logo.svg';
import './App.css';

function App() {
  const [healthStatus, setHealthStatus] = useState('not checked');

  const checkBackendHealth = () => {
    fetch('http://localhost:8000/health')
      .then(response => response.json())
      .then(data => {
        setHealthStatus(data.status);
      })
      .catch(error => {
        console.error('Error fetching backend health:', error);
        setHealthStatus('error');
      });
  };

  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <p>
          Edit <code>src/App.js</code> and save to reload.
        </p>
        <a
          className="App-link"
          href="https://reactjs.org"
          target="_blank"
          rel="noopener noreferrer"
        >
          Learn React
        </a>
        <div>
          <button onClick={checkBackendHealth}>Check Backend Health</button>
          <p>Backend Health Status: {healthStatus}</p>
        </div>
      </header>
    </div>
  );
}

export default App;
