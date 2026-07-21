#!/usr/bin/env python3
"""Phase 4: Architecture — identify architectural layers from the assembled graph."""
import json
import os

PROJECT_ROOT = "D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)"
UA_DIR = os.path.join(PROJECT_ROOT, ".ua")

with open(os.path.join(UA_DIR, "intermediate", "assembled-graph.json")) as f:
    g = json.load(f)

# Build set of all node IDs
all_node_ids = {n["id"] for n in g["nodes"]}
# File-level node types
file_types = {"file", "config", "document", "service", "pipeline", "table", "schema", "resource", "endpoint"}
file_nodes = [n for n in g["nodes"] if n["type"] in file_types]

def node_id_for(fp, ntype="file"):
    """Produce a standard node ID for a file path and type."""
    return f"{ntype}:{fp}"

def fp_in_layer(filepath, prefix):
    """Check if a filepath belongs in a layer based on directory prefix."""
    return filepath.startswith(prefix)

# Identify all node IDs per layer
layers_config = []

# Layer 1: Backend API (FastAPI service)
backend_api_ids = []
backend_test_ids = []
frontend_app_ids = []
frontend_test_ids = []
frontend_component_ids = []
legacy_ui_ids = []
docs_ids = []
config_ids = []
scripts_ids = []
bmad_ids = []
backup_ids = []
root_md_ids = []
root_level_files = []

for n in file_nodes:
    fp = n.get("filePath", "")
    nid = n["id"]
    ntype = n["type"]
    
    if fp.startswith("packages/analysis-service/"):
        if "/tests/" in fp:
            backend_test_ids.append(nid)
        else:
            backend_api_ids.append(nid)
    elif fp.startswith("packages/ui-app/"):
        if fp.endswith(".test.js"):
            frontend_test_ids.append(nid)
        elif "/components/" in fp:
            frontend_component_ids.append(nid)
        else:
            frontend_app_ids.append(nid)
    elif fp.startswith("ui-app/"):
        legacy_ui_ids.append(nid)
    elif fp.startswith(".bmad-core/") or fp.startswith(".iflow/"):
        bmad_ids.append(nid)
    elif fp.startswith("backup_"):
        backup_ids.append(nid)
    elif fp.startswith("docs/") or fp.startswith("docs_new/"):
        docs_ids.append(nid)
    elif fp.startswith("graphify-out/"):
        docs_ids.append(nid)
    elif ntype == "config" or fp.endswith(".json") or fp.endswith(".yaml") or fp.endswith(".yml") or fp == "package.json" or fp == "requirements.txt":
        config_ids.append(nid)
    elif ntype == "document":
        # Root-level markdown docs
        if not "/" in fp and (fp.endswith(".md") or fp.endswith(".txt")):
            root_md_ids.append(nid)
        else:
            docs_ids.append(nid)
    elif fp.endswith(".bat") or fp.endswith(".ps1") or fp.endswith(".py") and not "/" in fp:
        # Root-level scripts
        if fp in ("_start_backend.py", "process_all_images.py", "test_*.py", "simple_test.py", "direct_test.py", "corrected_test.py", "run_tests.py", "test_api.py", "test_api_connectivity.py", "test_api_connectivity_fixed.py", "simple_server_test.py", "test_doctr.py", "test_paddle.py", "test_ocr_parsing.py", "test_es_nq_detection.py", "test_conversion_logic.py", "simple_conversion_test.py", "test_specific_case.py", "test_slider_range.js", "test_ticker_api.py", "test_2column_table_ocr.py", "test_detect_ticker_sections.py", "test_tesseract_table_sectioning.py", "test_visual_analysis.py", "test_fixes.py", "fix_layout.py", "remove_duplicate.py", "update_function.py", "convert_to_ico.py", "test_backend_dependencies.py", "test_ocr.py", "test_full_flow.py"):
            scripts_ids.append(nid)
        else:
            scripts_ids.append(nid)
    elif fp.startswith(".ua/"):
        pass  # Skip internal files
    else:
        root_level_files.append(nid)

