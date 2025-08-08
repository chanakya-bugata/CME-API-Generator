from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn
import os
import tempfile
import shutil
import zipfile
from pathlib import Path
import yaml
import json
from typing import Optional, List
import asyncio

from src.code_parser import CodeParser
from src.api_generator import APIGenerator
from src.documentation_generator import DocumentationGenerator
from src.auth_manager import AuthManager
from src.storage_manager import StorageManager
from src.pdf_generator import PDFGenerator

app = FastAPI(title="AI-Powered API Generator", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize components
code_parser = CodeParser()
api_generator = APIGenerator()
doc_generator = DocumentationGenerator()
auth_manager = AuthManager()
storage_manager = StorageManager()
pdf_generator = PDFGenerator()

security = HTTPBearer()

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main web interface"""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/upload-repository")
async def upload_repository(
    file: UploadFile = File(...),
    project_name: str = Form(...),
    description: Optional[str] = Form("")
):
    """Handle repository upload (zip file)"""
    try:
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save uploaded file
            file_path = os.path.join(temp_dir, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Extract if it's a zip file
            if file.filename.endswith('.zip'):
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)
            
            # Parse the code
            parsed_data = await code_parser.parse_directory(temp_dir)
            
            # Generate API
            api_spec = await api_generator.generate_api(parsed_data, project_name)
            
            # Generate documentation
            doc_spec = await doc_generator.generate_documentation(api_spec, description)
            
            # Generate PDF
            pdf_content = None
            try:
                pdf_content = await pdf_generator.generate_pdf(api_spec, doc_spec, project_name)
            except Exception as e:
                print(f"PDF generation failed: {e}")
            
            # Store results
            storage_id = await storage_manager.store_results(api_spec, doc_spec, project_name, pdf_content)
            
            return {
                "status": "success",
                "storage_id": storage_id,
                "api_spec": api_spec,
                "documentation": doc_spec
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process-git")
async def process_git_repository(
    git_url: str = Form(...),
    project_name: str = Form(...),
    description: Optional[str] = Form(""),
    branch: Optional[str] = Form("main")
):
    """Handle Git repository processing"""
    try:
        # Clone and parse the repository
        parsed_data = await code_parser.parse_git_repository(git_url, branch)
        
        # Generate API
        api_spec = await api_generator.generate_api(parsed_data, project_name)
        
        # Generate documentation
        doc_spec = await doc_generator.generate_documentation(api_spec, description)
        
        # Generate PDF
        pdf_content = None
        try:
            pdf_content = await pdf_generator.generate_pdf(api_spec, doc_spec, project_name)
        except Exception as e:
            print(f"PDF generation failed: {e}")
        
        # Store results
        storage_id = await storage_manager.store_results(api_spec, doc_spec, project_name, pdf_content)
        
        return {
            "status": "success",
            "storage_id": storage_id,
            "api_spec": api_spec,
            "documentation": doc_spec
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/{storage_id}")
async def get_generated_api(storage_id: str):
    """Retrieve generated API specification"""
    try:
        api_spec = await storage_manager.get_api_spec(storage_id)
        return api_spec
    except Exception as e:
        raise HTTPException(status_code=404, detail="API not found")

@app.get("/docs/{storage_id}")
async def get_documentation(storage_id: str):
    """Retrieve generated documentation"""
    try:
        doc_spec = await storage_manager.get_documentation(storage_id)
        return doc_spec
    except Exception as e:
        raise HTTPException(status_code=404, detail="Documentation not found")

@app.get("/pdf/{storage_id}")
async def get_pdf_documentation(storage_id: str):
    """Download PDF documentation"""
    try:
        pdf_content = await storage_manager.get_pdf(storage_id)
        if pdf_content is None:
            raise HTTPException(status_code=404, detail="PDF not found")
        
        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=api_documentation_{storage_id}.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail="PDF not found")

@app.post("/deploy-api")
async def deploy_api(
    storage_id: str = Form(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Deploy the generated API to GCP Cloud Run"""
    try:
        # Verify authentication
        if not await auth_manager.verify_token(credentials.credentials):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Get API specification
        api_spec = await storage_manager.get_api_spec(storage_id)
        
        # Deploy to Cloud Run
        deployment_url = await api_generator.deploy_to_cloud_run(api_spec)
        
        return {
            "status": "success",
            "deployment_url": deployment_url,
            "api_spec": api_spec
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
