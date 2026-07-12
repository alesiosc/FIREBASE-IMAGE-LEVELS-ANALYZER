import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import AdvancedLevelFilter from './components/AdvancedLevelFilter';

function App() {

  const [analysisResults, setAnalysisResults] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState(null);

  const [uploadedFiles, setUploadedFiles] = useState([]);

  const [zoneThreshold, setZoneThreshold] = useState(() => {
    // Load saved threshold from localStorage, default to 10
    const saved = localStorage.getItem('zoneThreshold');
    return saved ? parseInt(saved, 10) : 10;
  });

  const [groupingAlgorithm, setGroupingAlgorithm] = useState('auto_merge'); // Default algorithm selection

  const [processingStage, setProcessingStage] = useState('idle'); // idle, uploading, processing, complete

  const [extractedLevels, setExtractedLevels] = useState([]);

  const [selectedGroups, setSelectedGroups] = useState({}); // Track which groups are selected

  const [selectedLevels, setSelectedLevels] = useState({}); // Track which individual levels are selected

  const [levelNameFilter, setLevelNameFilter] = useState('');

  const [selectedTicker, setSelectedTicker] = useState('ALL'); // Track selected ticker tab

  // Helper function: Check if a level is within threshold points of a "00" level (e.g., 48000, 48100)
  const isNear00Level = (levelValue, threshold = 2) => {
    // Find the nearest "00" level (round to nearest 100)
    const nearest00 = Math.round(levelValue / 100) * 100;
    // Check if within threshold points of nearest "00" level
    return Math.abs(levelValue - nearest00) <= threshold;
  };

  // Helper function: Check if a zone should be displayed based on "00 level" filtering
  // Zones with single/double/triple levels not near "00" and without 1D Min/Max should be hidden
  const shouldDisplayZone = (zone) => {
    const levels = zone.levels || [];
    if (levels.length === 0) return true;
    
    // Get the primary level value (zone center)
    const levelValues = levels.map(l => l.value);
    const zoneCenter = (Math.min(...levelValues) + Math.max(...levelValues)) / 2;
    
    // Determine if this is Blind Spots group
    const isBlindSpots = levels.some(l => l.group && l.group.toLowerCase().startsWith('blind spot'));
    const maxLevelCount = isBlindSpots ? 3 : 2;
    
    // Check if this is a small zone (single/double/triple levels)
    if (levels.length <= maxLevelCount) {
      // Check if near a "00" level
      const near00 = isNear00Level(zoneCenter, 2);
      
      // Check if contains 1D Min/Max
      const has1D = levels.some(l => 
        (l.name && (l.name.toLowerCase().includes('1d max') || l.name.toLowerCase().includes('1d min'))) ||
        (l.group && (l.group.toLowerCase().includes('1d max') || l.group.toLowerCase().includes('1d min')))
      );
      
      // Filter out if not near "00" and doesn't have 1D
      if (!near00 && !has1D) {
        return false;
      }
    }
    
    return true;
  };

  // Helper function: Check if level is part of a multi-level zone (double/triple)
  const getLevelCountAtValue = (levelValue, allLevels, groupFilter = null) => {
    const tolerance = 0.5; // Consider levels within 0.5 points as same level
    return allLevels.filter(l => {
      if (groupFilter && !l.group.toLowerCase().includes(groupFilter.toLowerCase())) return false;
      return Math.abs(l.value - levelValue) < tolerance;
    }).length;
  };

  // Helper function: Check if any level at this value contains 1D Min/Max
  const has1DMinMaxAtValue = (levelValue, allLevels) => {
    const tolerance = 0.5;
    return allLevels.some(l => {
      if (Math.abs(l.value - levelValue) >= tolerance) return false;
      return l.group.toLowerCase().includes('1d max') || l.group.toLowerCase().includes('1d min');
    });
  };

  // Search scenario template state - loaded from backend file
  // Templates save complete search scenarios: algorithm + threshold + groups
  const [savedTemplates, setSavedTemplates] = useState({});
  const [newTemplateName, setNewTemplateName] = useState('');

  // Load templates from backend file on component mount
  useEffect(() => {
    const loadTemplatesFromServer = async () => {
      try {
        const response = await fetch('http://127.0.0.1:8000/api/templates');
        if (response.ok) {
          const data = await response.json();
          setSavedTemplates(data.templates || {});
        }
      } catch (error) {
        console.error('Failed to load templates:', error);
      }
    };
    loadTemplatesFromServer();
  }, []);

  // Save current search scenario as template (algorithm + threshold + groups)
  const saveTemplate = async () => {
    const name = newTemplateName.trim();
    if (!name) {
      alert('Please enter a template name');
      return;
    }
    const selectedGroupNames = Object.keys(selectedGroups).filter(g => selectedGroups[g]);
    if (selectedGroupNames.length === 0) {
      alert('No groups selected to save');
      return;
    }
    // Save complete search scenario
    const scenario = {
      groups: selectedGroupNames,
      algorithm: groupingAlgorithm,
      threshold: zoneThreshold
    };

    try {
      const response = await fetch('http://127.0.0.1:8000/api/templates', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, scenario })
      });
      if (response.ok) {
        const data = await response.json();
        setSavedTemplates(data.templates || {});
        setNewTemplateName('');
        alert(`Search scenario "${name}" saved to file!`);
      } else {
        alert('Failed to save template');
      }
    } catch (error) {
      console.error('Failed to save template:', error);
      alert('Failed to save template: ' + error.message);
    }
  };

  // Load a search scenario template
  const loadTemplate = (templateName) => {
    const scenario = savedTemplates[templateName];
    if (!scenario) return;

    // Handle legacy templates (just array of groups) and new format (object with groups/algorithm/threshold)
    const groups = Array.isArray(scenario) ? scenario : scenario.groups;

    // Create new selectedGroups object with only template groups selected
    const newSelectedGroups = {};
    Object.keys(selectedGroups).forEach(g => {
      newSelectedGroups[g] = groups.includes(g);
    });
    setSelectedGroups(newSelectedGroups);

    // If new format, also restore algorithm (but NOT threshold as per user request)
    if (!Array.isArray(scenario)) {
      if (scenario.algorithm) setGroupingAlgorithm(scenario.algorithm);
      // Threshold update removed to keep current user setting
    }
  };

  // Delete a template
  const deleteTemplate = async (templateName) => {
    if (window.confirm(`Delete template "${templateName}"?`)) {
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/templates/${encodeURIComponent(templateName)}`, {
          method: 'DELETE'
        });
        if (response.ok) {
          const data = await response.json();
          setSavedTemplates(data.templates || {});
        } else {
          alert('Failed to delete template');
        }
      } catch (error) {
        console.error('Failed to delete template:', error);
        alert('Failed to delete template: ' + error.message);
      }
    }
  };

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
      // Extract date from filename if possible, otherwise use current date
      let uploadDate = new Date().toISOString().split('T')[0]; // Default to today's date (YYYY-MM-DD)

      // Try to extract date from the first file's name if it follows the pattern YYYY-MM-DD_HHMMSS
      if (files.length > 0) {
        const fileName = files[0].name;
        const dateMatch = fileName.match(/^(\d{4}-\d{2}-\d{2})_/);
        if (dateMatch && dateMatch[1]) {
          uploadDate = dateMatch[1]; // Use date from filename
        }
      }

      formData.append('date', uploadDate);

      files.forEach(file => {
        formData.append('files', file);
      });

      // Upload files to the backend

      const response = await fetch('http://127.0.0.1:8000/api/upload', {

        method: 'POST',

        body: formData,

      });

      if (!response.ok) {
        throw new Error(`Failed to upload files: ${response.statusText}`);
      }

      const result = await response.json();
      console.log('Upload result:', result);

      // After successful upload, trigger grouping first

      setProcessingStage('processing');

      const groupingResponse = await fetch(`http://127.0.0.1:8000/api/grouping/${uploadDate}`, {

        method: 'POST'

      });

      if (!groupingResponse.ok) {

        console.warn('Grouping request failed, continuing with ungrouped levels');

      }



      // Now fetch the processed levels using the same date

      const levelsResponse = await fetch(`http://127.0.0.1:8000/api/levels/${uploadDate}`);

      if (!levelsResponse.ok) {

        throw new Error(`Failed to fetch levels: ${levelsResponse.statusText}`);

      }

      const levels = await levelsResponse.json();
      setExtractedLevels(levels);
      setProcessingStage('complete');

      // Initialize group selections
      const groups = [...new Set(levels.map(level => level.group))];
      // Group all BL levels together and combine related pairs, but keep GEX separate

      const normalizedGroups = groups.map(group => {

        if (group.toLowerCase().startsWith('blind spot')) {

          return 'BLIND SPOTS';

        } else if (group.toLowerCase().includes('1d max') || group.toLowerCase().includes('1d min')) {

          return '1D MAX/MIN';

        } else if (group.toLowerCase().includes('call resistance') || group.toLowerCase().includes('put support')) {

          // Check if this is a 0DTE level

          const has0DTELevel = levels.some(l => l.group === group && (l.name.toLowerCase().includes('0dte') || l.group.toLowerCase().includes('0dte')));

          if (has0DTELevel) {

            return '0DTE';

          }

          return 'CALL/PUT RESISTANCE/SUPPORT';

        } else if (group.toLowerCase().includes('gex 3') || group.toLowerCase().includes('gex 4')) {

          // Keep GEX 3 and GEX 4 as separate but grouped together
          return 'ALL-GEX 3&4';

        } else if (group.toLowerCase().startsWith('gex ')) {

          // Keep GEX numbered groups separate (GEX 1, GEX 2, etc.)
          return group.toUpperCase();

        }

        return group.toUpperCase();

      });
      // Filter out uncategorized group
      const uniqueGroups = [...new Set(normalizedGroups)].filter(group => group !== 'UNCATEGORIZED');

      const initialGroupSelections = {};
      uniqueGroups.forEach(group => {
        // Default: ALL - Gex 3&4 filter (exclude GEX 3&4 by default)
        if (group === 'ALL-GEX 3&4') {
          initialGroupSelections[group] = false; // Exclude GEX 3&4 by default
        } else {
          initialGroupSelections[group] = true; // All other groups selected by default
        }
      });
      setSelectedGroups(initialGroupSelections);

      // Initialize level selections (all selected by default)
      const initialLevelSelections = {};
      levels.forEach(level => {
        // Ensure each level has an id for proper React key handling
        const levelId = level.id || `level_${uploadDate}_${level.value || Math.random()}`;
        initialLevelSelections[levelId] = true; // Selected by default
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
    const newValue = parseInt(e.target.value);
    setZoneThreshold(newValue);
    localStorage.setItem('zoneThreshold', newValue.toString());
  };

  // Handle quick threshold button click
  const handleThresholdButton = (value) => {
    setZoneThreshold(value);
    localStorage.setItem('zoneThreshold', value.toString());
  };

  // Toggle group selection
  const toggleGroupSelection = (groupName) => {
    setSelectedGroups(prev => ({
      ...prev,
      [groupName]: !prev[groupName]
    }));
  };

  // Toggle individual level selection
  const toggleLevelSelection = (levelId) => {
    setSelectedLevels(prev => ({
      ...prev,
      [levelId]: !prev[levelId]
    }));
  };

  // Get filtered levels based on current selections, threshold, and ticker
  const getFilteredLevels = () => {
    return extractedLevels.filter(level => {
      // Filter by ticker if not "ALL"
      if (selectedTicker !== 'ALL' && level.ticker !== selectedTicker) {
        return false;
      }

      // Check if group is selected (normalize related groups)

      let normalizedGroup;

      if (level.group.toLowerCase().startsWith('blind spot')) {

        normalizedGroup = 'BLIND SPOTS';

      } else if (level.group.toLowerCase().includes('1d max') || level.group.toLowerCase().includes('1d min')) {

        normalizedGroup = '1D MAX/MIN';

      } else if (level.group.toLowerCase().includes('call resistance') || level.group.toLowerCase().includes('put support')) {

        if (level.name.toLowerCase().includes('0dte') || level.group.toLowerCase().includes('0dte')) {

          normalizedGroup = '0DTE';

        } else {

          normalizedGroup = 'CALL/PUT RESISTANCE/SUPPORT';

        }

      } else if (level.group.toLowerCase().includes('gex 3') || level.group.toLowerCase().includes('gex 4')) {

        normalizedGroup = 'ALL-GEX 3&4';

      } else if (level.group.toLowerCase().startsWith('gex ')) {

        // Keep GEX numbered groups separate (GEX 1, GEX 2, etc.)
        normalizedGroup = level.group.toUpperCase();

      } else {

        normalizedGroup = level.group.toUpperCase();

      }

      if (!selectedGroups[normalizedGroup]) {

        return false;

      }

      // Apply 00-level filtering for ALL groups (default: ALL - Gex 3&4 filter)
      // Filter out single/double levels >2pts from "00" unless they contain 1D Min/Max
      // This applies to ALL groups including GEX 1, GEX 2, 0DTE, Blind Spots, etc.
      // Also exclude GEX 3&4 groups (ALL-GEX 3&4)
      if (normalizedGroup === 'ALL-GEX 3&4') {
        return false;
      }
      
      // For Blind Spots: filter single/double/triple zones (>2pts from "00") unless they contain 1D Min/Max
      // For other groups (GEX, 0DTE): filter single/double zones (>2pts from "00") unless they contain 1D Min/Max
      const isBlindSpots = level.group.toLowerCase().startsWith('blind spot');
      const maxLevelCount = isBlindSpots ? 3 : 2;
      const levelCount = getLevelCountAtValue(level.value, extractedLevels);
      
      if (levelCount <= maxLevelCount) {
        if (!isNear00Level(level.value, 2) && !has1DMinMaxAtValue(level.value, extractedLevels)) {
          return false;
        }
      }

      // Zone threshold is used during analysis to cap zone sizes, not for filtering levels here
      return true;
    });
  };

  // Get currently selected levels (for analysis)
  const getSelectedLevels = () => {
    return getFilteredLevels();
  };

  // Run analysis with current selections
  const handleRunAnalysis = async () => {
    const selectedLevelsList = getSelectedLevels();
    if (selectedLevelsList.length === 0) {
      setError('Please select at least one level for analysis');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Get the date from the first level or use today's date
      const currentDate = extractedLevels.length > 0 && extractedLevels[0].analysis_date
        ? extractedLevels[0].analysis_date
        : new Date().toISOString().split('T')[0]; // YYYY-MM-DD

      // Map normalized group names back to original names for the API

      const mapNormalizedToOriginal = (normalizedGroup) => {

        if (normalizedGroup === 'BLIND SPOTS') {

          return ['blind spots'];

        } else if (normalizedGroup === '1D MAX/MIN') {

          return ['1d max', '1d min'];

        } else if (normalizedGroup === 'CALL/PUT RESISTANCE/SUPPORT') {

          return ['call resistance', 'put support'];

        } else if (normalizedGroup === '0DTE') {

          return ['call resistance 0dte', 'put support 0dte'];

        } else if (normalizedGroup === 'ALL-GEX 3&4') {

          return ['gex 3', 'gex 4'];

        } else if (normalizedGroup.startsWith('GEX ')) {

          return [normalizedGroup.toLowerCase()];

        }

        return [normalizedGroup.toLowerCase()];

      };

      const included_groups = Object.entries(selectedGroups)
        .filter(([_, isSelected]) => isSelected)
        .flatMap(([group, _]) => mapNormalizedToOriginal(group));

      const excluded_groups = Object.entries(selectedGroups)
        .filter(([_, isSelected]) => !isSelected)
        .flatMap(([group, _]) => mapNormalizedToOriginal(group));

      const response = await fetch('http://127.0.0.1:8000/api/analyze', {

        method: 'POST',

        headers: {

          'Content-Type': 'application/json',

        },

        body: JSON.stringify({

          date: currentDate,

          included_groups: included_groups,

          excluded_groups: excluded_groups,

          zone_threshold: zoneThreshold,

          grouping_algorithm: groupingAlgorithm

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

  // Remove a zone from analysis results and regenerate summary string
  const removeZone = (zoneIndex) => {
    if (!analysisResults || !analysisResults.zones) return;

    // Remove the zone at the specified index, then apply display filter
    const updatedZones = analysisResults.zones.filter((_, index) => index !== zoneIndex).filter(shouldDisplayZone);

    // Regenerate summary string from remaining zones
    const summaryParts = updatedZones.map(zone => {
      const levels = zone.levels || [];
      if (levels.length === 0) return null;

      const zoneMax = Math.max(...levels.map(l => l.value));
      const tierCounts = { T1: 0, T2: 0, O1: 0, O2: 0 };
      levels.forEach(level => {
        const tier = level.tier;
        if (tier in tierCounts) tierCounts[tier]++;
      });

      // Find highest priority level for reference value
      const priorityOrder = { T1: 0, T2: 1, O1: 2, O2: 3 };
      const sortedLevels = [...levels].sort((a, b) =>
        (priorityOrder[a.tier] || 3) - (priorityOrder[b.tier] || 3)
      );
      const refValue = sortedLevels[0]?.value || zoneMax;

      return `${zoneMax.toFixed(2)},T1=${tierCounts.T1},T2=${tierCounts.T2},O1=${tierCounts.O1},O2=${tierCounts.O2},${refValue.toFixed(2)}`;
    }).filter(Boolean);

    const newSummaryString = summaryParts.join(';');

    // Regenerate detailed output
    const detailedLines = updatedZones.map((zone, i) => {
      const levels = zone.levels || [];
      if (levels.length === 0) return '';

      const zoneMin = Math.min(...levels.map(l => l.value));
      const zoneMax = Math.max(...levels.map(l => l.value));
      const tierCounts = { T1: 0, T2: 0, O1: 0, O2: 0 };
      levels.forEach(level => {
        const tier = level.tier;
        if (tier in tierCounts) tierCounts[tier]++;
      });

      const zoneLabel = zone.is_special_t1_zone ? `Special T1 Zone ${i + 1}` : `Zone ${i + 1}`;
      let output = `${zoneLabel}: ${zoneMin.toFixed(2)} - ${zoneMax.toFixed(2)} (T1:${tierCounts.T1}, T2:${tierCounts.T2}, O1:${tierCounts.O1}, O2:${tierCounts.O2})`;

      // Add levels
      const sortedLevels = [...levels].sort((a, b) => a.value - b.value);
      sortedLevels.forEach(level => {
        const source = level.source_image || 'Unknown';
        const ticker = level.ticker || 'Unknown';
        output += `\n  - ${ticker} ${level.name}: ${level.value.toFixed(2)} (${source})`;
      });

      return output;
    }).filter(Boolean);

    // Update state with modified results
    setAnalysisResults({
      ...analysisResults,
      zones: updatedZones,
      summary_string: newSummaryString,
      detailed_output: detailedLines.join('\n\n'),
      total_levels: updatedZones.reduce((sum, z) => sum + (z.levels?.length || 0), 0)
    });
  };

  // Reset everything
  const handleReset = () => {
    setUploadedFiles([]);
    setExtractedLevels([]);
    setAnalysisResults(null);
    setProcessingStage('idle');
    setError(null);
    // Note: zoneThreshold is NOT reset - it persists as user preference
    setSelectedGroups({});
    setSelectedLevels({});
    setLevelNameFilter('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  // Get unique tickers from extracted levels
  const tickers = ['ALL', ...new Set(extractedLevels.map(level => level.ticker).filter(Boolean).sort())];

  // Get unique groups and normalize related pairs (for currently selected ticker)
  const tickerFilteredLevels = selectedTicker === 'ALL'
    ? extractedLevels
    : extractedLevels.filter(level => level.ticker === selectedTicker);

  const groups = [...new Set(tickerFilteredLevels.map(level => {

    if (level.group.toLowerCase().startsWith('blind spot')) {

      return 'BLIND SPOTS';

    } else if (level.group.toLowerCase().includes('1d max') || level.group.toLowerCase().includes('1d min')) {

      return '1D MAX/MIN';

    } else if (level.group.toLowerCase().includes('call resistance') || level.group.toLowerCase().includes('put support')) {

      if (level.name.toLowerCase().includes('0dte') || level.group.toLowerCase().includes('0dte')) {

        return '0DTE';

      }

      return 'CALL/PUT RESISTANCE/SUPPORT';

    } else if (level.group.toLowerCase().includes('gex 3') || level.group.toLowerCase().includes('gex 4')) {
      return 'ALL-GEX 3&4';
    } else if (level.group.toLowerCase().startsWith('gex ')) {

      // Keep GEX numbered groups separate (GEX 1, GEX 2, etc.)
      return level.group.toUpperCase();

    }

    return level.group.toUpperCase();

  }))].filter(group => group !== 'UNCATEGORIZED').sort((a, b) => {
    // Custom sort order: ALL-GEX 3&4, 1D MAX/MIN, 0DTE, BLIND SPOTS, then alphabetical
    const order = {
      'ALL-GEX 3&4': 0,
      '1D MAX/MIN': 1,
      '0DTE': 2,
      'BLIND SPOTS': 3
    };
    const orderA = order[a] || 999;
    const orderB = order[b] || 999;

    if (orderA !== orderB) {
      return orderA - orderB;
    }
    return a.localeCompare(b);
  });

  // Filter levels based on current selections
  const filteredLevels = getFilteredLevels();
  const selectedLevelsList = getSelectedLevels();

  // Count levels per ticker
  const levelCountByTicker = {};
  extractedLevels.forEach(level => {
    if (level.ticker) {
      levelCountByTicker[level.ticker] = (levelCountByTicker[level.ticker] || 0) + 1;
    }
  });

  return (
    <div className="App">
      <header className="App-header">
        <h1>Firebase Image Levels Analyzer</h1>

        <div className="three-column-layout">

          {/* Left Column - File Upload Section */}

          <div className="upload-column">

            {/* File Upload Section */}

            <div className="file-upload-section" style={{ maxHeight: '950px', overflowY: 'auto' }}>

              <h2>Upload Trading Chart Images</h2>



              <div className="upload-controls">

                <input

                  type="file"

                  id="image-upload"

                  ref={fileInputRef}

                  accept="image/*"

                  multiple

                  onChange={handleFileSelect}

                  disabled={processingStage === 'uploading' || processingStage === 'processing'}

                  style={{ display: 'none' }}

                />



                <label

                  htmlFor="image-upload"

                  className={`upload-button ${processingStage === 'uploading' || processingStage === 'processing' ? 'disabled' : ''}`}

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

          </div>



          {/* Middle Column - Ticker Tabs, Group Selection, and Run Analysis */}

          <div className="filters-column">

            {/* Ticker Tabs */}

            {(processingStage === 'complete' || extractedLevels.length > 0) && tickers.length > 1 && (

              <div className="ticker-tabs-section">

                <h2>Filter by Ticker</h2>

                <div className="ticker-tabs">

                  {tickers.map(ticker => (

                    <button

                      key={ticker}

                      onClick={() => setSelectedTicker(ticker)}

                      className={`ticker-tab ${selectedTicker === ticker ? 'active' : ''}`}

                    >

                      {ticker}

                      {ticker !== 'ALL' && levelCountByTicker[ticker] && (

                        <span className="level-count"> ({levelCountByTicker[ticker]})</span>

                      )}

                      {ticker === 'ALL' && (

                        <span className="level-count"> ({extractedLevels.length})</span>

                      )}

                    </button>

                  ))}

                </div>

              </div>

            )}



            {/* Zone Threshold Setting */}

            {(processingStage === 'complete' || extractedLevels.length > 0) && (

              <div className="threshold-section">

                <h2>Set Zone Threshold</h2>

                <div className="threshold-control">

                  <label htmlFor="threshold-slider">Maximum Zone Size (1-30): </label>

                  <input

                    type="range"

                    id="threshold-slider"

                    min="1"

                    max="30"

                    value={zoneThreshold}

                    onChange={handleThresholdChange}

                    className="slider"

                  />

                  <span className="threshold-value">{zoneThreshold}</span>

                </div>

                <div className="threshold-buttons">
                  <button
                    className={`threshold-btn ${zoneThreshold === 2 ? 'active' : ''}`}
                    onClick={() => handleThresholdButton(2)}
                  >
                    2
                  </button>
                  <button
                    className={`threshold-btn ${zoneThreshold === 5 ? 'active' : ''}`}
                    onClick={() => handleThresholdButton(5)}
                  >
                    5
                  </button>
                  <button
                    className={`threshold-btn ${zoneThreshold === 7 ? 'active' : ''}`}
                    onClick={() => handleThresholdButton(7)}
                  >
                    7
                  </button>
                  <button
                    className={`threshold-btn ${zoneThreshold === 10 ? 'active' : ''}`}
                    onClick={() => handleThresholdButton(10)}
                  >
                    10
                  </button>
                  <button
                    className={`threshold-btn ${zoneThreshold === 13 ? 'active' : ''}`}
                    onClick={() => handleThresholdButton(13)}
                  >
                    13
                  </button>
                </div>

                <p className="threshold-help">

                  Zones larger than this threshold will be capped. Smaller zones are OK.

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

                    <button

                      onClick={() => {

                        const allSelected = Object.values(selectedGroups).every(v => v);

                        const newSelections = {};

                        groups.forEach(group => {

                          newSelections[group] = !allSelected;

                        });

                        setSelectedGroups(newSelections);

                      }}

                      className="group-toggle all-button"

                    >

                      {Object.values(selectedGroups).every(v => v) ? '✗ All' : '✓ All'}

                    </button>

                    {groups.map(group => (

                      <button

                        key={group}

                        onClick={() => toggleGroupSelection(group)}

                        className={`group-toggle ${selectedGroups[group] ? 'selected' : 'unselected'}`}

                      >

                        {selectedGroups[group] ? `✓ ${group.toUpperCase()}` : `✗ ${group.toUpperCase()}`}

                      </button>

                    ))}

                  </div>

                  {/* Template Controls */}
                  <div style={{
                    marginTop: '15px',
                    padding: '10px',
                    backgroundColor: '#2a2a4e',
                    borderRadius: '6px',
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '10px',
                    alignItems: 'center'
                  }}>
                    <span style={{ fontWeight: 'bold', color: '#61dafb' }}>Templates:</span>

                    {/* Save Template */}
                    <input
                      type="text"
                      value={newTemplateName}
                      onChange={(e) => setNewTemplateName(e.target.value)}
                      placeholder="Template name"
                      style={{
                        padding: '5px 10px',
                        borderRadius: '4px',
                        border: '1px solid #444',
                        backgroundColor: '#1a1a2e',
                        color: 'white',
                        width: '120px'
                      }}
                    />
                    <button
                      onClick={saveTemplate}
                      style={{
                        padding: '5px 10px',
                        backgroundColor: '#4CAF50',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: 'pointer'
                      }}
                    >
                      Save
                    </button>

                    {/* Load Template Dropdown */}
                    {Object.keys(savedTemplates).length > 0 && (
                      <>
                        <select
                          onChange={(e) => e.target.value && loadTemplate(e.target.value)}
                          style={{
                            padding: '5px 10px',
                            borderRadius: '4px',
                            border: '1px solid #444',
                            backgroundColor: '#1a1a2e',
                            color: 'white',
                            cursor: 'pointer'
                          }}
                          defaultValue=""
                        >
                          <option value="">Load template...</option>
                          {Object.keys(savedTemplates).sort((a, b) => {
                            const priority = {
                              'ALL - GEX 3 & 4': 1,
                              '1D Min/Max': 2,
                              '0DTE': 3,
                              'Blind Spots': 4
                            };

                            const getPriority = (name) => {
                              if (priority[name]) return priority[name];
                              // Fallback for case-insensitive or partial matches if exact match missing
                              const upper = name.toUpperCase();
                              if (upper.includes('ALL') && upper.includes('GEX')) return 1;
                              return 999;
                            };

                            const pA = getPriority(a);
                            const pB = getPriority(b);

                            if (pA !== pB) return pA - pB;
                            return a.localeCompare(b);
                          }).map(name => (
                            <option key={name} value={name}>{name}</option>
                          ))}
                        </select>

                        {/* Delete buttons */}
                        {Object.keys(savedTemplates).sort().map(name => (
                          <button
                            key={name}
                            onClick={() => deleteTemplate(name)}
                            style={{
                              padding: '3px 8px',
                              backgroundColor: '#dc3545',
                              color: 'white',
                              border: 'none',
                              borderRadius: '3px',
                              cursor: 'pointer',
                              fontSize: '11px'
                            }}
                            title={`Delete "${name}" template`}
                          >
                            ✕ {name}
                          </button>
                        ))}
                      </>
                    )}
                  </div>

                </div>

              </div>

            )}



            {/* Algorithm Selection */}



            {(processingStage === 'complete' || extractedLevels.length > 0) && (



              <div className="algorithm-selection-section">



                <h2>Select Grouping Algorithm</h2>



                <div className="algorithm-selection-controls">



                  <select



                    value={groupingAlgorithm}



                    onChange={(e) => setGroupingAlgorithm(e.target.value)}



                    className="algorithm-select"



                  >



                    <option value="auto_merge" title="Merges ALL levels within threshold into one zone, even if not selected for analysis">Auto Merge</option>
                    <option value="standard" title="Standard filtering with basic threshold-based grouping">Standard</option>
                    <option value="default" title="Only groups selected levels, no merging with unselected levels">Selected Only</option>

                  </select>



                  <p className="algorithm-help">



                    {groupingAlgorithm === 'auto_merge'
                      ? 'Merges all nearby levels within threshold into combined zones'
                      : groupingAlgorithm === 'standard'
                        ? 'Standard filtering with basic threshold-based grouping'
                        : 'Groups only the selected levels without merging with others'}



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



                    <p className="warning">No levels available for analysis</p>



                  )}



                </div>



              </div>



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

          </div>



          {/* Right Column - Analysis Results */}

          <div className="results-column">

            {/* Algorithm + Run Analysis Controls at top */}
            {(processingStage === 'complete' || extractedLevels.length > 0) && (
              <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '15px',
                marginBottom: '15px',
                padding: '10px',
                backgroundColor: '#1a1a2e',
                borderRadius: '8px'
              }}>
                <select
                  value={groupingAlgorithm}
                  onChange={(e) => setGroupingAlgorithm(e.target.value)}
                  style={{
                    padding: '8px 12px',
                    borderRadius: '4px',
                    border: '1px solid #444',
                    backgroundColor: '#2a2a4e',
                    color: 'white',
                    cursor: 'pointer'
                  }}
                  title={groupingAlgorithm === 'auto_merge'
                    ? 'Merges all nearby levels within threshold'
                    : groupingAlgorithm === 'standard'
                      ? 'Standard filtering with basic grouping'
                      : 'Groups only the selected levels'}
                >
                  <option value="auto_merge">Auto Merge</option>
                  <option value="standard">Standard</option>
                  <option value="default">Selected Only</option>
                </select>

                <button
                  onClick={handleRunAnalysis}
                  disabled={loading || selectedLevelsList.length === 0}
                  style={{
                    padding: '8px 16px',
                    borderRadius: '4px',
                    border: 'none',
                    backgroundColor: loading ? '#555' : '#4CAF50',
                    color: 'white',
                    cursor: loading || selectedLevelsList.length === 0 ? 'not-allowed' : 'pointer',
                    fontWeight: 'bold'
                  }}
                >
                  {loading ? 'Running...' : `Run Analysis (${selectedLevelsList.length})`}
                </button>
              </div>
            )}

            {/* Analysis Results */}

            {analysisResults && (

              <div className="analysis-results">

                <h2>Analysis Results</h2>

                <div className="results-content">

                  {analysisResults.total_levels > 0 ? (

                    <div className="results-visualizations">

                      {/* Summary String */}

                      <div className="summary-string">

                        <h3>Custom Summary String</h3>

                        <div style={{ display: 'flex', gap: '10px', marginBottom: '10px' }}>

                          <textarea

                            value={analysisResults.summary_string || ''}

                            readOnly

                            style={{ width: '100%', height: '100px', fontFamily: 'monospace' }}

                          />

                          <button

                            onClick={() => {

                              navigator.clipboard.writeText(analysisResults.summary_string || '');

                              alert('Summary string copied to clipboard!');

                            }}

                            style={{ padding: '5px 10px', cursor: 'pointer' }}

                          >

                            Copy

                          </button>

                        </div>

                      </div>



                      {/* Detailed Output with Delete Buttons */}

                      <div className="detailed-output">

                        <h3>Zones ({analysisResults.zones?.filter(shouldDisplayZone).length || 0})</h3>

                        <div style={{ maxHeight: '950px', minHeight: '950px', overflowY: 'auto' }}>
                          {analysisResults.zones?.filter(shouldDisplayZone).map((zone, zoneIndex) => {
                            const levels = zone.levels || [];
                            if (levels.length === 0) return null;

                            const zoneMin = Math.min(...levels.map(l => l.value));
                            const zoneMax = Math.max(...levels.map(l => l.value));
                            const tierCounts = { T1: 0, T2: 0, O1: 0, O2: 0 };
                            levels.forEach(level => {
                              if (level.tier in tierCounts) tierCounts[level.tier]++;
                            });

                            const zoneLabel = zone.is_special_t1_zone
                              ? `Special T1 Zone ${zoneIndex + 1}`
                              : `Zone ${zoneIndex + 1}`;

                            return (
                              <div key={zoneIndex} style={{
                                marginBottom: '10px',
                                padding: '8px',
                                border: '1px solid #444',
                                borderRadius: '4px',
                                backgroundColor: '#1a1a2e'
                              }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                  <strong style={{ color: '#61dafb' }}>
                                    {zoneLabel}: {zoneMin.toFixed(2)} - {zoneMax.toFixed(2)}
                                    (T1:{tierCounts.T1}, T2:{tierCounts.T2}, O1:{tierCounts.O1}, O2:{tierCounts.O2})
                                  </strong>
                                  <button
                                    onClick={() => removeZone(zoneIndex)}
                                    style={{
                                      background: '#dc3545',
                                      color: 'white',
                                      border: 'none',
                                      borderRadius: '3px',
                                      padding: '2px 8px',
                                      cursor: 'pointer',
                                      fontSize: '12px'
                                    }}
                                    title="Remove this zone"
                                  >
                                    ✕
                                  </button>
                                </div>
                                <ul style={{ margin: '5px 0 0 20px', fontSize: '16px', color: '#aaa' }}>
                                  {[...levels].sort((a, b) => a.value - b.value).map((level, levelIndex) => (
                                    <li key={levelIndex}>
                                      {level.ticker} {level.name}: {level.value.toFixed(2)} ({level.source_image || 'Unknown'})
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            );
                          })}
                        </div>

                      </div>

                    </div>

                  ) : (

                    <p>No levels to analyze. Please ensure you have selected groups with levels.</p>

                  )}

                </div>

              </div>

            )}

          </div>

        </div>

      </header>
    </div>
  );
}

export default App;
