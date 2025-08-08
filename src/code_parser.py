import os
import ast
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
import git
import json
import tempfile

# Try to import GCP dependencies, but don't fail if they're not available
try:
    from google.cloud import aiplatform
    GCP_AVAILABLE = True
except ImportError:
    GCP_AVAILABLE = False
    print("Warning: GCP Vertex AI not available. AI enhancement will be disabled.")

class CodeParser:
    def __init__(self):
        """Initialize the code parser with GCP Vertex AI"""
        self.ai_client = None
        self._initialize_ai_client()
    
    def _initialize_ai_client(self):
        """Initialize GCP Vertex AI client"""
        if GCP_AVAILABLE:
            try:
                aiplatform.init(project='your-gcp-project-id')
                self.ai_client = aiplatform
            except Exception as e:
                print(f"Warning: GCP Vertex AI not configured: {e}")
        else:
            print("GCP Vertex AI not available - running in local mode")
    
    async def parse_directory(self, directory_path: str) -> Dict[str, Any]:
        """Parse all code files in a directory"""
        parsed_data = {
            "project_structure": {},
            "functions": [],
            "classes": [],
            "endpoints": [],
            "dependencies": [],
            "language": "unknown"
        }
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                if self._is_code_file(file):
                    file_path = os.path.join(root, file)
                    file_data = await self._parse_file(file_path)
                    if file_data:
                        parsed_data["functions"].extend(file_data.get("functions", []))
                        parsed_data["classes"].extend(file_data.get("classes", []))
                        parsed_data["endpoints"].extend(file_data.get("endpoints", []))
                        parsed_data["dependencies"].extend(file_data.get("dependencies", []))
        
        # Use AI to analyze and enhance the parsed data
        enhanced_data = await self._enhance_with_ai(parsed_data)
        return enhanced_data
    
    async def parse_git_repository(self, git_url: str, branch: str = "main") -> Dict[str, Any]:
        """Clone and parse a Git repository"""
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                # Clone the repository
                repo = git.Repo.clone_from(git_url, temp_dir, branch=branch)
                return await self.parse_directory(temp_dir)
            except Exception as e:
                raise Exception(f"Failed to clone repository: {e}")
    
    def _is_code_file(self, filename: str) -> bool:
        """Check if a file is a code file"""
        code_extensions = {
            '.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.php', 
            '.rb', '.go', '.rs', '.swift', '.kt', '.scala'
        }
        return Path(filename).suffix.lower() in code_extensions
    
    async def _parse_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Parse a single code file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.py':
                return await self._parse_python_file(content, file_path)
            elif file_ext in ['.js', '.ts']:
                return await self._parse_javascript_file(content, file_path)
            elif file_ext == '.java':
                return await self._parse_java_file(content, file_path)
            else:
                return await self._parse_generic_file(content, file_path)
        
        except Exception as e:
            print(f"Error parsing file {file_path}: {e}")
            return None
    
    async def _parse_python_file(self, content: str, file_path: str) -> Dict[str, Any]:
        """Parse Python file using AST"""
        try:
            tree = ast.parse(content)
            functions = []
            classes = []
            endpoints = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "file": file_path,
                        "line": node.lineno,
                        "args": [arg.arg for arg in node.args.args],
                        "docstring": ast.get_docstring(node) or ""
                    })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        "name": node.name,
                        "file": file_path,
                        "line": node.lineno,
                        "methods": [n.name for n in node.body if isinstance(n, ast.FunctionDef)],
                        "docstring": ast.get_docstring(node) or ""
                    })
            
            return {
                "functions": functions,
                "classes": classes,
                "endpoints": endpoints,
                "dependencies": self._extract_python_dependencies(content)
            }
        except Exception as e:
            print(f"Error parsing Python file {file_path}: {e}")
            return {}
    
    async def _parse_javascript_file(self, content: str, file_path: str) -> Dict[str, Any]:
        """Parse JavaScript/TypeScript file"""
        functions = []
        classes = []
        endpoints = []
        
        # Simple regex-based parsing for JS/TS
        import re
        
        # Find function definitions
        function_pattern = r'(?:function\s+(\w+)|(\w+)\s*[:=]\s*function|(\w+)\s*[:=]\s*\([^)]*\)\s*=>)'
        for match in re.finditer(function_pattern, content):
            func_name = match.group(1) or match.group(2) or match.group(3)
            if func_name:
                functions.append({
                    "name": func_name,
                    "file": file_path,
                    "line": content[:match.start()].count('\n') + 1,
                    "args": [],
                    "docstring": ""
                })
        
        # Find class definitions
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content):
            class_name = match.group(1)
            classes.append({
                "name": class_name,
                "file": file_path,
                "line": content[:match.start()].count('\n') + 1,
                "methods": [],
                "docstring": ""
            })
        
        return {
            "functions": functions,
            "classes": classes,
            "endpoints": endpoints,
            "dependencies": self._extract_js_dependencies(content)
        }
    
    async def _parse_java_file(self, content: str, file_path: str) -> Dict[str, Any]:
        """Parse Java file"""
        functions = []
        classes = []
        endpoints = []
        
        import re
        
        # Find method definitions
        method_pattern = r'(?:public|private|protected)?\s*(?:static\s+)?(?:final\s+)?[\w<>\[\]]+\s+(\w+)\s*\([^)]*\)'
        for match in re.finditer(method_pattern, content):
            method_name = match.group(1)
            if method_name and not method_name in ['if', 'for', 'while', 'switch']:
                functions.append({
                    "name": method_name,
                    "file": file_path,
                    "line": content[:match.start()].count('\n') + 1,
                    "args": [],
                    "docstring": ""
                })
        
        # Find class definitions
        class_pattern = r'class\s+(\w+)'
        for match in re.finditer(class_pattern, content):
            class_name = match.group(1)
            classes.append({
                "name": class_name,
                "file": file_path,
                "line": content[:match.start()].count('\n') + 1,
                "methods": [],
                "docstring": ""
            })
        
        return {
            "functions": functions,
            "classes": classes,
            "endpoints": endpoints,
            "dependencies": self._extract_java_dependencies(content)
        }
    
    async def _parse_generic_file(self, content: str, file_path: str) -> Dict[str, Any]:
        """Parse generic code file"""
        return {
            "functions": [],
            "classes": [],
            "endpoints": [],
            "dependencies": []
        }
    
    def _extract_python_dependencies(self, content: str) -> List[str]:
        """Extract Python dependencies from import statements"""
        dependencies = []
        import re
        
        # Find import statements
        import_pattern = r'^(?:from\s+(\w+)|import\s+(\w+))'
        for line in content.split('\n'):
            match = re.match(import_pattern, line.strip())
            if match:
                dep = match.group(1) or match.group(2)
                if dep and dep not in ['os', 'sys', 'json', 're', 'pathlib']:
                    dependencies.append(dep)
        
        return dependencies
    
    def _extract_js_dependencies(self, content: str) -> List[str]:
        """Extract JavaScript dependencies"""
        dependencies = []
        import re
        
        # Find require statements
        require_pattern = r"require\(['\"]([^'\"]+)['\"]\)"
        for match in re.finditer(require_pattern, content):
            dependencies.append(match.group(1))
        
        # Find import statements
        import_pattern = r"import\s+(?:.*\s+from\s+)?['\"]([^'\"]+)['\"]"
        for match in re.finditer(import_pattern, content):
            dependencies.append(match.group(1))
        
        return dependencies
    
    def _extract_java_dependencies(self, content: str) -> List[str]:
        """Extract Java dependencies"""
        dependencies = []
        import re
        
        # Find import statements
        import_pattern = r'import\s+([\w.]+);'
        for match in re.finditer(import_pattern, content):
            dependencies.append(match.group(1))
        
        return dependencies
    
    async def _enhance_with_ai(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use AI to enhance the parsed data and identify potential API endpoints"""
        if not GCP_AVAILABLE or not self.ai_client:
            # Fallback: Create basic endpoints from functions and classes
            print("Using fallback endpoint generation (GCP Vertex AI not available)")
            return self._create_fallback_endpoints(parsed_data)
        
        try:
            # Prepare prompt for AI analysis
            prompt = self._create_ai_prompt(parsed_data)
            
            # Call Vertex AI
            response = await self._call_vertex_ai(prompt)
            
            # Parse AI response and enhance data
            enhanced_data = self._parse_ai_response(response, parsed_data)
            return enhanced_data
        
        except Exception as e:
            print(f"AI enhancement failed: {e}")
            return self._create_fallback_endpoints(parsed_data)
    
    def _create_fallback_endpoints(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create basic endpoints when AI is not available"""
        endpoints = []
        
        # Create endpoints from functions
        for func in parsed_data.get('functions', []):
            if func.get('name') and not func['name'].startswith('_'):
                endpoint = {
                    "name": func['name'],
                    "method": "GET" if func['name'].startswith('get') else "POST",
                    "path": f"/api/{func['name']}",
                    "input_params": func.get('args', []),
                    "output_type": "json",
                    "description": f"Endpoint for {func['name']} function"
                }
                endpoints.append(endpoint)
        
        # Create endpoints from classes
        for cls in parsed_data.get('classes', []):
            if cls.get('name') and not cls['name'].startswith('_'):
                # Create CRUD endpoints for classes
                base_path = f"/api/{cls['name'].lower()}"
                for method in ['GET', 'POST', 'PUT', 'DELETE']:
                    endpoint = {
                        "name": f"{cls['name']}_{method.lower()}",
                        "method": method,
                        "path": base_path,
                        "input_params": [],
                        "output_type": "json",
                        "description": f"{method} operation for {cls['name']} class"
                    }
                    endpoints.append(endpoint)
        
        parsed_data["endpoints"] = endpoints
        return parsed_data
    
    def _create_ai_prompt(self, parsed_data: Dict[str, Any]) -> str:
        """Create a prompt for AI analysis"""
        prompt = f"""
        Analyze the following code structure and identify potential API endpoints:
        
        Functions: {json.dumps(parsed_data['functions'], indent=2)}
        Classes: {json.dumps(parsed_data['classes'], indent=2)}
        Dependencies: {parsed_data['dependencies']}
        
        Please identify:
        1. Functions that could be exposed as API endpoints
        2. Input parameters and their types
        3. Return values and their types
        4. Authentication requirements
        5. HTTP methods (GET, POST, PUT, DELETE)
        6. URL paths for each endpoint
        
        Return the analysis in JSON format.
        """
        return prompt
    
    async def _call_vertex_ai(self, prompt: str) -> str:
        """Call GCP Vertex AI for analysis"""
        # This is a placeholder - implement actual Vertex AI call
        # For now, return a mock response
        return json.dumps({
            "endpoints": [
                {
                    "name": "get_data",
                    "method": "GET",
                    "path": "/api/data",
                    "input_params": [],
                    "output_type": "json",
                    "description": "Retrieve data from the system"
                }
            ]
        })
    
    def _parse_ai_response(self, response: str, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse AI response and enhance the parsed data"""
        try:
            ai_data = json.loads(response)
            parsed_data["endpoints"] = ai_data.get("endpoints", [])
            return parsed_data
        except Exception as e:
            print(f"Failed to parse AI response: {e}")
            return parsed_data
