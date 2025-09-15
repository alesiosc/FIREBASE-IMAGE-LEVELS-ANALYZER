import React, { useState, useEffect } from 'react';

const AdvancedLevelFilter = ({ date, onExclusionsChange }) => {
  const [levels, setLevels] = useState([]);
  const [filteredLevels, setFilteredLevels] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [exclusions, setExclusions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch levels when date changes
  useEffect(() => {
    if (date) {
      fetchLevels(date);
    }
  }, [date]);

  // Filter levels based on search term
  useEffect(() => {
    if (searchTerm) {
      const filtered = levels.filter(level => 
        level.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        level.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
        level.group.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredLevels(filtered);
    } else {
      setFilteredLevels(levels);
    }
  }, [searchTerm, levels]);

  const fetchLevels = async (date) => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`http://localhost:8000/api/levels/${date}`);
      if (!response.ok) {
        throw new Error(`Failed to fetch levels: ${response.statusText}`);
      }
      const data = await response.json();
      setLevels(data);
      setFilteredLevels(data);
    } catch (err) {
      setError(err.message);
      setLevels([]);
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
      if (onExclusionsChange) {
        onExclusionsChange(newExclusions);
      }
      
      return newExclusions;
    });
  };

  const handleGroupToggle = (group) => {
    // Get all level IDs in this group
    const groupLevelIds = levels
      .filter(level => level.group === group)
      .map(level => level.id);
    
    setExclusions(prev => {
      // Check if all levels in group are currently excluded
      const allExcluded = groupLevelIds.every(id => prev.includes(id));
      
      let newExclusions;
      if (allExcluded) {
        // Remove all levels in this group from exclusions
        newExclusions = prev.filter(id => !groupLevelIds.includes(id));
      } else {
        // Add all levels in this group to exclusions (avoiding duplicates)
        newExclusions = [...new Set([...prev, ...groupLevelIds])];
      }
      
      // Notify parent component of exclusions change
      if (onExclusionsChange) {
        onExclusionsChange(newExclusions);
      }
      
      return newExclusions;
    });
  };

  // Get unique groups for quick filter buttons
  const groups = [...new Set(levels.map(level => level.group))];

  // Check if all levels in a group are excluded
  const isGroupExcluded = (group) => {
    const groupLevelIds = levels
      .filter(level => level.group === group)
      .map(level => level.id);
    return groupLevelIds.every(id => exclusions.includes(id));
  };

  if (!date) {
    return (
      <div className="advanced-level-filter">
        <p>Please select a date to load levels for filtering.</p>
      </div>
    );
  }

  return (
    <div className="advanced-level-filter">
      <h3>Advanced Level Filter</h3>
      
      {loading && <p>Loading levels...</p>}
      {error && <p className="error">Error: {error}</p>}
      
      {!loading && !error && (
        <>
          <div className="filter-controls">
            <input
              type="text"
              placeholder="Search levels..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="search-input"
            />
            
            <div className="quick-filters">
              <h4>Quick Filters:</h4>
              {groups.map(group => (
                <button
                  key={group}
                  onClick={() => handleGroupToggle(group)}
                  className={`group-toggle ${isGroupExcluded(group) ? 'excluded' : ''}`}
                >
                  {isGroupExcluded(group) ? `Include all ${group}` : `Exclude all ${group}`}
                </button>
              ))}
            </div>
          </div>
          
          <div className="levels-list">
            <h4>Levels ({filteredLevels.length} items)</h4>
            {filteredLevels.length === 0 ? (
              <p>No levels found for the selected date.</p>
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
                      <span className="level-info">
                        {level.ticker} - {level.name} ({level.group})
                      </span>
                      <span className="level-value">
                        {level.value}
                      </span>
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