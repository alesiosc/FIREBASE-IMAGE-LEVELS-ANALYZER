import React, { useState, useEffect } from 'react';

const AdvancedLevelFilter = ({ date, levels: propLevels, onFilterChange }) => {
  const [localLevels, setLocalLevels] = useState([]);
  const [filteredLevels, setFilteredLevels] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [levelName, setLevelName] = useState('');
  const [exclusions, setExclusions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Handle levels either from props or fetch by date
  useEffect(() => {
    if (propLevels && propLevels.length > 0) {
      // Use levels passed via props
      setLocalLevels(propLevels);
      setFilteredLevels(propLevels);
      setLoading(false);
      setError(null);
    } else if (date) {
      // Fetch levels when date changes (fallback for backward compatibility)
      fetchLevels(date);
    } else {
      // No levels or date provided
      setLocalLevels([]);
      setFilteredLevels([]);
      setLoading(false);
      setError(null);
    }
  }, [date, propLevels]);

  // Filter levels based on search term
  useEffect(() => {
    if (localLevels.length > 0) {
      if (searchTerm) {
        const filtered = localLevels.filter(level => 
          (level.name && level.name.toLowerCase().includes(searchTerm.toLowerCase())) ||
          (level.ticker && level.ticker.toLowerCase().includes(searchTerm.toLowerCase())) ||
          (level.group && level.group.toLowerCase().includes(searchTerm.toLowerCase()))
        );
        setFilteredLevels(filtered);
      } else {
        setFilteredLevels(localLevels);
      }
    } else {
      setFilteredLevels([]);
    }
  }, [searchTerm, localLevels]);

  const fetchLevels = async (date) => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/levels/${date}`);
      if (!response.ok) {
        throw new Error(`Failed to fetch levels: ${response.statusText}`);
      }
      const data = await response.json();
      // Ensure each level has an id for proper React key handling
      const levelsWithIds = data.map((level, index) => ({
        ...level,
        id: level.id || `level_${index}_${level.value || index}`
      }));
      setLocalLevels(levelsWithIds);
      setFilteredLevels(levelsWithIds);
    } catch (err) {
      setError(err.message);
      setLocalLevels([]);
      setFilteredLevels([]);
    } finally {
      setLoading(false);
    }
  };

  const handleLevelToggle = (levelId) => {
    setExclusions(prev => {
      const newExclusions = prev.includes(levelId) 
        ? prev.filter(id => id !== levelId)
        : [...prev, levelId];
      
      // Notify parent component of exclusions change
      if (onFilterChange) {
        onFilterChange({ exclusions: newExclusions, levelName });
      }
      
      return newExclusions;
    });
  };

  const getRelatedGroups = (group) => {
    // Define related groups that must be excluded together
    const relatedGroups = {
      "call resistance": "put support",
      "put support": "call resistance",
      "1d max": "1d min",
      "1d min": "1d max",
    };
    
    return relatedGroups[group] || null;
  };

  const handleGroupToggle = (group) => {
    // Get all level IDs in this group
    const groupLevelIds = localLevels
      .filter(level => level.group === group)
      .map(level => level.id);
    
    // Get related group if exists
    const relatedGroup = getRelatedGroups(group);
    let relatedGroupLevelIds = [];
    if (relatedGroup) {
      relatedGroupLevelIds = localLevels
        .filter(level => level.group === relatedGroup)
        .map(level => level.id);
    }
    
    setExclusions(prev => {
      // Check if all levels in group are currently excluded
      const allExcluded = groupLevelIds.every(id => prev.includes(id));
      
      let newExclusions;
      if (allExcluded) {
        // Remove all levels in this group from exclusions
        newExclusions = prev.filter(id => !groupLevelIds.includes(id));
        // Also remove related group levels if they exist
        if (relatedGroup) {
          newExclusions = newExclusions.filter(id => !relatedGroupLevelIds.includes(id));
        }
      } else {
        // Add all levels in this group to exclusions (avoiding duplicates)
        newExclusions = [...new Set([...prev, ...groupLevelIds])];
        // Also add related group levels if they exist
        if (relatedGroup) {
          newExclusions = [...new Set([...newExclusions, ...relatedGroupLevelIds])];
        }
      }
      
      // Notify parent component of exclusions change
      if (onFilterChange) {
        onFilterChange({ exclusions: newExclusions, levelName });
      }
      
      return newExclusions;
    });
  };

  const handleLevelNameChange = (e) => {
    const newLevelName = e.target.value;
    setLevelName(newLevelName);
    if (onFilterChange) {
      onFilterChange({ exclusions, levelName: newLevelName });
    }
  }

  // Get unique groups for quick filter buttons
  const groups = [...new Set(localLevels.filter(level => level.group).map(level => level.group))];

  // Check if all levels in a group are excluded
  const isGroupExcluded = (group) => {
    const groupLevelIds = localLevels
      .filter(level => level.group === group)
      .map(level => level.id);
    
    // Also check if related group is excluded
    const relatedGroup = getRelatedGroups(group);
    if (relatedGroup) {
      const relatedGroupLevelIds = localLevels
        .filter(level => level.group === relatedGroup)
        .map(level => level.id);
      return groupLevelIds.length > 0 && 
             groupLevelIds.every(id => exclusions.includes(id)) &&
             relatedGroupLevelIds.every(id => exclusions.includes(id));
    }
    
    return groupLevelIds.length > 0 && groupLevelIds.every(id => exclusions.includes(id));
  };

  // Check if we have levels to display
  const hasLevels = localLevels.length > 0 || (propLevels && propLevels.length > 0);

  if (!date && !hasLevels) {
    return (
      <div className="advanced-level-filter">
        <p>Please select a date to load levels for filtering or upload images directly.</p>
      </div>
    );
  }

  return (
    <div className="advanced-level-filter">
      <h3>Advanced Level Filter</h3>
      
      {loading && (
        <div className="loading">
          <p>Loading levels...</p>
        </div>
      )}
      
      {error && (
        <div className="error-message">
          <p>Error: {error}</p>
        </div>
      )}
      
      {!loading && !error && !hasLevels && (
        <div className="no-data">
          <p>No levels found. Please upload images or select a different date.</p>
        </div>
      )}
      
      {!loading && !error && hasLevels && (
        <>
          <div className="filter-controls">
            <input
              type="text"
              placeholder="Search levels..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="search-input"
            />
            <input
              type="text"
              placeholder="Filter by level name..."
              value={levelName}
              onChange={handleLevelNameChange}
              className="search-input"
            />
            
            <div className="quick-filters">
              <h4>Quick Filters:</h4>
              {groups.length > 0 ? (
                groups.map(group => (
                  <button
                    key={group}
                    onClick={() => handleGroupToggle(group)}
                    className={`group-toggle ${isGroupExcluded(group) ? 'excluded' : ''}`}
                  >
                    {isGroupExcluded(group) ? `Include all ${group}` : `Exclude all ${group}`}
                  </button>
                ))
              ) : (
                <p>No groups available</p>
              )}
            </div>
          </div>
          
          <div className="levels-list">
            <h4>Levels ({filteredLevels.length} of {localLevels.length} items)</h4>
            {filteredLevels.length === 0 ? (
              <p>No levels match your search criteria.</p>
            ) : (
              <ul>
                {filteredLevels.map(level => (
                  <li key={level.id} className="level-item">
                    <label>
                      <input
                        type="checkbox"
                        checked={!exclusions.includes(level.id)}
                        onChange={() => handleLevelToggle(level.id)}
                      />
                      <div className="level-info-container">
                        <span className="level-info">
                          {level.ticker} - {level.name} ({level.group})
                        </span>
                        <span className="level-value">
                          {typeof level.value === 'number' ? level.value.toFixed(2) : level.value}
                        </span>
                      </div>
                    </label>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
};

export default AdvancedLevelFilter;
