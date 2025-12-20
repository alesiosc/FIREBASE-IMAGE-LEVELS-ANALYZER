import React, { useState, useRef } from 'react';
import logo from './logo.svg';
import './App.css';

function App() {
  const [selectedDate, setSelectedDate] = useState('');
  const [exclusions, setExclusions] = useState([]);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [zoneThreshold, setZoneThreshold] = useState(50); // Default threshold
  const [groupingAlgorithm, setGroupingAlgorithm] = useState('default'); // Default algorithm
  const [processingStage, setProcessingStage] = useState('idle'); // idle, uploading, processing, complete
  const [extractedLevels, setExtractedLevels] = useState([]);
  const [groupSelections, setGroupSelections] = useState({});
  const [levelNameFilters, setLevelNameFilters] = useState('');
  const fileInputRef = useRef(null);

  // Handle file selection and immediate processing
  const handleFileSelect = async (event) => {
    const files = Array.from(event.target.files);
    if (files.length === 0) return;
    
    setUploadedFiles(files);
    setProcessingStage('uploading');
    setError(null);
    
    try {
      // Create FormData for file upload
      const formData = new FormData();
      const currentDate = new Date().toISOString().split('T')[0]; // YYYY-MM-DD
      formData.append('date', currentDate);
      
      files.forEach(file => {
        formData.append('files', file);
      });
      
      // Upload files to the backend
      const response = await fetch('http://localhost:8000/api/upload', {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        throw new Error(`Failed to upload files: ${response.statusText}`);
      }
      
      const result = await response.json();
      console.log('Upload result:', result);
      
      // After successful upload, fetch the processed levels
      setProcessingStage('processing');
      const levelsResponse = await fetch(`http://localhost:8000/api/levels/${currentDate}`);
      if (!levelsResponse.ok) {
        throw new Error(`Failed to fetch levels: ${levelsResponse.statusText}`);
      }
      
      const levels = await levelsResponse.json();
      setExtractedLevels(levels);
      setSelectedDate(currentDate);
      setProcessingStage('complete');
      
      // Initialize group selections
      const groups = [...new Set(levels.map(level => level.group))];
      const initialGroupSelections = {};
      groups.forEach(group => {
        initialGroupSelections[group] = true; // Selected by default
      });
      setSelectedGroups(initialGroupSelections);
      
      // Initialize level selections (all selected by default)
      const initialLevelSelections = {};
      levels.forEach(level => {
        initialLevelSelections[level.id] = true; // Selected by default
      });
      setSelectedLevels(initialLevelSelections);
      
      console.log('Extracted levels:', levels);
      
    } catch (error) {
      console.error('Error processing files:', error);
      setError(`Error processing files: ${error.message}`);
      setProcessingStage('idle');
    }
  };

  // Handle zone threshold change
  const handleThresholdChange = (e) => {
    setZoneThreshold(parseInt(e.target.value));
  };

  // Toggle group selection
  const toggleGroupSelection = (groupName) => {
    setSelectedGroups(prev => ({
      ...prev,
      [groupName]: !prev[groupName]
    }));
    
    // Also update individual level selections for this group
    const groupLevels = extractedLevels.filter(level => level.group === groupName);
    setSelectedLevels(prev => {
      const newSelections = {...prev};
      groupLevels.forEach(level => {
        newSelections[level.id] = !prev[groupName]; // Invert based on group selection
      });
      return newSelections;
    });
  };

  // Toggle individual level selection
  const toggleLevelSelection = (levelId) => {
    setSelectedLevels(prev => ({
      ...prev,
      [levelId]: !prev[levelId]
    }));
  };

  // Get filtered levels based on current selections and threshold
  const getFilteredLevels = () => {
    return extractedLevels.filter(level => {
      // Check if group is selected
      if (!selectedGroups[level.group]) {
        return false;
      }
      
      // Check threshold
      if (Math.abs(level.value) < zoneThreshold) {
        return false;
      }
      
      return true;
    });
  };

  // Get currently selected levels (for analysis)
  const getSelectedLevels = () => {
    return getFilteredLevels().filter(level => selectedLevels[level.id]);
  };

  // Run analysis with current selections
  const handleRunAnalysis = async () => {
    if (!selectedDate) {
      setError('Please upload images first');
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          date: selectedDate,
          exclusions: exclusions,
          grouping_algorithm: groupingAlgorithm  // Use selected grouping algorithm
        }),
      });
      
      if (!response.ok) {
        throw new Error(`Failed to run analysis: ${response.statusText}`);
      }
      
      const result = await response.json();
      setAnalysisResults(result);
      console.log('Analysis result:', result);
    } catch (error) {
      console.error('Error running analysis:', error);
      setError(`Error running analysis: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Reset everything
  const handleReset = () => {
    setUploadedFiles([]);
    setExtractedLevels([]);
    setExclusions([]);
    setAnalysisResults(null);
    setSelectedDate('');
    setProcessingStage('idle');
    setError(null);
    setZoneThreshold(50);
    setSelectedGroups({});
    setSelectedLevels({});
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  // Get unique groups
  const groups = [...new Set(extractedLevels.map(level => level.group))];
  
  // Filter levels based on current selections
  const filteredLevels = getFilteredLevels();
  const selectedLevelsList = getSelectedLevels();

  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <h1>Firebase Image Levels Analyzer</h1>
        
        {/* File Upload Section */}
        <div className="file-upload-section">
          <h2>Upload Trading Chart Images</h2>
          
          <div className="upload-controls">
            <input
              type="file"
              id="image-upload"
              ref={fileInputRef}
              accept="image/*"
              multiple
              onChange={handleFileSelect}
              disabled={processingStage !== 'idle'}
              style={{display: 'none'}}
            />
            
            <label 
              htmlFor="image-upload" 
              className={`upload-button ${processingStage !== 'idle' ? 'disabled' : ''}`}
            >
              {processingStage === 'idle' && 'Select Images'}
              {processingStage === 'uploading' && 'Uploading Images...'}
              {processingStage === 'processing' && 'Processing Images...'}
              {processingStage === 'complete' && 'Select Different Images'}
            </label>
            
            {uploadedFiles.length > 0 && (
              <button 
                onClick={handleReset}
                className="reset-button"
              >
                Reset All
              </button>
            )}
          </div>
          
          {uploadedFiles.length > 0 && (
            <div className="upload-summary">
              <p>Selected {uploadedFiles.length} file(s):</p>
              <ul className="file-list">
                {uploadedFiles.map((file, index) => (
                  <li key={index}>{file.name}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
        
        {/* Zone Threshold Setting */}
        {(processingStage === 'complete' || extractedLevels.length > 0) && (
          <div className="threshold-section">
            <h2>Set Zone Threshold</h2>
            <div className="threshold-control">
              <label htmlFor="threshold-slider">Minimum Zone Value: </label>
              <input
                type="range"
                id="threshold-slider"
                min="0"
                max="200"
                value={zoneThreshold}
                onChange={handleThresholdChange}
                className="slider"
              />
              <span className="threshold-value">{zoneThreshold}</span>
            </div>
            <p className="threshold-help">
              Levels below this threshold will be filtered out. Adjust to focus on significant levels.
            </p>
          </div>
        )}
        
        {/* Group Selection */}
        {(processingStage === 'complete' || extractedLevels.length > 0) && groups.length > 0 && (
          <div className="group-selection-section">
            <h2>Select Groups to Include</h2>
            <div className="group-selection-controls">
              <p>Select which groups of levels to include in analysis:</p>
              <div className="group-buttons">
                {groups.map(group => (
                  <button
                    key={group}
                    onClick={() => toggleGroupSelection(group)}
                    className={`group-toggle ${selectedGroups[group] ? 'selected' : 'unselected'}`}
                  >
                    {selectedGroups[group] ? `✓ ${group}` : `✗ ${group}`}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
        
        {/* Level Selection */}
        {(processingStage === 'complete' || extractedLevels.length > 0) && filteredLevels.length > 0 && (
          <div className="level-selection-section">
            <h2>Select Individual Levels</h2>
            <p>Selected levels: {selectedLevelsList.length} of {filteredLevels.length}</p>
            
            <div className="levels-list">
              {filteredLevels.length === 0 ? (
                <p>No levels match current filters</p>
              ) : (
                <ul>
                  {filteredLevels.map(level => (
                    <li key={level.id} className="level-item">
                      <label className="level-label">
                        <input
                          type="checkbox"
                          checked={selectedLevels[level.id]}
                          onChange={() => toggleLevelSelection(level.id)}
                        />
                        <div className="level-info">
                          <span className="level-ticker">{level.ticker}</span>
                          <span className="level-name">{level.name}</span>
                          <span className="level-group">[{level.group}]</span>
                          <span className="level-value">{level.value}</span>
                        </div>
                      </label>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        )}
        
        {/* Grouping Algorithm Selection */}
        {(processingStage === 'complete' || extractedLevels.length > 0) && (
          <div className="algorithm-selection-section">
            <h2>Select Grouping Algorithm</h2>
            <div className="algorithm-selection-controls">
              <select 
                value={groupingAlgorithm} 
                onChange={(e) => setGroupingAlgorithm(e.target.value)}
                className="algorithm-select"
              >
                <option value="default">Default Algorithm</option>
                <option value="tradingview">TradingView Algorithm</option>
                <option value="alternative">Alternative Algorithm</option>
              </select>
              <p className="algorithm-help">
                Choose the algorithm to use for grouping levels into zones
              </p>
            </div>
          </div>
        )}
        
        {/* Analysis Controls */}
        {(processingStage === 'complete' || extractedLevels.length > 0) && (
          <div className="analysis-controls">
            <h2>Run Analysis</h2>
            <div className="analysis-button-controls">
              <button 
                onClick={handleRunAnalysis} 
                disabled={loading || selectedLevelsList.length === 0}
                className={`run-analysis-button ${loading ? 'loading' : ''}`}
              >
                {loading ? 'Running Analysis...' : `Run Analysis (${selectedLevelsList.length} levels)`}
              </button>
              
              {selectedLevelsList.length === 0 && (
                <p className="warning">No levels selected for analysis</p>
              )}
        
        {/* Error Display */}
        {error && (
          <div className="error-message">
            <p>Error: {error}</p>
            <button onClick={() => setError(null)} className="dismiss-error">
              Dismiss
            </button>
          </div>
        )}
        
        {/* Analysis Results */}
        {analysisResults && (
          <div className="analysis-results">
            <h2>Analysis Results</h2>
            <div className="results-content">
              {Object.keys(analysisResults).length > 0 ? (
                <div className="results-visualizations">
                  {/* Summary metrics */}
                  {analysisResults.summary && (
                    <div className="summary-metrics">
                      <h3>Summary</h3>
                      <ul>
                        {Object.entries(analysisResults.summary).map(([key, value]) => (
                          <li key={key}>
                            <strong>{key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase())}:</strong> {value}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  {/* Visualization of levels */}
                  {analysisResults.levels && Array.isArray(analysisResults.levels) && (
                    <div className="levels-visualization">
                      <h3>Levels</h3>
                      <div className="levels-grid">
                        {analysisResults.levels.map((level, index) => (
                          <div key={index} className="level-card">
                            <div className="level-ticker">{level.ticker}</div>
                            <div className="level-name">{level.name}</div>
                            <div className="level-value">{level.value}</div>
                            <div className="level-group">{level.group}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <p>No analysis results available. The analysis may have returned an empty result.</p>
              )}
            </div>
          </div>
        )}
      </header>
    </div>
  );
}

export default App;