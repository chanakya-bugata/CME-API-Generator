import json
import yaml
from typing import Dict, List, Any, Optional
import asyncio
from pathlib import Path
import tempfile
import os

class APIGenerator:
    def __init__(self):
        """Initialize the API generator"""
        self.base_path = "/api/v1"
    
    async def generate_api(self, parsed_data: Dict[str, Any], project_name: str) -> Dict[str, Any]:
        """Generate API specification from parsed code data"""
        api_spec = {
            "openapi": "3.0.0",
            "info": {
                "title": f"{project_name} API",
                "version": "1.0.0",
                "description": f"Auto-generated API for {project_name}",
                "contact": {
                    "name": "AI-Powered API Generator",
                    "email": "support@example.com"
                }
            },
            "servers": [
                {
                    "url": "https://api.example.com",
                    "description": "Production server"
                },
                {
                    "url": "http://localhost:8000",
                    "description": "Development server"
                }
            ],
            "paths": {},
            "components": {
                "schemas": {},
                "securitySchemes": {
                    "bearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    },
                    "apiKeyAuth": {
                        "type": "apiKey",
                        "in": "header",
                        "name": "X-API-Key"
                    }
                }
            },
            "security": [
                {
                    "bearerAuth": []
                }
            ]
        }
        
        # Generate endpoints from parsed data
        endpoints = await self._generate_endpoints(parsed_data)
        api_spec["paths"] = endpoints["paths"]
        api_spec["components"]["schemas"] = endpoints["schemas"]
        
        return api_spec
    
    async def _generate_endpoints(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate API endpoints from parsed code data"""
        paths = {}
        schemas = {}
        
        # Process functions as potential endpoints
        for func in parsed_data.get("functions", []):
            endpoint = await self._function_to_endpoint(func)
            if endpoint:
                paths[endpoint["path"]] = endpoint["methods"]
                if endpoint.get("schemas"):
                    schemas.update(endpoint["schemas"])
        
        # Process classes as potential endpoints
        for cls in parsed_data.get("classes", []):
            class_endpoints = await self._class_to_endpoints(cls)
            for endpoint in class_endpoints:
                paths[endpoint["path"]] = endpoint["methods"]
                if endpoint.get("schemas"):
                    schemas.update(endpoint["schemas"])
        
        # Process AI-identified endpoints
        for endpoint in parsed_data.get("endpoints", []):
            ai_endpoint = await self._ai_endpoint_to_spec(endpoint)
            if ai_endpoint:
                paths[ai_endpoint["path"]] = ai_endpoint["methods"]
                if ai_endpoint.get("schemas"):
                    schemas.update(ai_endpoint["schemas"])
        
        return {"paths": paths, "schemas": schemas}
    
    async def _function_to_endpoint(self, func: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Convert a function to an API endpoint"""
        func_name = func.get("name", "").lower()
        
        # Skip private functions
        if func_name.startswith("_"):
            return None
        
        # Determine HTTP method based on function name
        method = self._determine_http_method(func_name)
        
        # Generate path
        path = f"{self.base_path}/{func_name.replace('_', '-')}"
        
        # Generate request/response schemas
        schemas = await self._generate_schemas_for_function(func)
        
        endpoint = {
            "path": path,
            "methods": {
                method.lower(): {
                    "summary": func.get("docstring", f"{func_name} endpoint"),
                    "description": func.get("docstring", ""),
                    "operationId": func_name,
                    "parameters": await self._generate_parameters(func),
                    "responses": await self._generate_responses(func),
                    "tags": [func.get("file", "").split("/")[-1].replace(".py", "")]
                }
            },
            "schemas": schemas
        }
        
        return endpoint
    
    async def _class_to_endpoints(self, cls: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert a class to multiple API endpoints"""
        endpoints = []
        class_name = cls.get("name", "").lower()
        
        # Skip private classes
        if class_name.startswith("_"):
            return endpoints
        
        # Generate CRUD endpoints for the class
        crud_methods = [
            ("get", f"get_{class_name}", "GET"),
            ("post", f"create_{class_name}", "POST"),
            ("put", f"update_{class_name}", "PUT"),
            ("delete", f"delete_{class_name}", "DELETE")
        ]
        
        for method_name, operation_id, http_method in crud_methods:
            path = f"{self.base_path}/{class_name}"
            if http_method in ["GET", "PUT", "DELETE"]:
                path += "/{id}"
            
            endpoint = {
                "path": path,
                "methods": {
                    http_method.lower(): {
                        "summary": f"{http_method} {class_name}",
                        "description": f"{http_method} operation for {class_name}",
                        "operationId": operation_id,
                        "parameters": await self._generate_class_parameters(cls, http_method),
                        "responses": await self._generate_class_responses(cls, http_method),
                        "tags": [class_name]
                    }
                },
                "schemas": await self._generate_schemas_for_class(cls)
            }
            endpoints.append(endpoint)
        
        return endpoints
    
    async def _ai_endpoint_to_spec(self, endpoint: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Convert AI-identified endpoint to OpenAPI specification"""
        path = endpoint.get("path", "")
        method = endpoint.get("method", "GET").lower()
        name = endpoint.get("name", "")
        
        if not path or not name:
            return None
        
        endpoint_spec = {
            "path": path,
            "methods": {
                method: {
                    "summary": endpoint.get("description", f"{name} endpoint"),
                    "description": endpoint.get("description", ""),
                    "operationId": name,
                    "parameters": await self._generate_ai_parameters(endpoint),
                    "responses": await self._generate_ai_responses(endpoint),
                    "tags": ["ai-generated"]
                }
            },
            "schemas": await self._generate_ai_schemas(endpoint)
        }
        
        return endpoint_spec
    
    def _determine_http_method(self, func_name: str) -> str:
        """Determine HTTP method based on function name"""
        func_name_lower = func_name.lower()
        
        if any(word in func_name_lower for word in ["get", "fetch", "retrieve", "read"]):
            return "GET"
        elif any(word in func_name_lower for word in ["create", "add", "insert", "post"]):
            return "POST"
        elif any(word in func_name_lower for word in ["update", "modify", "edit", "put"]):
            return "PUT"
        elif any(word in func_name_lower for word in ["delete", "remove", "destroy"]):
            return "DELETE"
        else:
            return "GET"
    
    async def _generate_parameters(self, func: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate parameters for a function endpoint"""
        parameters = []
        args = func.get("args", [])
        
        for arg in args:
            if arg not in ["self", "cls"]:
                param = {
                    "name": arg,
                    "in": "query",
                    "required": False,
                    "schema": {
                        "type": "string"
                    },
                    "description": f"Parameter {arg}"
                }
                parameters.append(param)
        
        return parameters
    
    async def _generate_responses(self, func: Dict[str, Any]) -> Dict[str, Any]:
        """Generate responses for a function endpoint"""
        return {
            "200": {
                "description": "Successful response",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "data": {
                                    "type": "object"
                                },
                                "message": {
                                    "type": "string"
                                }
                            }
                        }
                    }
                }
            },
            "400": {
                "description": "Bad request",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string"
                                }
                            }
                        }
                    }
                }
            },
            "500": {
                "description": "Internal server error",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string"
                                }
                            }
                        }
                    }
                }
            }
        }
    
    async def _generate_class_parameters(self, cls: Dict[str, Any], method: str) -> List[Dict[str, Any]]:
        """Generate parameters for class endpoints"""
        parameters = []
        
        if method in ["PUT", "DELETE"]:
            parameters.append({
                "name": "id",
                "in": "path",
                "required": True,
                "schema": {
                    "type": "string"
                },
                "description": "Resource identifier"
            })
        
        return parameters
    
    async def _generate_class_responses(self, cls: Dict[str, Any], method: str) -> Dict[str, Any]:
        """Generate responses for class endpoints"""
        return await self._generate_responses({"name": cls.get("name", "")})
    
    async def _generate_ai_parameters(self, endpoint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate parameters for AI-identified endpoints"""
        parameters = []
        input_params = endpoint.get("input_params", [])
        
        for param in input_params:
            parameters.append({
                "name": param,
                "in": "query",
                "required": False,
                "schema": {
                    "type": "string"
                },
                "description": f"Parameter {param}"
            })
        
        return parameters
    
    async def _generate_ai_responses(self, endpoint: Dict[str, Any]) -> Dict[str, Any]:
        """Generate responses for AI-identified endpoints"""
        return await self._generate_responses({"name": endpoint.get("name", "")})
    
    async def _generate_schemas_for_function(self, func: Dict[str, Any]) -> Dict[str, Any]:
        """Generate schemas for a function"""
        schemas = {}
        func_name = func.get("name", "")
        
        # Create request schema
        request_schema = {
            "type": "object",
            "properties": {}
        }
        
        for arg in func.get("args", []):
            if arg not in ["self", "cls"]:
                request_schema["properties"][arg] = {
                    "type": "string",
                    "description": f"Parameter {arg}"
                }
        
        if request_schema["properties"]:
            schemas[f"{func_name}Request"] = request_schema
        
        # Create response schema
        response_schema = {
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "Response data"
                },
                "message": {
                    "type": "string",
                    "description": "Response message"
                }
            }
        }
        
        schemas[f"{func_name}Response"] = response_schema
        
        return schemas
    
    async def _generate_schemas_for_class(self, cls: Dict[str, Any]) -> Dict[str, Any]:
        """Generate schemas for a class"""
        schemas = {}
        class_name = cls.get("name", "")
        
        # Create class schema
        class_schema = {
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "Unique identifier"
                },
                "name": {
                    "type": "string",
                    "description": "Name of the resource"
                }
            },
            "required": ["id"]
        }
        
        schemas[class_name] = class_schema
        
        return schemas
    
    async def _generate_ai_schemas(self, endpoint: Dict[str, Any]) -> Dict[str, Any]:
        """Generate schemas for AI-identified endpoints"""
        schemas = {}
        endpoint_name = endpoint.get("name", "")
        
        # Create basic schemas
        request_schema = {
            "type": "object",
            "properties": {}
        }
        
        for param in endpoint.get("input_params", []):
            request_schema["properties"][param] = {
                "type": "string",
                "description": f"Parameter {param}"
            }
        
        if request_schema["properties"]:
            schemas[f"{endpoint_name}Request"] = request_schema
        
        response_schema = {
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "Response data"
                }
            }
        }
        
        schemas[f"{endpoint_name}Response"] = response_schema
        
        return schemas
    
    async def deploy_to_cloud_run(self, api_spec: Dict[str, Any]) -> str:
        """Deploy the generated API to GCP Cloud Run"""
        # This is a placeholder implementation
        # In a real implementation, this would:
        # 1. Generate FastAPI code from the spec
        # 2. Create Dockerfile
        # 3. Build and push Docker image
        # 4. Deploy to Cloud Run
        
        deployment_url = "https://api-generated-project.run.app"
        return deployment_url
