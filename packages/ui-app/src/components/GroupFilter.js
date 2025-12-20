import React from 'react';

const GroupFilter = ({ groups, selectedGroups, onGroupToggle }) => {
  const handleToggle = (group) => {
    onGroupToggle(group);
  };

  return (
    <div className="group-filter">
      <h3>Filter by Group</h3>
      <div className="group-buttons">
        {groups.map(group => (
          <button
            key={group}
            onClick={() => handleToggle(group)}
            className={`group-toggle ${selectedGroups[group] ? 'selected' : 'unselected'}`}
          >
            {selectedGroups[group] ? `✓ ${group}` : `✗ ${group}`}
          </button>
        ))}
      </div>
    </div>
  );
};

export default GroupFilter;
