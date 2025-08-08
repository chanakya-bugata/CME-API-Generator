import yaml
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
import asyncio

class DocumentationGenerator:
    def __init__(self):
        """Initialize the documentation generator"""
        self.template_dir = Path("templates")
    
    async def generate_documentation(self, api_spec: Dict[str, Any], description: str = "") -> Dict[str, Any]:
        """Generate comprehensive documentation from API specification"""
        doc_spec = api_spec.copy()
        
        # Enhance the API specification with detailed documentation
        doc_spec = await self._enhance_api_spec(doc_spec, description)
        
        # Generate additional documentation sections
        doc_spec["documentation"] = {
            "overview": await self._generate_overview(doc_spec, description),
            "authentication": await self._generate_authentication_docs(),
            "examples": await self._generate_examples(doc_spec),
            "error_codes": await self._generate_error_codes(),
            "rate_limiting": await self._generate_rate_limiting_docs(),
            "deployment": await self._generate_deployment_docs()
        }
        
        return doc_spec
    
    async def _enhance_api_spec(self, api_spec: Dict[str, Any], description: str) -> Dict[str, Any]:
        """Enhance the API specification with additional documentation"""
        # Add description if provided
        if description:
            api_spec["info"]["description"] = description
        
        # Enhance each endpoint with detailed documentation
        for path, methods in api_spec.get("paths", {}).items():
            for method, method_spec in methods.items():
                enhanced_spec = await self._enhance_endpoint_documentation(method_spec, path, method)
                methods[method] = enhanced_spec
        
        # Add comprehensive schemas
        api_spec["components"]["schemas"] = await self._enhance_schemas(api_spec.get("components", {}).get("schemas", {}))
        
        return api_spec
    
    async def _enhance_endpoint_documentation(self, method_spec: Dict[str, Any], path: str, method: str) -> Dict[str, Any]:
        """Enhance endpoint documentation with detailed information"""
        enhanced_spec = method_spec.copy()
        
        # Add detailed description
        if not enhanced_spec.get("description"):
            enhanced_spec["description"] = f"{method.upper()} operation for {path}"
        
        # Add request body documentation if needed
        if method in ["post", "put", "patch"]:
            enhanced_spec["requestBody"] = await self._generate_request_body_docs(method_spec)
        
        # Add detailed response documentation
        enhanced_spec["responses"] = await self._enhance_response_docs(method_spec.get("responses", {}))
        
        # Add examples
        enhanced_spec["examples"] = await self._generate_endpoint_examples(path, method, method_spec)
        
        return enhanced_spec
    
    async def _generate_request_body_docs(self, method_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Generate request body documentation"""
        return {
            "required": True,
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "data": {
                                "type": "object",
                                "description": "Request data"
                            }
                        }
                    },
                    "example": {
                        "data": {}
                    }
                }
            }
        }
    
    async def _enhance_response_docs(self, responses: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance response documentation"""
        enhanced_responses = responses.copy()
        
        # Add detailed error responses
        if "400" not in enhanced_responses:
            enhanced_responses["400"] = {
                "description": "Bad Request - Invalid input parameters",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string",
                                    "description": "Error message"
                                },
                                "details": {
                                    "type": "object",
                                    "description": "Validation error details"
                                }
                            }
                        },
                        "example": {
                            "error": "Invalid input parameters",
                            "details": {
                                "field": "Parameter name",
                                "message": "Validation error message"
                            }
                        }
                    }
                }
            }
        
        if "401" not in enhanced_responses:
            enhanced_responses["401"] = {
                "description": "Unauthorized - Authentication required",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string",
                                    "description": "Authentication error"
                                }
                            }
                        },
                        "example": {
                            "error": "Authentication required"
                        }
                    }
                }
            }
        
        if "403" not in enhanced_responses:
            enhanced_responses["403"] = {
                "description": "Forbidden - Insufficient permissions",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string",
                                    "description": "Permission error"
                                }
                            }
                        },
                        "example": {
                            "error": "Insufficient permissions"
                        }
                    }
                }
            }
        
        if "500" not in enhanced_responses:
            enhanced_responses["500"] = {
                "description": "Internal Server Error",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "error": {
                                    "type": "string",
                                    "description": "Internal server error"
                                }
                            }
                        },
                        "example": {
                            "error": "Internal server error occurred"
                        }
                    }
                }
            }
        
        return enhanced_responses
    
    async def _generate_endpoint_examples(self, path: str, method: str, method_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Generate examples for an endpoint"""
        examples = {}
        
        # Generate request example
        if method in ["post", "put", "patch"]:
            examples["request"] = {
                "summary": f"{method.upper()} Request Example",
                "value": {
                    "data": {}
                }
            }
        
        # Generate response example
        examples["response"] = {
            "summary": "Success Response Example",
            "value": {
                "data": {},
                "message": "Operation completed successfully"
            }
        }
        
        return examples
    
    async def _enhance_schemas(self, schemas: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance schemas with detailed documentation"""
        enhanced_schemas = schemas.copy()
        
        # Add common schemas
        enhanced_schemas["Error"] = {
            "type": "object",
            "properties": {
                "error": {
                    "type": "string",
                    "description": "Error message"
                },
                "code": {
                    "type": "string",
                    "description": "Error code"
                },
                "details": {
                    "type": "object",
                    "description": "Additional error details"
                }
            },
            "required": ["error"]
        }
        
        enhanced_schemas["SuccessResponse"] = {
            "type": "object",
            "properties": {
                "data": {
                    "type": "object",
                    "description": "Response data"
                },
                "message": {
                    "type": "string",
                    "description": "Success message"
                },
                "timestamp": {
                    "type": "string",
                    "format": "date-time",
                    "description": "Response timestamp"
                }
            },
            "required": ["data"]
        }
        
        return enhanced_schemas
    
    async def _generate_overview(self, api_spec: Dict[str, Any], description: str) -> Dict[str, Any]:
        """Generate API overview documentation"""
        return {
            "title": api_spec.get("info", {}).get("title", "API Documentation"),
            "version": api_spec.get("info", {}).get("version", "1.0.0"),
            "description": description or api_spec.get("info", {}).get("description", ""),
            "base_url": api_spec.get("servers", [{}])[0].get("url", ""),
            "endpoints_count": len(api_spec.get("paths", {})),
            "authentication_required": True,
            "rate_limiting": "100 requests per minute",
            "supported_formats": ["JSON"],
            "contact": api_spec.get("info", {}).get("contact", {})
        }
    
    async def _generate_authentication_docs(self) -> Dict[str, Any]:
        """Generate authentication documentation"""
        return {
            "methods": [
                {
                    "name": "Bearer Token",
                    "type": "JWT",
                    "description": "Include JWT token in Authorization header",
                    "example": "Authorization: Bearer <your-jwt-token>",
                    "required": True
                },
                {
                    "name": "API Key",
                    "type": "Header",
                    "description": "Include API key in X-API-Key header",
                    "example": "X-API-Key: <your-api-key>",
                    "required": False
                }
            ],
            "getting_started": [
                "1. Obtain your API credentials from the dashboard",
                "2. Include the Bearer token in your requests",
                "3. For additional security, include the API key header",
                "4. Keep your credentials secure and never expose them in client-side code"
            ]
        }
    
    async def _generate_examples(self, api_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive examples"""
        examples = {
            "curl": {},
            "python": {},
            "javascript": {},
            "java": {}
        }
        
        for path, methods in api_spec.get("paths", {}).items():
            for method, method_spec in methods.items():
                operation_id = method_spec.get("operationId", "unknown")
                
                # Generate cURL example
                examples["curl"][operation_id] = self._generate_curl_example(path, method, method_spec)
                
                # Generate Python example
                examples["python"][operation_id] = self._generate_python_example(path, method, method_spec)
                
                # Generate JavaScript example
                examples["javascript"][operation_id] = self._generate_javascript_example(path, method, method_spec)
                
                # Generate Java example
                examples["java"][operation_id] = self._generate_java_example(path, method, method_spec)
        
        return examples
    
    def _generate_curl_example(self, path: str, method: str, method_spec: Dict[str, Any]) -> str:
        """Generate cURL example for an endpoint"""
        base_url = "https://api.example.com"
        url = f"{base_url}{path}"
        
        curl_cmd = f"curl -X {method.upper()} '{url}'"
        
        # Add headers
        curl_cmd += " \\\n  -H 'Authorization: Bearer <your-jwt-token>'"
        curl_cmd += " \\\n  -H 'Content-Type: application/json'"
        
        # Add body for POST/PUT/PATCH
        if method in ["post", "put", "patch"]:
            curl_cmd += " \\\n  -d '{\"data\": {}}'"
        
        return curl_cmd
    
    def _generate_python_example(self, path: str, method: str, method_spec: Dict[str, Any]) -> str:
        """Generate Python example for an endpoint"""
        base_url = "https://api.example.com"
        url = f"{base_url}{path}"
        
        python_code = f"""import requests

url = "{url}"
headers = {{
    "Authorization": "Bearer <your-jwt-token>",
    "Content-Type": "application/json"
}}"""
        
        if method in ["post", "put", "patch"]:
            python_code += f"""

data = {{"data": {{}}}}
response = requests.{method}(url, headers=headers, json=data)"""
        else:
            python_code += f"""

response = requests.{method}(url, headers=headers)"""
        
        python_code += """

print(response.status_code)
print(response.json())"""
        
        return python_code
    
    def _generate_javascript_example(self, path: str, method: str, method_spec: Dict[str, Any]) -> str:
        """Generate JavaScript example for an endpoint"""
        base_url = "https://api.example.com"
        url = f"{base_url}{path}"
        
        js_code = f"""const url = "{url}";
const headers = {{
    "Authorization": "Bearer <your-jwt-token>",
    "Content-Type": "application/json"
}};"""
        
        if method in ["post", "put", "patch"]:
            js_code += f"""

const data = {{"data": {{}}}};
fetch(url, {{
    method: "{method.upper()}",
    headers: headers,
    body: JSON.stringify(data)
}})
.then(response => response.json())
.then(data => console.log(data));"""
        else:
            js_code += f"""

fetch(url, {{
    method: "{method.upper()}",
    headers: headers
}})
.then(response => response.json())
.then(data => console.log(data));"""
        
        return js_code
    
    def _generate_java_example(self, path: str, method: str, method_spec: Dict[str, Any]) -> str:
        """Generate Java example for an endpoint"""
        base_url = "https://api.example.com"
        url = f"{base_url}{path}"
        
        java_code = f"""import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.URI;

String url = "{url}";
HttpClient client = HttpClient.newHttpClient();

HttpRequest.Builder requestBuilder = HttpRequest.newBuilder()
    .uri(URI.create(url))
    .header("Authorization", "Bearer <your-jwt-token>")
    .header("Content-Type", "application/json");"""
        
        if method in ["post", "put", "patch"]:
            java_code += f"""

String jsonBody = "{{\\"data\\": {{}}}}";
HttpRequest request = requestBuilder
    .{method.upper()}(HttpRequest.BodyPublishers.ofString(jsonBody))
    .build();"""
        else:
            java_code += f"""

HttpRequest request = requestBuilder
    .{method.upper()}()
    .build();"""
        
        java_code += """

HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
System.out.println(response.statusCode());
System.out.println(response.body());"""
        
        return java_code
    
    async def _generate_error_codes(self) -> Dict[str, Any]:
        """Generate error codes documentation"""
        return {
            "400": {
                "title": "Bad Request",
                "description": "The request could not be understood or contained invalid parameters",
                "possible_causes": [
                    "Missing required parameters",
                    "Invalid parameter values",
                    "Malformed request body"
                ]
            },
            "401": {
                "title": "Unauthorized",
                "description": "Authentication is required and has failed or has not been provided",
                "possible_causes": [
                    "Missing or invalid JWT token",
                    "Expired token",
                    "Invalid API key"
                ]
            },
            "403": {
                "title": "Forbidden",
                "description": "The server understood the request but refuses to authorize it",
                "possible_causes": [
                    "Insufficient permissions",
                    "Account suspended",
                    "Rate limit exceeded"
                ]
            },
            "404": {
                "title": "Not Found",
                "description": "The requested resource could not be found",
                "possible_causes": [
                    "Invalid endpoint URL",
                    "Resource does not exist",
                    "Incorrect path parameters"
                ]
            },
            "500": {
                "title": "Internal Server Error",
                "description": "An internal server error occurred",
                "possible_causes": [
                    "Server configuration issue",
                    "Database connection problem",
                    "Unexpected error in application logic"
                ]
            }
        }
    
    async def _generate_rate_limiting_docs(self) -> Dict[str, Any]:
        """Generate rate limiting documentation"""
        return {
            "limits": {
                "requests_per_minute": 100,
                "requests_per_hour": 1000,
                "requests_per_day": 10000
            },
            "headers": {
                "X-RateLimit-Limit": "Maximum requests per time window",
                "X-RateLimit-Remaining": "Remaining requests in current window",
                "X-RateLimit-Reset": "Time when the rate limit resets (Unix timestamp)"
            },
            "exceeded_response": {
                "status_code": 429,
                "body": {
                    "error": "Rate limit exceeded",
                    "retry_after": 60
                }
            }
        }
    
    async def _generate_deployment_docs(self) -> Dict[str, Any]:
        """Generate deployment documentation"""
        return {
            "environments": {
                "development": {
                    "url": "http://localhost:8000",
                    "description": "Local development environment"
                },
                "staging": {
                    "url": "https://staging-api.example.com",
                    "description": "Staging environment for testing"
                },
                "production": {
                    "url": "https://api.example.com",
                    "description": "Production environment"
                }
            },
            "deployment_process": [
                "1. Code is automatically analyzed and API generated",
                "2. Docker image is built and pushed to registry",
                "3. Application is deployed to Google Cloud Run",
                "4. Health checks are performed",
                "5. Traffic is routed to new deployment"
            ],
            "monitoring": {
                "metrics": [
                    "Request rate",
                    "Response time",
                    "Error rate",
                    "CPU and memory usage"
                ],
                "alerts": [
                    "High error rate",
                    "Response time degradation",
                    "Service unavailability"
                ]
            }
        }
