import React, { useState } from 'react';
import logo from './logo.svg';
import './App.css';
import AdvancedLevelFilter from './components/AdvancedLevelFilter';

function App() {
  const [selectedDate, setSelectedDate] = useState('');
  const [exclusions, setExclusions] = useState([]);

  const handleDateChange = (e) => {
    setSelectedDate(e.target.value);
  };

  const handleExclusionsChange = (newExclusions) => {
    setExclusions(newExclusions);
  };

  const handleRunAnalysis = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          date: selectedDate,
          exclusions: exclusions
        }),
      });
      
      if (!response.ok) {
        throw new Error(`Failed to run analysis: ${response.statusText}`);
      }
      
      const result = await response.json();
      console.log('Analysis result:', result);
      // Here you would update the UI with the analysis result
      alert('Analysis completed! Check the console for results.');
    } catch (error) {
      console.error('Error running analysis:', error);
      alert(`Error running analysis: ${error.message}`);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <h1>Firebase Image Levels Analyzer</h1>
        
        <div className="date-selector">
          <label htmlFor="date-input">Select Date: </label>
          <input
            type="date"
            id="date-input"
            value={selectedDate}
            onChange={handleDateChange}
          />
        </div>
        
        <AdvancedLevelFilter 
          date={selectedDate} 
          onExclusionsChange={handleExclusionsChange} 
        />
        
        <button onClick={handleRunAnalysis} disabled={!selectedDate}>
          Run Analysis
        </button>
        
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
      </header>
    </div>
  );
}

export default App;