# Actually, let's be more precise: categorize by actual path patterns
# Clear the lists and redo properly
layer_map = {
    "layer:backend-api": {
        "name": "Backend API Service",
        "description": "FastAPI backend providing REST endpoints for image analysis, OCR processing, and level extraction.",
        "nodeIds": set()
    },
    "layer:backend-tests": {
        "name": "Backend Tests",
        "description": "Unit and integration tests for the backend API service modules.",
        "nodeIds": set()
    },
    "layer:backend-services": {
        "name": "Backend Service Modules",
        "description": "Core backend service modules handling image processing, database operations, level grouping and analysis logic.",
        "nodeIds": set()
    },
    "layer:frontend-application": {
        "name": "Frontend Application",
        "description": "React-based UI application providing the user interface for image upload, level analysis visualization and management.",
        "nodeIds": set()
    },
    "layer:frontend-components": {
        "name": "Frontend Components",
        "description": "Reusable React components used within the frontend application, including level filters and image upload widgets.",
        "nodeIds": set()
    },
    "layer:frontend-tests": {
        "name": "Frontend Tests",
        "description": "Test files for frontend React components and application logic.",
        "nodeIds": set()
    },
    "layer:legacy-ui": {
        "name": "Legacy UI (ui-app)",
        "description": "Previous version(s) of the React UI application, maintained for reference and fallback.",
        "nodeIds": set()
    },
    "layer:project-configuration": {
        "name": "Project Configuration",
        "description": "Project-level configuration files including package manifests, workspace settings, and tool configurations.",
        "nodeIds": set()
    },
    "layer:scripts-and-utilities": {
        "name": "Scripts & Utilities",
        "description": "Root-level utility scripts, test scripts, automation scripts and CLI tools for running and testing the application.",
        "nodeIds": set()
    },
    "layer:documentation": {
        "name": "Documentation",
        "description": "Project documentation including architecture docs, PRD, user guides, changelogs, and session notes.",
        "nodeIds": set()
    },
    "layer:bmad-framework": {
        "name": "BMAD AI Framework",
        "description": "AI agent definitions, workflows, checklists, templates, and task specifications for the BMad (Bootstrap My AI Development) methodology.",
        "nodeIds": set()
    },
    "layer:backups": {
        "name": "Backups",
        "description": "Automated backup copies of source code made before significant refactoring operations.",
        "nodeIds": set()
    }
}

all_layer_node_ids = set()

