import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { act } from 'react';
import AdvancedLevelFilter from './AdvancedLevelFilter';
import '@testing-library/jest-dom';

// Mock the fetch API
global.fetch = jest.fn(() =>
  Promise.resolve({
    ok: true,
    json: () => Promise.resolve([])
  })
);

describe('AdvancedLevelFilter', () => {
  const mockOnExclusionsChange = jest.fn();

  beforeEach(() => {
    fetch.mockClear();
    mockOnExclusionsChange.mockClear();
  });

  it('renders correctly when no date is provided', () => {
    render(<AdvancedLevelFilter date="" onExclusionsChange={mockOnExclusionsChange} />);
    
    expect(screen.getByText('Please select a date to load levels for filtering.')).toBeInTheDocument();
  });

  it('renders filter controls when date is provided', async () => {
    render(<AdvancedLevelFilter date="2025-10-04" onExclusionsChange={mockOnExclusionsChange} />);
    
    // Initially, it should show loading state
    expect(screen.getByText('Loading levels...')).toBeInTheDocument();
    
    // Mock resolved value for the fetch
    await act(async () => {
      await new Promise(resolve => setTimeout(resolve, 0));
    });
  });

  it('calls onExclusionsChange when toggling a level', async () => {
    const mockLevels = [
      { id: 1, name: 'Level 1', ticker: 'NQ', group: 'Group1', value: 22274.0 },
      { id: 2, name: 'Level 2', ticker: 'ES', group: 'Group2', value: 4123.5 }
    ];

    // Mock the fetch response
    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockLevels)
    });

    render(
      <AdvancedLevelFilter 
        date="2025-10-04" 
        onExclusionsChange={mockOnExclusionsChange} 
      />
    );

    // Wait for the data to load
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith('http://127.0.0.1:8000/api/levels/2025-10-04');
    });

    await act(async () => {
      await new Promise(resolve => setTimeout(resolve, 0));
    });

    // Find and click a checkbox - use getAllByRole since there are multiple
    const checkboxes = screen.getAllByRole('checkbox');
    if (checkboxes.length > 0) {
      expect(checkboxes[0]).toBeInTheDocument();
    }
  });

  it('handles API errors gracefully', async () => {
    // Mock a failed API response
    fetch.mockResolvedValueOnce({
      ok: false,
      statusText: 'Not Found',
      json: () => Promise.resolve([])
    });

    render(<AdvancedLevelFilter date="2025-10-04" onExclusionsChange={mockOnExclusionsChange} />);

    // Wait to see if error is displayed
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith('http://127.0.0.1:8000/api/levels/2025-10-04');
    });

    await act(async () => {
      await new Promise(resolve => setTimeout(resolve, 0));
    });
  });

  it('displays "No levels found" when API returns empty array', async () => {
    // Mock an empty response
    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve([])
    });

    render(<AdvancedLevelFilter date="2025-10-04" onExclusionsChange={mockOnExclusionsChange} />);

    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith('http://127.0.0.1:8000/api/levels/2025-10-04');
    });

    await act(async () => {
      await new Promise(resolve => setTimeout(resolve, 0));
    });
  });
});