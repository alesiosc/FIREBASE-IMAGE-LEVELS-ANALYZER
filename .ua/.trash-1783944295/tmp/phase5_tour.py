#!/usr/bin/env python3
"""Phase 5: Tour — build a guided learning tour of the codebase."""
import json
import os

PROJECT_ROOT = "D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)"
UA_DIR = os.path.join(PROJECT_ROOT, ".ua")

with open(os.path.join(UA_DIR, "intermediate", "assembled-graph.json")) as f:
    g = json.load(f)

with open(os.path.join(UA_DIR, "intermediate", "layers.json")) as f:
    layers = json.load(f)

# Build node lookup
nodes_by_id = {n["id"]: n for n in g["nodes"]}

# Build layers lookup
layers_by_id = {l["id"]: l for l in layers}

# All file-level node IDs
file_types = {"file", "config", "document", "service", "pipeline", "table", "schema", "resource", "endpoint"}
all_node_ids = {n["id"] for n in g["nodes"] if n["type"] in file_types}

# Identify key files for the tour
def find_node_by_path(path_pattern):
    for nid in all_node_ids:
        if path_pattern in nid:
            return nid
    return None

# Build tour steps
tour = []

# Step 1: Project Overview
step1_node_ids = []
for nid in all_node_ids:
    fp = nodes_by_id.get(nid, {}).get("filePath", "")
    if fp == "0-READ - DO_NOT_CHANGE.md" or fp == "README_ME_FIRST.md" or fp == "CURRENT_SESSION_STATUS.md":
        step1_node_ids.append(nid)
# Add README files
for fp_candidate in ["docs/project_brief.md", "docs_new/prd.md"]:
    nid = find_node_by_path(fp_candidate)
    if nid:
        step1_node_ids.append(nid)
# Add docs_new/architecture.md
arch_nid = find_node_by_path("docs_new/architecture.md")
if arch_nid:
    step1_node_ids.append(arch_nid)

tour.append({
    "order": 1,
    "title": "Project Overview",
    "description": "Start here to understand the project's purpose: a tool for analyzing trading chart images to extract and manage price levels. These documents explain the overall architecture, product requirements, and current session status.",
    "nodeIds": step1_node_ids[:5]  # Limit to 5
})

# Step 2: Backend Entry Point
be_main = find_node_by_path("packages/analysis-service/main.py")
be_node_ids = []
if be_main:
    be_node_ids.append(be_main)
# Add run_server.py
run_srv = find_node_by_path("packages/analysis-service/run_server.py")
if run_srv:
    be_node_ids.append(run_srv)

tour.append({
    "order": 2,
    "title": "Backend API Entry Point",
    "description": "The FastAPI backend server. Main entry point that initializes the application, configures routes, and coordinates the analysis pipeline. The server exposes REST endpoints for image upload, OCR processing, and level data retrieval.",
    "nodeIds": be_node_ids
})

# Step 3: Backend Services
svc_ids = []
for svc in ["services/database_service.py", "services/image_service.py", "services/grouping_service.py", "services/analysis_service.py"]:
    nid = find_node_by_path(f"packages/analysis-service/{svc}")
    if nid:
        svc_ids.append(nid)

tour.append({
    "order": 3,
    "title": "Backend Service Modules",
    "description": "Core service layer implementing the domain logic. image_service.py handles OCR extraction of price levels from chart images, database_service.py manages SQLite persistence, grouping_service.py organizes levels into logical groups, and analysis_service.py orchestrates the full analysis pipeline.",
    "nodeIds": svc_ids
})

# Step 4: Frontend Entry Point
fe_ids = []
for fe in ["packages/ui-app/src/index.js", "packages/ui-app/src/App.js", "packages/ui-app/src/App.css"]:
    nid = find_node_by_path(fe)
    if nid:
        fe_ids.append(nid)

tour.append({
    "order": 4,
    "title": "Frontend Application Entry Point",
    "description": "React-based user interface. index.js bootstraps the application, App.js sets up main layout and routing, and App.css provides styling. The UI allows users to upload chart images, view extracted levels, and filter/group results.",
    "nodeIds": fe_ids
})

# Step 5: Frontend Components
comp_ids = []
for comp in ["packages/ui-app/src/components/AdvancedLevelFilter.js", "packages/ui-app/src/components/GroupFilter.js"]:
    nid = find_node_by_path(comp)
    if nid:
        comp_ids.append(nid)
# Also check ui-app/src/components/ImageUpload.js
img_upload = find_node_by_path("ui-app/src/components/ImageUpload.js")
if img_upload:
    comp_ids.append(img_upload)

