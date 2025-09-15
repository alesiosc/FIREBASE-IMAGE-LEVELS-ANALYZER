import React, { useState, useEffect } from 'react';

const AdvancedLevelFilter = () => {
    const [levels, setLevels] = useState([]);
    const [date, setDate] = useState('2025-09-02'); // Example date
    const [searchTerm, setSearchTerm] = useState('');

    useEffect(() => {
        fetch(`http://localhost:8000/api/levels/${date}`)
            .then(response => response.json())
            .then(data => setLevels(data))
            .catch(error => console.error('Error fetching levels:', error));
    }, [date]);

    const filteredLevels = Array.isArray(levels) ? levels.filter(level => 
        level.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        level.ticker.toLowerCase().includes(searchTerm.toLowerCase())
    ) : [];

    return (
        <div>
            <h2>Advanced Level Filter</h2>
            <div>
                <input 
                    type="text" 
                    placeholder="Search levels..." 
                    value={searchTerm}
                    onChange={e => setSearchTerm(e.target.value)}
                />
            </div>
            <div>
                <button>Exclude All T1 SPY</button>
                <button>Exclude All T2 AAPL</button>
            </div>
            <ul>
                {filteredLevels.map(level => (
                    <li key={level.id}>
                        <input type="checkbox" />
                        {level.name} ({level.ticker}) - {level.value}
                    </li>
                ))}
            </ul>
        </div>
    );
};

export default AdvancedLevelFilter;
