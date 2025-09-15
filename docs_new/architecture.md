# Daily Levels Analyzer Fullstack Architecture Document

| **Date** | **Version** | **Description** | **Author** |
| --- | --- | --- | --- |
| 2025-09-02 | 1.0 | Initial architecture draft | Winston (Architect) |

## Introduction

This document outlines the complete fullstack architecture for the **Daily Levels Analyzer**, including the refactoring of the backend systems and the implementation of the new frontend components. It serves as the single source of truth for AI-driven development, ensuring consistency across the entire technology stack.

### Starter Template or Existing Project

We will not be using a starter template. This is a **brownfield project**, and all new development will be built upon and integrated into the existing codebase from the FIREBASE-IMAGE-LEVELS-ANALYZER repository. The current structure (Flask backend, Vue.js frontend) will be retained and enhanced.

## High Level Architecture

### Technical Summary

This project will refactor the existing monolithic application to be a fully self-contained desktop analysis tool. The architecture consists of a Python/Flask backend that provides a local REST API to a Vue.js frontend. The core architectural change is the replacement of the external data dependency with an internal data pipeline: new services will handle image processing and analysis, with all data persisted in a local, embedded SQLite database. The entire application will be designed to be wrapped by a technology like **Electron** or **Tauri** to create a standalone desktop installer.

### Platform and Infrastructure Choice

- **Platform:** The primary deployment target is the **user's local desktop** (Windows, macOS, Linux).
- **Infrastructure:** The application will be its own infrastructure. It is self-contained and does not rely on cloud services.
- **Desktop Packaging:** We will use **Electron** to package the Vue.js frontend and the Python backend into a single, installable desktop application. Electron is chosen for its mature ecosystem and ability to bundle a Python runtime or communicate with a locally running Python process.

### Repository Structure

- **Structure:** We will maintain the existing **Monorepo** structure. This is ideal for a desktop application as it simplifies the build and packaging process, keeping the frontend, backend, and future desktop packaging scripts in a single repository.

### High Level Architecture Diagram

codeMermaid

```
graph TD
    subgraph Desktop App (Electron Wrapper)
        subgraph Frontend (Vue.js)
            A[UI Components: App.vue] --> B[AdvancedLevelFilter.vue];
            B --> C[API Client];
        end

        subgraph Backend (Python/Flask)
            D[API Routes: main.py] --> E[Image Processing Service];
            D --> F[Levels Service];
            D --> G[Analysis Service];
            E --> H[Database Service];
            F --> H;
            G --> H;
        end

        subgraph Data Layer
            H --> I[(Local SQLite DB)];
        end
    end

    C -- REST API (localhost) --> D;
```

### Architectural and Design Patterns

- **Overall Architecture:** **Monolithic Application.** The frontend and backend are tightly coupled and deployed as a single unit, which is suitable for a self-contained desktop tool.
- **Backend Pattern:** **Service Layer.** We will continue using the existing pattern of separating business logic into distinct services (analysis_service, levels_service, etc.).
- **Backend Pattern (New):** **Repository Pattern.** We will introduce a new database_service.py that acts as a repository, abstracting all SQLite database interactions. This keeps the business logic clean from SQL queries.
- **Frontend Pattern:** **Component-Based Architecture.** We will follow Vue.js best practices, building the UI from small, reusable components like AdvancedLevelFilter.vue.
- **Integration Pattern:** **Local REST API.** The frontend will communicate with the backend via standard REST API calls to localhost.

## Tech Stack

This table is the definitive technology selection for the entire project. All development must use these exact technologies and versions.