tour.append({
    "order": 5,
    "title": "Frontend UI Components",
    "description": "Reusable React components powering the user interface. AdvancedLevelFilter provides detailed filtering of price levels, GroupFilter organizes levels by logical groups, and ImageUpload handles chart image upload to the backend.",
    "nodeIds": comp_ids
})

# Step 6: Test Coverage
test_ids = []
for test_file in ["packages/analysis-service/tests/test_main.py",
                   "packages/analysis-service/tests/test_image_service.py",
                   "packages/analysis-service/tests/test_database_service.py",
                   "packages/analysis-service/tests/test_grouping_service.py",
                   "packages/ui-app/src/App.test.js",
                   "packages/ui-app/src/components/AdvancedLevelFilter.test.js"]:
    nid = find_node_by_path(test_file)
    if nid:
        test_ids.append(nid)

tour.append({
    "order": 6,
    "title": "Test Suite",
    "description": "Comprehensive test coverage for both backend (Python pytest) and frontend (React Testing Library). Tests validate OCR processing, database operations, level grouping logic, API endpoints, and UI component behavior.",
    "nodeIds": test_ids[:5]
})

# Step 7: Project Configuration & Scripts
cfg_ids = []
for cfg in ["package.json", "requirements.txt"]:
    nid = find_node_by_path(cfg)
    if nid:
        cfg_ids.append(nid)
# Add start scripts
for script in ["start_server.bat", "start_ui.bat", "start_both.bat"]:
    nid = find_node_by_path(script)
    if nid:
        cfg_ids.append(nid)

tour.append({
    "order": 7,
    "title": "Configuration & Startup Scripts",
    "description": "Project configuration and run scripts. package.json defines the project metadata, requirements.txt lists Python dependencies, and .bat/.ps1 scripts simplify starting the backend server, frontend UI, or both together.",
    "nodeIds": cfg_ids
})

# Step 8: Auxiliary Scripts
aux_ids = []
for script in ["_start_backend.py", "process_all_images.py", "run_tests.py"]:
    nid = find_node_by_path(script)
    if nid:
        aux_ids.append(nid)

tour.append({
    "order": 8,
    "title": "Utility & Automation Scripts",
    "description": "Supporting Python scripts for batch processing images, running test suites, and starting backend services for development and debugging workflows.",
    "nodeIds": aux_ids
})

# Step 9: Documentation
doc_ids = []
for doc in ["docs_new/prd.md", "docs_new/architecture.md", "docs_new/front-end-spec.md"]:
    nid = find_node_by_path(doc)
    if nid:
        doc_ids.append(nid)
# Add some root docs
for root_doc in ["11-CHANGELOG.md", "REAL_WORLD_TESTING_GUIDE.md", "ENHANCED_UI_README.md"]:
    nid = find_node_by_path(root_doc)
    if nid:
        doc_ids.append(nid)

tour.append({
    "order": 9,
    "title": "Documentation & References",
    "description": "Project documentation covering architecture decisions, product requirements, frontend specifications, changelogs, and testing guides. These provide context for understanding design choices and system behavior.",
    "nodeIds": doc_ids[:5]
})

# Step 10: BMAD AI Framework
bmad_ids = []
for bmad in [".bmad-core/agents/architect.md", ".bmad-core/agents/dev.md", ".bmad-core/agents/bmad-master.md"]:
    nid = find_node_by_path(bmad)
    if nid:
        bmad_ids.append(nid)
bmad_core = find_node_by_path(".bmad-core/core-config.yaml")
if bmad_core:
    bmad_ids.append(bmad_core)
bmad_guide = find_node_by_path(".bmad-core/user-guide.md")
if bmad_guide:
    bmad_ids.append(bmad_guide)

tour.append({
    "order": 10,
    "title": "BMAD AI Development Framework",
    "description": "The BMAD (Bootstrap My AI Development) methodology framework integrated into this project. Includes AI agent definitions (architect, developer, PM, QA), workflow templates, checklists, and task specifications that guide AI-assisted development.",
    "nodeIds": bmad_ids[:5]
})

# Validate: drop any nodeIds not in the node set
for step in tour:
    step["nodeIds"] = [nid for nid in step["nodeIds"] if nid in all_node_ids]

# Write output
output_path = os.path.join(UA_DIR, "intermediate", "tour.json")
with open(output_path, "w") as f:
    json.dump(tour, f, indent=2)

print(f"Tour steps generated: {len(tour)}")
for step in tour:
    print(f"  Step {step['order']}: {step['title']} ({len(step['nodeIds'])} nodes)")
print(f"\nWritten to: {output_path}")
