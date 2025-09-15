# Product Requirements Document (PRD)

| **Date** | **Version** | **Description** | **Author** |
| --- | --- | --- | --- |
| 2025-09-02 | 2.0 | Initial draft | John (PM) |

## Goals and Background Context

### Goals

- To create a fully self-contained application that processes trading level data from screenshots without relying on any external cloud services like Firebase.
- To implement a new, more accurate grouping and analysis logic for the level data.
- To provide a user interface for uploading data and viewing analysis results.
- To introduce an advanced filtering feature allowing users to dynamically include or exclude specific levels from the analysis.

### Background Context (Revised)

This project will enhance the existing FIREBASE-IMAGE-LEVELS-ANALYZER application, transforming it into a fully self-contained analysis tool. The core of the project involves **refactoring the backend** to replace the current data handling logic (placeholder firebase_service.py) with a new, locally-contained engine. This new engine will be responsible for the entire data pipeline: receiving uploaded image data, extracting values, performing a new and more accurate grouping analysis, and managing the data locally.

Building upon this refactored foundation, we will then implement a key new user-facing feature: an advanced filtering tool. This tool will give users granular control over the final analysis by allowing them to exclude specific levels or groups of levels, providing more dynamic and focused insights. All new work will be integrated directly into the existing Flask and Vue.js structure.

## Requirements

### Functional

1. **FR1**: The system shall accept image file uploads (e.g., PNG, JPG) through the user interface.
2. **FR2**: The backend shall implement new logic to extract level data (names, tickers, values, etc.) directly from the uploaded images.
3. **FR3**: The backend shall perform a new, more accurate grouping analysis on the extracted level data.
4. **FR4**: The backend shall persist the results of the image processing and grouping analysis in a local data store (e.g., a file or a simple database) that does not rely on external cloud services.
5. **FR5**: The existing /api/analyze endpoint shall be refactored to use the data from the new local data store for its calculations.
6. **FR6**: The backend shall provide a new API endpoint (GET /api/levels/{date}) that returns a list of all unique, processable levels for a given date from the local data store.
7. **FR7**: The user interface shall display a new, advanced filtering component populated with data from the GET /api/levels/{date} endpoint.
8. **FR8**: The filtering component shall allow users to search for levels and select/deselect individual levels or entire groups (e.g., "all T1 levels for SPY") to be excluded from the analysis.
9. **FR9**: The user's exclusion selections from the filter component shall be sent to the /api/analyze endpoint when a new analysis is run.
10. **FR10**: The backend analysis logic must correctly filter out the excluded levels and groups before generating the final summary.
11. **FR11**: The final analysis results displayed in the UI must accurately reflect the applied exclusions.

### Non-Functional

1. **NFR1**: The backend analysis process, including exclusions, should complete within a reasonable time frame (e.g., under 10 seconds for a typical day's data).
2. **NFR2**: The new filtering component in the UI must be intuitive and easy for a non-technical user to operate.
3. **NFR3**: All new backend logic (data extraction, grouping) and frontend components shall be written in a modular, maintainable, and testable way.
4. **NFR4**: The file upload mechanism must include basic security checks (e.g., validating file types and size limits) to prevent abuse.
5. **NFR5**: The local data store must reliably persist data between application sessions.

## User Interface Design Goals

### Overall UX Vision

The user experience should be clean, efficient, and data-focused. The primary goal is to provide the user with a powerful tool that is straightforward to operate. The interface should prioritize clarity and speed, enabling the user to upload data, configure analysis parameters, and view results with minimal friction.

### Key Interaction Paradigms

The application will function as a single-page dashboard with a clear, linear workflow:

1. **Data Upload**: User selects and uploads one or more image files.
2. **Date Selection**: User confirms the date for which the analysis applies.
3. **Filtering (New)**: User interacts with the advanced filter to include/exclude levels for the selected date.
4. **Execution**: User clicks a button to run the analysis.
5. **Results Display**: The results are displayed clearly on the same page.

### Core Screens and Views

The application consists of a single primary view:

- **Analysis Dashboard**: A unified interface containing the file upload component, date selector, the new advanced filter component, the "Run Analysis" button, and the results display area.

### Accessibility

- **Assumption**: We will target **WCAG AA** compliance. This ensures the application is usable by people with a wide range of disabilities, including visual and motor impairments.

### Branding

- **Assumption**: There are no specific branding or visual style guides to follow. The design will be clean, functional, and use a standard, professional color palette.

### Target Device and Platforms

- **Recommendation**: The application will be a **Web Responsive** application, designed primarily for desktop use.
- **Addition**: The architecture must support a clear and straightforward path to being packaged as a **standalone desktop installer** (e.g., using a technology like Electron or Tauri). This ensures the application can be run locally without needing a separate web server.

## Technical Assumptions

1. **Repository Structure**: We will continue to use the existing **Monorepo** structure, with the frontend and backend code co-located.
2. **Service Architecture**: The backend will remain a **Monolith** (a single Flask application).
3. **Desktop Installer Path**: The chosen frontend and backend technologies must be compatible with a desktop application wrapper like **Electron** or **Tauri**.
4. **Local Data Storage**: The backend will use a simple, file-based database solution like **SQLite** to persist the processed level data locally.
5. **Testing Requirements**: The project will require a robust testing strategy, including Unit tests, Component tests, and End-to-end tests.

## Epic List

1. **Epic 1: Local Data Processing Engine.**
    - **Goal**: To refactor the application's backend to become a fully self-contained data processing engine. This involves removing the dependency on external services by implementing local logic for image data extraction, analysis, grouping, and storage using a file-based database. This epic is complete when the application can successfully process uploaded screenshots and run a basic analysis using only local resources.
2. **Epic 2: Advanced Filtering Feature.**
    - **Goal**: To build a powerful, user-facing filtering feature on top of the new local data engine. This involves creating a new API endpoint to serve date-specific levels, developing a dynamic UI component for selecting exclusions, and integrating this filtering capability into the core analysis logic. This epic is complete when a user can successfully exclude specific levels or groups from the final analysis.