for n in file_nodes:
    fp = n.get("filePath", "")
    nid = n["id"]
    ntype = n["type"]
    
    added = False
    
    # Backend service modules
    if fp.startswith("packages/analysis-service/services/"):
        layer_map["layer:backend-services"]["nodeIds"].add(nid)
        added = True
    # Backend API main + support
    elif fp == "packages/analysis-service/main.py" or fp == "packages/analysis-service/run_server.py" or fp == "packages/analysis-service/VERIFY_AFTER_UPLOAD.py":
        layer_map["layer:backend-api"]["nodeIds"].add(nid)
        added = True
    elif fp.startswith("packages/analysis-service/") and "/tests/" in fp:
        layer_map["layer:backend-tests"]["nodeIds"].add(nid)
        added = True
    elif fp.startswith("packages/analysis-service/"):
        # Other analysis-service files (debug, test scripts)
        if "debug" in fp or "test" in fp.lower() or "tmp_" in fp or "temp_" in fp or "simple_" in fp or "upload_" in fp or "minimal_" in fp or "direct_app" in fp:
            layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)
        else:
            layer_map["layer:backend-api"]["nodeIds"].add(nid)
        added = True
    
    # Frontend
    elif fp.startswith("packages/ui-app/"):
        if fp.endswith(".test.js") or "test" in fp.lower():
            layer_map["layer:frontend-tests"]["nodeIds"].add(nid)
        elif "/components/" in fp:
            layer_map["layer:frontend-components"]["nodeIds"].add(nid)
        elif fp == "packages/ui-app/src/index.js" or fp == "packages/ui-app/src/index.css" or fp == "packages/ui-app/src/App.js" or fp == "packages/ui-app/src/App.css" or fp == "packages/ui-app/src/reportWebVitals.js" or fp == "packages/ui-app/src/setupTests.js" or fp == "packages/ui-app/src/App_enhanced.js" or fp == "packages/ui-app/src/App_enhanced.css" or fp == "packages/ui-app/src/App_simple_enhanced.js" or fp == "packages/ui-app/src/styling.test.js":
            layer_map["layer:frontend-application"]["nodeIds"].add(nid)
        elif fp.startswith("packages/ui-app/public/"):
            layer_map["layer:frontend-application"]["nodeIds"].add(nid)
        else:
            layer_map["layer:frontend-application"]["nodeIds"].add(nid)
        added = True
    
    # Legacy UI
    elif fp.startswith("ui-app/"):
        if "test" in fp.lower():
            layer_map["layer:frontend-tests"]["nodeIds"].add(nid)
        elif "/components/" in fp:
            layer_map["layer:frontend-components"]["nodeIds"].add(nid)
        else:
            layer_map["layer:legacy-ui"]["nodeIds"].add(nid)
        added = True
    
    # BMAD Framework
    elif fp.startswith(".bmad-core/") or fp.startswith(".iflow/"):
        if ntype == "config":
            layer_map["layer:project-configuration"]["nodeIds"].add(nid)
        else:
            layer_map["layer:bmad-framework"]["nodeIds"].add(nid)
        added = True
    
    # Backups
    elif fp.startswith("backup_"):
        layer_map["layer:backups"]["nodeIds"].add(nid)
        added = True
    
    # Documentation
    elif fp.startswith("docs/") or fp.startswith("docs_new/") or fp.startswith("graphify-out/"):
        layer_map["layer:documentation"]["nodeIds"].add(nid)
        added = True
    
    # Project Configuration
    elif ntype == "config" or fp in ("package.json", "package-lock.json", "requirements.txt", ".gitignore", ".understandignore") or fp.endswith(".code-workspace") or fp == "desktop.ini" or fp == "search_scenario_templates.json":
        layer_map["layer:project-configuration"]["nodeIds"].add(nid)
        added = True
    
    # Scripts and utilities
    elif fp.endswith(".bat") or fp.endswith(".ps1") or fp.endswith(".exe") or fp in ("Project_Summary", "application.log", "image_diff.txt", "New Text Document.txt"):
        if fp == "acli.exe":
            layer_map["layer:project-configuration"]["nodeIds"].add(nid)
        else:
            layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)
        added = True
    
    elif fp.endswith(".py") and "/" not in fp:
        layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)
        added = True
    
    elif fp.endswith(".js") and "/" not in fp:
        layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)
        added = True
    
    # Root-level documentation
    elif ntype == "document" or ntype == "file" and fp.endswith(".md"):
        layer_map["layer:documentation"]["nodeIds"].add(nid)
        added = True
    
    # Catch-all
    if not added:
        if ntype == "config":
            layer_map["layer:project-configuration"]["nodeIds"].add(nid)
        elif ntype == "document":
            layer_map["layer:documentation"]["nodeIds"].add(nid)
        elif ntype == "file":
            layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)
        else:
            layer_map["layer:scripts-and-utilities"]["nodeIds"].add(nid)

# Drop dangling refs (entries that don't exist in the node set)
for layer_key in layer_map:
    layer_map[layer_key]["nodeIds"] = sorted([
        nid for nid in layer_map[layer_key]["nodeIds"] if nid in all_node_ids
    ])

# Build final layers array
layers = []
for layer_key, layer_data in layer_map.items():
    layers.append({
        "id": layer_key,
        "name": layer_data["name"],
        "description": layer_data["description"],
        "nodeIds": layer_data["nodeIds"]
    })

# Verify: every file-level node should be in at least one layer
assigned = set()
for l in layers:
    for nid in l["nodeIds"]:
        assigned.add(nid)

unassigned = [n for n in file_nodes if n["id"] not in assigned]
if unassigned:
    print(f"WARNING: {len(unassigned)} file-level nodes not assigned to any layer:")
    for n in unassigned:
        print(f"  {n['id']} ({n.get('filePath','')})")

# Write output
output_path = os.path.join(UA_DIR, "intermediate", "layers.json")
with open(output_path, "w") as f:
    json.dump(layers, f, indent=2)

# Summary
print(f"Layers identified: {len(layers)}")
for l in layers:
    print(f"  {l['id']}: {len(l['nodeIds'])} nodes")
print(f"\nTotal assigned nodes: {len(assigned)}")
print(f"Total unassigned: {len(unassigned)}")
print(f"\nWritten to: {output_path}")