| **Category** | **Technology** | **Version** | **Purpose** | **Rationale** |
| --- | --- | --- | --- | --- |
| **Backend Language** | Python | 3.11.x | Core language for all backend logic | Existing codebase uses Python. It's excellent for data processing and scripting. |
| **Backend Framework** | Flask | 2.3.3 | Web server and REST API framework | Existing codebase uses Flask. It's lightweight and perfect for a local API. |
| **Database** | SQLite | 3.x | Local, file-based data storage | Serverless, self-contained, and requires no separate installation. Ideal for a desktop app. |
| **Frontend Language** | JavaScript | ES6+ | Core language for the user interface | Standard for web development and used in the existing Vue application. |
| **Frontend Framework** | Vue.js | 3.3.4 | Reactive UI framework | Existing codebase uses Vue. It's modern, performant, and component-based. |
| **Build Tool** | Vite | 4.4.9 | Frontend development server and bundler | Existing codebase uses Vite. It provides an extremely fast development experience. |
| **Desktop Wrapper** | Electron | 27.0.x | Packaging the app for desktop installation | Fulfills the desktop installer requirement. Mature and well-supported. |
| **Styling** | Tailwind CSS | 3.3.3 | Utility-first CSS framework | Aligns with the UI/UX spec for rapid, consistent styling. |
| **Backend Testing** | pytest | 7.4.x | Unit and integration testing for Python | Already present in the repository. It's the standard for powerful testing in Python. |
| **Frontend Testing** | Vitest | 0.34.x | Unit and component testing for Vue | Modern, fast test runner designed to work seamlessly with Vite. |
| **E2E Testing** | Playwright | 1.39.x | End-to-end testing for the final app | Provides reliable testing of the full application flow within the Electron wrapper. |
| **Code Quality** | Ruff & Black | latest | Python linter and formatter | ruff is an extremely fast, all-in-one linter. black is the standard for formatting. |
| **Code Quality** | ESLint & Prettier | latest | JS linter and formatter | Industry standard for maintaining code quality and consistency in the frontend. |

## Data Models

### Level

- **Purpose:** Represents a single trading level extracted from an uploaded screenshot.
- **Key Attributes:**
    - id: INTEGER - Unique identifier (Primary Key).
    - analysis_date: TEXT - Date of analysis (YYYY-MM-DD).
    - name: TEXT - Descriptive name of the level.
    - ticker: TEXT - Stock or asset ticker.
    - group: TEXT - Group determined by analysis logic.
    - value: REAL - Numerical value of the level.
    - source_image: TEXT - Filename of the source screenshot.
- **TypeScript Interface (types/level.ts)**codeTypeScript
    
    ```
    export interface Level {
      id: number;
      analysis_date: string;
      name: string;
      ticker: string;
      group: string;
      value: number;
      source_image: string;
    }
    ```
    

## API Specification

### 1. Upload Image Data

- **Endpoint:** POST /api/upload
- **Description:** Processes uploaded screenshots and saves extracted Level data to the local SQLite database.
- **Request:** multipart/form-data with date string and files.
- **Response (200 OK):** { "message": "Files processed successfully.", "levels_extracted": 45 }

### 2. Get Levels for a Date

- **Endpoint:** GET /api/levels/{date}
- **Description:** Fetches all unique Level records for a specific date.
- **Response (200 OK):** An array of Level objects.

### 3. Run Filtered Analysis

- **Endpoint:** POST /api/analyze
- **Description:** Runs the core analysis logic, applying user-defined exclusions.
- **Request Body (JSON):** { "date": "2025-09-02", "exclusions": { "individuals": [...], "groups": [...] } }
- **Response (200 OK):** A JSON object containing the final analysis results.

## Database Schema

The application will use a single SQLite database file (analysis.db).

### Table: levels

codeSQL

```
CREATE TABLE IF NOT EXISTS levels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_date TEXT NOT NULL,
    name TEXT NOT NULL,
    ticker TEXT NOT NULL,
    "group" TEXT NOT NULL,
    value REAL NOT NULL,
    source_image TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_levels_analysis_date ON levels (analysis_date);
```

## Unified Project Structure

codeCode

```
FIREBASE-IMAGE-LEVELS-ANALYZER/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── AdvancedLevelFilter.vue
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.vue
│   │   └── main.js
│   ├── tests/
│   │   ├── components/
│   │   │   └── AdvancedLevelFilter.test.js
│   │   └── e2e/
│   │       └── analysis.spec.js
├── services/
│   ├── database_service.py
│   ├── image_service.py
│   └── ...
├── tests/
│   ├── test_analysis_service.py
│   └── ...
├── main.py
├── requirements.txt
└── analysis.db
```

---

You are now ready to proceed to the development phase. Please use the command *agent po to begin.