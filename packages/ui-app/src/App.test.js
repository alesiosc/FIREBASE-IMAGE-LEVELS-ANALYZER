import React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';
import '@testing-library/jest-dom';

// Mock the fetch API
global.fetch = jest.fn(() =>
  Promise.resolve({
    ok: true,
    json: () => Promise.resolve({})
  })
);

// Mock the AdvancedLevelFilter component to avoid complex nested testing
jest.mock('./components/AdvancedLevelFilter', () => {
  return ({ date, onExclusionsChange }) => {
    return (
      <div data-testid="advanced-filter-mock">
        <span>AdvancedLevelFilter Mock</span>
        <span data-testid="mock-date">{date || 'No date'}</span>
        <button 
          data-testid="mock-change-exclusions"
          onClick={() => onExclusionsChange([1, 2, 3])}
        >
          Change Exclusions Mock
        </button>
      </div>
    );
  };
});

describe('App Component', () => {
  beforeEach(() => {
    fetch.mockClear();
  });

  it('renders the main application elements', () => {
    render(<App />);
    
    expect(screen.getByText('Firebase Image Levels Analyzer')).toBeInTheDocument();
    expect(screen.getByText('Select Date:')).toBeInTheDocument();
    expect(screen.getByLabelText('Select Date:')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Run Analysis/i })).toBeInTheDocument();
  });

  it('updates selected date when date input changes', async () => {
    render(<App />);
    
    const dateInput = screen.getByLabelText('Select Date:');
    
    // Select a date using the old userEvent syntax
    await userEvent.type(dateInput, '2025-10-04');
    
    // The date should be updated in the component state
    expect(dateInput).toHaveValue('2025-10-04');
  });

  it('disables Run Analysis button when no date is selected', () => {
    render(<App />);
    
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    expect(runAnalysisButton).toBeDisabled();
  });

  it('enables Run Analysis button when date is selected', async () => {
    render(<App />);
    
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    
    // Select a date should enable the button
    await userEvent.type(dateInput, '2025-10-04');
    
    // Check that the button is enabled (not disabled)
    expect(runAnalysisButton).not.toBeDisabled();
  });

  it('calls API when Run Analysis is clicked', async () => {
    render(<App />);
    
    // Mock successful API response
    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({ summary: { total: 5 } })
    });
    
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    
    // Select a date
    await userEvent.type(dateInput, '2025-10-04');
    
    // Click the Run Analysis button
    await userEvent.click(runAnalysisButton);
    
    // Verify the API was called
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith(
        'http://127.0.0.1:8000/api/analyze',
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        })
      );
    });
  });

  it('displays error message when API call fails', async () => {
    render(<App />);
    
    // Mock failed API response
    fetch.mockResolvedValueOnce({
      ok: false,
      statusText: 'Internal Server Error',
      json: () => Promise.resolve({ message: 'Error' })
    });
    
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    
    // Select a date
    await userEvent.type(dateInput, '2025-10-04');
    
    // Click the Run Analysis button
    await userEvent.click(runAnalysisButton);
    
    // Check that an error message appears after the API call
    await waitFor(() => {
      const errorMessages = screen.queryAllByText(/error/i);
      expect(errorMessages.length).toBeGreaterThan(0);
    });
  });

  it('clears analysis results when date changes', async () => {
    render(<App />);
    
    // Mock API responses
    fetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ summary: { total: 5 }, levels: [] })
    });
    
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    
    // Select a date
    await userEvent.type(dateInput, '2025-10-04');
    
    // Click Run Analysis
    await userEvent.click(runAnalysisButton);
    
    // Verify results appear
    await waitFor(() => {
      const results = screen.queryByText(/Analysis Results/);
      expect(results).toBeInTheDocument();
    });
    
    // Change the date - results should clear
    await userEvent.clear(dateInput);
    await userEvent.type(dateInput, '2025-10-05');
    
    // Results should be cleared when date changes
    const resultsAfterDateChange = screen.queryByText(/Analysis Results/);
    expect(resultsAfterDateChange).not.toBeInTheDocument();
  });
});