#!/usr/bin/env python3
"""
NanoChat Project Visualizer
Dashboard interactivo para explorar el proyecto nanochat
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Any
from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

app = FastAPI(title="NanoChat Visualizer")

# Configuración
PROJECT_ROOT = Path(__file__).parent
NANOCHAT_DIR = PROJECT_ROOT / "nanochat"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
TASKS_DIR = PROJECT_ROOT / "tasks"


def analyze_python_file(filepath: Path) -> Dict[str, Any]:
    """Analiza un archivo Python y extrae métricas básicas"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        total_lines = len(lines)
        code_lines = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        comment_lines = len([l for l in lines if l.strip().startswith('#')])
        
        # Contar imports, clases y funciones
        imports = len([l for l in lines if l.strip().startswith(('import ', 'from '))])
        classes = len([l for l in lines if l.strip().startswith('class ')])
        functions = len([l for l in lines if l.strip().startswith('def ')])
        
        # Extraer docstring si existe
        docstring = ""
        if '"""' in content:
            parts = content.split('"""')
            if len(parts) >= 3:
                docstring = parts[1].strip()
        
        return {
            "path": str(filepath.relative_to(PROJECT_ROOT)),
            "name": filepath.name,
            "total_lines": total_lines,
            "code_lines": code_lines,
            "comment_lines": comment_lines,
            "imports": imports,
            "classes": classes,
            "functions": functions,
            "docstring": docstring[:200] if docstring else "No docstring available",
            "size_kb": filepath.stat().st_size / 1024
        }
    except Exception as e:
        return {
            "path": str(filepath.relative_to(PROJECT_ROOT)),
            "name": filepath.name,
            "error": str(e)
        }


def get_project_structure() -> Dict[str, Any]:
    """Obtiene la estructura completa del proyecto"""
    structure = {
        "nanochat": [],
        "scripts": [],
        "tasks": [],
        "dev": [],
        "tests": []
    }
    
    # Analizar módulos principales
    if NANOCHAT_DIR.exists():
        for py_file in sorted(NANOCHAT_DIR.glob("*.py")):
            if py_file.name != "__init__.py":
                structure["nanochat"].append(analyze_python_file(py_file))
    
    # Analizar scripts
    if SCRIPTS_DIR.exists():
        for py_file in sorted(SCRIPTS_DIR.glob("*.py")):
            structure["scripts"].append(analyze_python_file(py_file))
    
    # Analizar tasks
    if TASKS_DIR.exists():
        for py_file in sorted(TASKS_DIR.glob("*.py")):
            structure["tasks"].append(analyze_python_file(py_file))
    
    # Analizar dev
    dev_dir = PROJECT_ROOT / "dev"
    if dev_dir.exists():
        for py_file in sorted(dev_dir.glob("*.py")):
            structure["dev"].append(analyze_python_file(py_file))
    
    # Analizar tests
    tests_dir = PROJECT_ROOT / "tests"
    if tests_dir.exists():
        for py_file in sorted(tests_dir.glob("*.py")):
            structure["tests"].append(analyze_python_file(py_file))
    
    return structure


def get_project_stats() -> Dict[str, Any]:
    """Calcula estadísticas generales del proyecto"""
    all_py_files = list(PROJECT_ROOT.glob("**/*.py"))
    
    total_lines = 0
    total_code_lines = 0
    total_functions = 0
    total_classes = 0
    
    for py_file in all_py_files:
        if "venv" in str(py_file) or ".venv" in str(py_file) or "target" in str(py_file):
            continue
        
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
            lines = content.split('\n')
            total_lines += len(lines)
            total_code_lines += len([l for l in lines if l.strip() and not l.strip().startswith('#')])
            total_functions += len([l for l in lines if l.strip().startswith('def ')])
            total_classes += len([l for l in lines if l.strip().startswith('class ')])
        except:
            continue
    
    return {
        "total_files": len(all_py_files),
        "total_lines": total_lines,
        "total_code_lines": total_code_lines,
        "total_functions": total_functions,
        "total_classes": total_classes,
        "modules": {
            "nanochat": len(list(NANOCHAT_DIR.glob("*.py"))) if NANOCHAT_DIR.exists() else 0,
            "scripts": len(list(SCRIPTS_DIR.glob("*.py"))) if SCRIPTS_DIR.exists() else 0,
            "tasks": len(list(TASKS_DIR.glob("*.py"))) if TASKS_DIR.exists() else 0,
        }
    }


