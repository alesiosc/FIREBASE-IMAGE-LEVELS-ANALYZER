# Daily Levels Analyzer UI/UX Specification

| **Date** | **Version** | **Description** | **Author** |
| --- | --- | --- | --- |
| 2025-09-02 | 2.0 | Initial draft | Sally (UX Expert) |

## Introduction

This document defines the user experience goals, information architecture, user flows, and visual design specifications for the Daily Levels Analyzer's user interface. It serves as the foundation for visual design and frontend development, ensuring a cohesive and user-centered experience.

### Overall UX Goals & Principles

### Target User Personas

- **The Analyst User:** A data-savvy individual whose primary goal is to perform daily analysis of trading levels. They are technically proficient but value speed and efficiency above all. They need powerful tools that give them granular control over their data without unnecessary complexity.

### Usability Goals

- **Efficiency of Use:** The user should be able to complete the entire workflow—from uploading screenshots to viewing a filtered analysis—in the shortest time possible.
- **Clarity & Confidence:** The interface must clearly show what data is being analyzed and what filters are currently active, giving the user full confidence in the results.
- **Control & Flexibility:** The user must feel empowered by the filtering tools, able to easily include or exclude data to explore different scenarios.

### Design Principles

1. **Data First:** The UI will prioritize the clear presentation of data and analysis results. All other elements are secondary.
2. **Efficiency is Key:** Every interaction will be optimized for speed and minimal clicks.
3. **Progressive Disclosure:** The interface will remain clean and uncluttered, showing advanced options (like the filter) only when they are relevant to the user's current step.
4. **Immediate Feedback:** The system will provide clear and immediate feedback for all actions, such as file uploads, filter selections, and analysis completion.

## Information Architecture (IA)

### Site Map / Screen Inventory

The application is a single-purpose dashboard focused exclusively on the current day's analysis.

codeMermaid

```
graph TD
    subgraph "Analysis Dashboard for TODAY"
        direction TB
        A(Step 1: Data Upload) --> B(Step 2: Advanced Filter for TODAY's Levels);
        B --> C(Step 3: Execute Analysis);
        C --> D(Step 4: Results Display);
    end
```

## User Flows

### Flow: Daily Analysis Workflow

- **User Goal:** To upload today's screenshots and run a filtered analysis for the current date.
- **Entry Points:** Application load.
- **Success Criteria:** The user sees a final analysis summary that correctly reflects the uploaded data and applied filters for the current date.

**Flow Diagram:**

codeMermaid

```
graph TD
    A[User opens application] --> B[User clicks 'Upload' and selects image files];
    B --> C{System processes images and saves levels for TODAY};
    C --> D[Filter component automatically loads levels for TODAY];
    D --> E[User interacts with filter to select exclusions];
    E --> F[User clicks 'Run Analysis'];
    F --> G{Analysis is run on TODAY's data with exclusions};
    G --> H[Results are displayed on the screen];
```

**Edge Cases & Error Handling:**

- If the user uploads images but no levels are detected -> Show a clear error message.
- If the analysis fails on the backend -> Display a user-friendly error.
- If the user opens the app but has not uploaded data for today -> The filter should be empty, showing a message like "Upload today's level screenshots to begin."

## Wireframes & Mockups

### Primary Design Files

- **Design Tool:** This specification will serve as the primary visual guide.

### Key Screen Layout: Analysis Dashboard

- **Purpose:** A single screen to facilitate the entire workflow: uploading, filtering, and analyzing the current day's level data.
- **Layout:** A single-column, top-to-bottom layout on desktop.

**Key Elements (in order from top to bottom):**

1. **Header / Title Bar:**
    - **Content:** A simple title, e.g., "Daily Levels Analyzer".
    - **Placement:** Top of the page.
2. **Data Upload Component:**
    - **Content:** A large button or a drag-and-drop area with clear text like "Upload Today's Level Screenshots".
    - **Interaction:** Clicking it opens a file selector. After upload, it could display the names of the uploaded files or a success message.
    - **Placement:** Directly below the header.
3. **Advanced Filter Component (AdvancedLevelFilter):**
    - **Content:** A search input field, quick filter buttons, and a scrollable list of all individual levels with checkboxes.
    - **State:** This component will be disabled or show a message like "Upload data to enable filters" until files have been successfully uploaded for the day.
    - **Placement:** Below the upload component.
4. **Execute Analysis Button:**
    - **Content:** A prominent button with a clear call to action, e.g., "Run Analysis".
    - **State:** This button will be disabled until data has been uploaded.
    - **Placement:** Below the filter component.
5. **Results Display Area:**
    - **Content:** Initially empty. After analysis is run, this area will be populated with the final summary and grouped level data.
    - **Placement:** At the bottom of the page.

## Component Library / Design System

### Design System Approach

- We will use a utility-first CSS framework (like Tailwind CSS) combined with a set of custom-built, reusable Vue.js components.

### Core Components

1. **AppButton.vue** (primary, secondary variants; default, hover, disabled states)
2. **AppFileUpload.vue** (waiting, uploading, success, error states)
3. **AppTextInput.vue** (default, with icon variants; default, focused, disabled states)
4. **AppCheckbox.vue** (checked, unchecked, hover states)
5. **AppResultsDisplay.vue** (empty, loading, showing results states)
6. **AdvancedLevelFilter.vue** (composed of the atomic components above)

## Branding & Style Guide

### Visual Identity

- **Aesthetic:** "Modern data tool": clean, high-contrast, and functional.

### Color Palette

- **Theme:** Dark theme.
    
    | Color Type | Hex Code | Usage |
    
    | :--- | :--- | :--- |
    
    | **Primary** | #4F46E5 | Interactive elements |
    
    | **Secondary** | #6B7280 | Secondary elements |
    
    | **Accent** | #10B981 | Success states |
    
    | **Error** | #EF4444 | Error messages |
    
    | **Background** | #111827 | Main background |
    
    | **Surface** | #1F2937 | Card/input backgrounds |
    
    | **Text Primary** | #F9FAFB | Main text |
    
    | **Text Secondary**| #9CA3AF | Subtitles, labels |
    

### Typography

- **Font Families:** Inter (Primary), Roboto Mono (Monospace).
- **Type Scale:** H1 (24px, Bold), H2 (20px, Semi-Bold), Body (16px, Regular), Small (14px, Regular).

### Spacing & Layout

- **Grid System:** Single-column flexbox layout with a max-width.
- **Spacing Scale:** 4-pixel grid system (4, 8, 12, 16, 24, 32px).

---

This concludes my work as the UX Expert. This document provides a complete blueprint for the application's user interface.

The next logical step is to hand this specification and the PRD over to the **Architect**. Winston will use these documents to create the detailed **Fullstack Architecture Document**, which will define the technical implementation plan for both the frontend and the backend.