import json
import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path
import uuid
from datetime import datetime

class StorageManager:
    def __init__(self):
        """Initialize the storage manager"""
        self.storage_dir = Path("storage")
        self.storage_dir.mkdir(exist_ok=True)
        self.api_dir = self.storage_dir / "apis"
        self.api_dir.mkdir(exist_ok=True)
        self.docs_dir = self.storage_dir / "docs"
        self.docs_dir.mkdir(exist_ok=True)
    
    async def store_results(self, api_spec: Dict[str, Any], doc_spec: Dict[str, Any], project_name: str, pdf_content: Optional[bytes] = None) -> str:
        """Store API specification and documentation"""
        storage_id = str(uuid.uuid4())
        
        # Create storage directory for this project
        project_dir = self.api_dir / storage_id
        project_dir.mkdir(exist_ok=True)
        
        # Store API specification
        api_file = project_dir / "api_spec.json"
        with open(api_file, 'w') as f:
            json.dump(api_spec, f, indent=2)
        
        # Store API specification as YAML
        api_yaml_file = project_dir / "api_spec.yaml"
        with open(api_yaml_file, 'w') as f:
            yaml.dump(api_spec, f, default_flow_style=False)
        
        # Store documentation
        doc_file = project_dir / "documentation.json"
        with open(doc_file, 'w') as f:
            json.dump(doc_spec, f, indent=2)
        
        # Store documentation as YAML
        doc_yaml_file = project_dir / "documentation.yaml"
        with open(doc_yaml_file, 'w') as f:
            yaml.dump(doc_spec, f, default_flow_style=False)
        
        # Store PDF if provided
        pdf_file = None
        if pdf_content:
            pdf_file = project_dir / "documentation.pdf"
            with open(pdf_file, 'wb') as f:
                f.write(pdf_content)
        
        # Store metadata
        metadata = {
            "storage_id": storage_id,
            "project_name": project_name,
            "created_at": datetime.utcnow().isoformat(),
            "api_spec_file": str(api_file),
            "doc_spec_file": str(doc_file),
            "pdf_file": str(pdf_file) if pdf_file else None,
            "endpoints_count": len(api_spec.get("paths", {})),
            "version": api_spec.get("info", {}).get("version", "1.0.0")
        }
        
        metadata_file = project_dir / "metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return storage_id
    
    async def get_api_spec(self, storage_id: str) -> Dict[str, Any]:
        """Retrieve API specification"""
        project_dir = self.api_dir / storage_id
        api_file = project_dir / "api_spec.json"
        
        if not api_file.exists():
            raise FileNotFoundError(f"API specification not found for storage_id: {storage_id}")
        
        with open(api_file, 'r') as f:
            return json.load(f)
    
    async def get_documentation(self, storage_id: str) -> Dict[str, Any]:
        """Retrieve documentation"""
        project_dir = self.api_dir / storage_id
        doc_file = project_dir / "documentation.json"
        
        if not doc_file.exists():
            raise FileNotFoundError(f"Documentation not found for storage_id: {storage_id}")
        
        with open(doc_file, 'r') as f:
            return json.load(f)
    
    async def get_pdf(self, storage_id: str) -> Optional[bytes]:
        """Retrieve PDF documentation"""
        project_dir = self.api_dir / storage_id
        pdf_file = project_dir / "documentation.pdf"
        
        if not pdf_file.exists():
            return None
        
        with open(pdf_file, 'rb') as f:
            return f.read()
    
    async def get_metadata(self, storage_id: str) -> Dict[str, Any]:
        """Retrieve metadata"""
        project_dir = self.api_dir / storage_id
        metadata_file = project_dir / "metadata.json"
        
        if not metadata_file.exists():
            raise FileNotFoundError(f"Metadata not found for storage_id: {storage_id}")
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    async def list_projects(self) -> list:
        """List all stored projects"""
        projects = []
        
        for project_dir in self.api_dir.iterdir():
            if project_dir.is_dir():
                metadata_file = project_dir / "metadata.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                        projects.append(metadata)
        
        return sorted(projects, key=lambda x: x["created_at"], reverse=True)
    
    async def delete_project(self, storage_id: str) -> bool:
        """Delete a project and all its files"""
        project_dir = self.api_dir / storage_id
        
        if not project_dir.exists():
            return False
        
        # Remove all files in the project directory
        for file in project_dir.iterdir():
            if file.is_file():
                file.unlink()
        
        # Remove the project directory
        project_dir.rmdir()
        
        return True
    
    async def update_project(self, storage_id: str, api_spec: Dict[str, Any] = None, doc_spec: Dict[str, Any] = None) -> bool:
        """Update an existing project"""
        project_dir = self.api_dir / storage_id
        
        if not project_dir.exists():
            return False
        
        # Update API specification if provided
        if api_spec:
            api_file = project_dir / "api_spec.json"
            with open(api_file, 'w') as f:
                json.dump(api_spec, f, indent=2)
            
            api_yaml_file = project_dir / "api_spec.yaml"
            with open(api_yaml_file, 'w') as f:
                yaml.dump(api_spec, f, default_flow_style=False)
        
        # Update documentation if provided
        if doc_spec:
            doc_file = project_dir / "documentation.json"
            with open(doc_file, 'w') as f:
                json.dump(doc_spec, f, indent=2)
            
            doc_yaml_file = project_dir / "documentation.yaml"
            with open(doc_yaml_file, 'w') as f:
                yaml.dump(doc_spec, f, default_flow_style=False)
        
        # Update metadata
        metadata = await self.get_metadata(storage_id)
        metadata["updated_at"] = datetime.utcnow().isoformat()
        
        if api_spec:
            metadata["endpoints_count"] = len(api_spec.get("paths", {}))
            metadata["version"] = api_spec.get("info", {}).get("version", "1.0.0")
        
        metadata_file = project_dir / "metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return True
    
    async def export_project(self, storage_id: str, format: str = "json") -> str:
        """Export project in specified format"""
        project_dir = self.api_dir / storage_id
        
        if not project_dir.exists():
            raise FileNotFoundError(f"Project not found for storage_id: {storage_id}")
        
        if format.lower() == "json":
            # Export as JSON
            export_data = {
                "metadata": await self.get_metadata(storage_id),
                "api_spec": await self.get_api_spec(storage_id),
                "documentation": await self.get_documentation(storage_id)
            }
            
            export_file = project_dir / f"export_{storage_id}.json"
            with open(export_file, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            return str(export_file)
        
        elif format.lower() == "yaml":
            # Export as YAML
            export_data = {
                "metadata": await self.get_metadata(storage_id),
                "api_spec": await self.get_api_spec(storage_id),
                "documentation": await self.get_documentation(storage_id)
            }
            
            export_file = project_dir / f"export_{storage_id}.yaml"
            with open(export_file, 'w') as f:
                yaml.dump(export_data, f, default_flow_style=False)
            
            return str(export_file)
        
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    async def get_project_stats(self, storage_id: str) -> Dict[str, Any]:
        """Get statistics for a project"""
        try:
            api_spec = await self.get_api_spec(storage_id)
            metadata = await self.get_metadata(storage_id)
            
            # Count endpoints by method
            method_counts = {}
            for path, methods in api_spec.get("paths", {}).items():
                for method in methods.keys():
                    method_counts[method.upper()] = method_counts.get(method.upper(), 0) + 1
            
            # Count schemas
            schema_count = len(api_spec.get("components", {}).get("schemas", {}))
            
            stats = {
                "storage_id": storage_id,
                "project_name": metadata.get("project_name"),
                "total_endpoints": len(api_spec.get("paths", {})),
                "method_breakdown": method_counts,
                "schema_count": schema_count,
                "created_at": metadata.get("created_at"),
                "version": metadata.get("version")
            }
            
            return stats
        
        except Exception as e:
            return {"error": str(e)}
