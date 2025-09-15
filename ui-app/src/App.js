import React from 'react';
import './App.css';
import AdvancedLevelFilter from './components/AdvancedLevelFilter';
import ImageUpload from './components/ImageUpload';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Daily Levels Analyzer</h1>
      </header>
      <main>
        <ImageUpload />
        <hr />
        <AdvancedLevelFilter />
      </main>
    </div>
  );
}

export default App;