@app.get("/", response_class=HTMLResponse)
async def root():
    """Página principal del dashboard"""
    html_content = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NanoChat Project Visualizer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 2rem;
            color: #333;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 3rem;
        }
        
        .header h1 {
            font-size: 3rem;
            margin-bottom: 0.5rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        
        .header p {
            font-size: 1.2rem;
            opacity: 0.9;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }
        
        .stat-card {
            background: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.15);
        }
        
        .stat-card h3 {
            color: #667eea;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.5rem;
        }
        
        .stat-card .value {
            font-size: 2.5rem;
            font-weight: bold;
            color: #333;
        }
        
        .modules-section {
            background: white;
            border-radius: 12px;
            padding: 2rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
        }
        
        .modules-section h2 {
            color: #667eea;
            margin-bottom: 1.5rem;
            font-size: 1.8rem;
        }
        
        .tabs {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
            border-bottom: 2px solid #e0e0e0;
            flex-wrap: wrap;
        }
        
        .tab {
            padding: 0.75rem 1.5rem;
            background: none;
            border: none;
            cursor: pointer;
            font-size: 1rem;
            color: #666;
            border-bottom: 3px solid transparent;
            transition: all 0.3s ease;
        }
        
        .tab:hover {
            color: #667eea;
        }
        
        .tab.active {
            color: #667eea;
            border-bottom-color: #667eea;
            font-weight: 600;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .file-list {
            display: grid;
            gap: 1rem;
        }
        
        .file-card {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 1.25rem;
            border-left: 4px solid #667eea;
            transition: all 0.3s ease;
        }
        
        .file-card:hover {
            background: #e9ecef;
            transform: translateX(5px);
        }
        
        .file-card h4 {
            color: #333;
            margin-bottom: 0.5rem;
            font-size: 1.1rem;
        }
        
        .file-card .file-path {
            color: #666;
            font-size: 0.85rem;
            font-family: 'Courier New', monospace;
            margin-bottom: 0.75rem;
        }
        
        .file-card .file-description {
            color: #555;
            font-size: 0.9rem;
            line-height: 1.5;
            margin-bottom: 0.75rem;
        }
        
        .file-metrics {
            display: flex;
            gap: 1.5rem;
            flex-wrap: wrap;
            font-size: 0.85rem;
            color: #666;
        }
        
        .metric {
            display: flex;
            align-items: center;
            gap: 0.3rem;
        }
        
        .metric-icon {
            color: #667eea;
        }
        
        .loading {
            text-align: center;
            padding: 3rem;
            color: white;
            font-size: 1.2rem;
        }
        
        .architecture-section {
            background: white;
            border-radius: 12px;
            padding: 2rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
        }
        
        .architecture-section h2 {
            color: #667eea;
            margin-bottom: 1.5rem;
            font-size: 1.8rem;
        }
        
        .architecture-diagram {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin-top: 1.5rem;
        }
        
        .component-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .component-box h3 {
            margin-bottom: 0.5rem;
            font-size: 1.1rem;
        }
        
        .component-box p {
            font-size: 0.85rem;
            opacity: 0.9;
        }
        
        @media (max-width: 768px) {
            body {
                padding: 1rem;
            }
            
            .header h1 {
                font-size: 2rem;
            }
            
            .stats-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 NanoChat Project Visualizer</h1>
            <p>Exploración interactiva del proyecto nanochat</p>
        </div>
        
        <div class="loading" id="loading">Cargando datos del proyecto...</div>
        
        <div id="content" style="display: none;">
            <div class="stats-grid" id="statsGrid"></div>
            
            <div class="architecture-section">
                <h2>📐 Arquitectura del Sistema</h2>
                <p style="margin-bottom: 1rem; color: #666;">
                    NanoChat es un sistema completo de LLM que incluye tokenización, entrenamiento, 
                    evaluación e inferencia en un solo codebase minimalista.
                </p>
                <div class="architecture-diagram">
                    <div class="component-box">
                        <h3>🔤 Tokenizer</h3>
                        <p>BPE tokenizer en Rust para máxima eficiencia</p>
                    </div>
                    <div class="component-box">
                        <h3>🧠 GPT Model</h3>
                        <p>Transformer neural network con arquitectura GPT</p>
                    </div>
                    <div class="component-box">
                        <h3>📚 Dataset</h3>
                        <p>Gestión de datos de entrenamiento distribuidos</p>
                    </div>
                    <div class="component-box">
                        <h3>⚡ Engine</h3>
                        <p>Inferencia eficiente con KV Cache</p>
                    </div>
                    <div class="component-box">
                        <h3>🎯 Training</h3>
                        <p>Base, Mid-training, SFT y RL</p>
                    </div>
                    <div class="component-box">
                        <h3>📊 Evaluation</h3>
                        <p>Métricas CORE, ARC, MMLU, GSM8K</p>
                    </div>
                </div>
            </div>
            
            <div class="modules-section">
                <h2>📦 Módulos del Proyecto</h2>
                <div class="tabs">
                    <button class="tab active" onclick="switchTab('nanochat')">Core (nanochat/)</button>
                    <button class="tab" onclick="switchTab('scripts')">Scripts</button>
                    <button class="tab" onclick="switchTab('tasks')">Tasks</button>
                    <button class="tab" onclick="switchTab('dev')">Dev</button>
                    <button class="tab" onclick="switchTab('tests')">Tests</button>
                </div>
                
                <div id="nanochat" class="tab-content active"></div>
                <div id="scripts" class="tab-content"></div>
                <div id="tasks" class="tab-content"></div>
                <div id="dev" class="tab-content"></div>
                <div id="tests" class="tab-content"></div>
            </div>
        </div>
    </div>
    
    <script>
        let projectData = null;
        
        async function loadData() {
            try {
                const [statsResponse, structureResponse] = await Promise.all([
                    fetch('/api/stats'),
                    fetch('/api/structure')
                ]);
                
                const stats = await statsResponse.json();
                const structure = await structureResponse.json();
                
                projectData = { stats, structure };
                
                renderStats(stats);
                renderStructure(structure);
                
                document.getElementById('loading').style.display = 'none';
                document.getElementById('content').style.display = 'block';
            } catch (error) {
                document.getElementById('loading').innerHTML = 
                    `<div style="color: #ff6b6b;">Error cargando datos: ${error.message}</div>`;
            }
        }
        
        function renderStats(stats) {
            const statsGrid = document.getElementById('statsGrid');
            statsGrid.innerHTML = `
                <div class="stat-card">
                    <h3>Archivos Python</h3>
                    <div class="value">${stats.total_files}</div>
                </div>
                <div class="stat-card">
                    <h3>Líneas Totales</h3>
                    <div class="value">${stats.total_lines.toLocaleString()}</div>
                </div>
                <div class="stat-card">
                    <h3>Líneas de Código</h3>
                    <div class="value">${stats.total_code_lines.toLocaleString()}</div>
                </div>
                <div class="stat-card">
                    <h3>Funciones</h3>
                    <div class="value">${stats.total_functions}</div>
                </div>
                <div class="stat-card">
                    <h3>Clases</h3>
                    <div class="value">${stats.total_classes}</div>
                </div>
                <div class="stat-card">
                    <h3>Módulos Core</h3>
                    <div class="value">${stats.modules.nanochat}</div>
                </div>
            `;
        }
        
        function renderStructure(structure) {
            for (const [category, files] of Object.entries(structure)) {
                const container = document.getElementById(category);
                if (!container) continue;
                
                if (files.length === 0) {
                    container.innerHTML = '<p style="color: #999;">No hay archivos en esta categoría</p>';
                    continue;
                }
                
                container.innerHTML = `
                    <div class="file-list">
                        ${files.map(file => `
                            <div class="file-card">
                                <h4>${file.name}</h4>
                                <div class="file-path">${file.path}</div>
                                <div class="file-description">${file.docstring || 'Sin descripción disponible'}</div>
                                <div class="file-metrics">
                                    <div class="metric">
                                        <span class="metric-icon">📄</span>
                                        <span>${file.total_lines} líneas</span>
                                    </div>
                                    <div class="metric">
                                        <span class="metric-icon">💻</span>
                                        <span>${file.code_lines} código</span>
                                    </div>
                                    <div class="metric">
                                        <span class="metric-icon">🔧</span>
                                        <span>${file.functions} funciones</span>
                                    </div>
                                    <div class="metric">
                                        <span class="metric-icon">📦</span>
                                        <span>${file.classes} clases</span>
                                    </div>
                                    <div class="metric">
                                        <span class="metric-icon">📥</span>
                                        <span>${file.imports} imports</span>
                                    </div>
                                    <div class="metric">
                                        <span class="metric-icon">💾</span>
                                        <span>${file.size_kb.toFixed(1)} KB</span>
                                    </div>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                `;
            }
        }
        
        function switchTab(tabName) {
            // Actualizar tabs
            document.querySelectorAll('.tab').forEach(tab => {
                tab.classList.remove('active');
            });
            event.target.classList.add('active');
            
            // Actualizar contenido
            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.remove('active');
            });
            document.getElementById(tabName).classList.add('active');
        }
        
        // Cargar datos al iniciar
        loadData();
    </script>
</body>
</html>
    """
    return HTMLResponse(content=html_content)


@app.get("/api/stats")
async def get_stats():
    """API endpoint para obtener estadísticas del proyecto"""
    return JSONResponse(get_project_stats())


@app.get("/api/structure")
async def get_structure():
    """API endpoint para obtener la estructura del proyecto"""
    return JSONResponse(get_project_structure())


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "message": "NanoChat Visualizer is running"}


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 NanoChat Project Visualizer")
    print("=" * 60)
    print("\n📊 Iniciando servidor de visualización...")
    print("\n🌐 Accede al dashboard en:")
    print("   http://localhost:8888")
    print("\n💡 Presiona Ctrl+C para detener el servidor\n")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8888, log_level="info")
