import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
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

// Mock the AdvancedLevelFilter component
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

describe('Analysis Results Display', () => {
  beforeEach(() => {
    fetch.mockClear();
  });

  it('displays analysis results container when API returns data', async () => {
    // Mock successful API response with analysis results
    const mockAnalysisResults = {
      total_levels: 3,
      summary: 'Analyzed 3 levels across 1 groups.',
      levels: [
        { id: 1, name: 'Level 1', ticker: 'NQ', group: 'GroupA', value: 22274.0 }
      ]
    };

    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockAnalysisResults)
    });

    render(<App />);

    // Select a date and trigger analysis
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });

    await userEvent.type(dateInput, '2025-10-04');
    await userEvent.click(runAnalysisButton);

    // Wait for the analysis results to be displayed
    await waitFor(() => {
      expect(screen.getByText(/Analysis Results/)).toBeInTheDocument();
    });

    // Verify that the results container is displayed
    const resultsContainer = screen.getByText(/Analysis Results/).closest('div');
    expect(resultsContainer).toBeInTheDocument();
  });

  it('displays analysis summary data correctly', async () => {
    // Mock successful API response with analysis results
    const mockAnalysisResults = {
      total_levels: 3,
      summary: 'Analyzed 3 levels across 1 groups.',
      levels: [
        { id: 1, name: 'Level 1', ticker: 'NQ', group: 'GroupA', value: 22274.0 }
      ]
    };

    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockAnalysisResults)
    });

    render(<App />);

    // Select a date and trigger analysis
    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });

    await userEvent.type(dateInput, '2025-10-04');
    await userEvent.click(runAnalysisButton);

    // Wait for the analysis results to be displayed
    await waitFor(() => {
      expect(screen.getByText(/Analysis Results/)).toBeInTheDocument();
    });

    // Check that summary elements are displayed
    expect(screen.getByText(/Summary/)).toBeInTheDocument();
  });

  it('displays error message when analysis API call fails', async () => {
    // Mock failed API response
    fetch.mockResolvedValueOnce({
      ok: false,
      statusText: 'Internal Server Error',
      json: () => Promise.resolve({ message: 'Analysis failed' })
    });

    render(<App />);

    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });

    await userEvent.type(dateInput, '2025-10-04');
    await userEvent.click(runAnalysisButton);

    // Wait for the error message to appear
    await waitFor(() => {
      const errorMessages = screen.queryAllByText(/Error running analysis/);
      expect(errorMessages.length).toBeGreaterThan(0);
    });
  });

  it('shows loading state during analysis', async () => {
    // Mock a slow API response
    fetch.mockImplementationOnce(() =>
      new Promise(resolve => setTimeout(() => {
        resolve({
          ok: true,
          json: () => Promise.resolve({ summary: { total: 5 } })
        });
      }, 100))
    );

    render(<App />);

    const dateInput = screen.getByLabelText('Select Date:');
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });

    await userEvent.type(dateInput, '2025-10-04');
    await userEvent.click(runAnalysisButton);

    // Check that the button shows loading state
    expect(runAnalysisButton).toHaveTextContent(/Running Analysis/i);
  });
});