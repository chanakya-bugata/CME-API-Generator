# AI-Powered API Generator

An intelligent tool that automatically generates REST APIs from source code repositories using AI and Google Cloud Platform services.

## 🚀 Features

- **AI-Powered Code Analysis**: Advanced AI algorithms analyze source code to identify potential API endpoints
- **Automatic API Generation**: Generate comprehensive REST APIs with OpenAPI specifications
- **Full Documentation**: Auto-generate detailed documentation with examples and error codes
- **Cloud Deployment**: Deploy directly to Google Cloud Run with automatic scaling
- **Multiple Input Formats**: Support for ZIP files and Git repositories
- **Modern Web Interface**: Beautiful, responsive UI for easy interaction
- **Authentication Support**: JWT tokens and API key authentication
- **Comprehensive Testing**: Built-in testing and validation capabilities

## 🏗️ Architecture

The application is built with a modular architecture:

```
├── main.py                 # FastAPI application entry point
├── src/                    # Core application modules
│   ├── code_parser.py      # AI-powered code analysis
│   ├── api_generator.py    # API specification generation
│   ├── documentation_generator.py  # Documentation creation
│   ├── auth_manager.py     # Authentication management
│   └── storage_manager.py  # Data storage and retrieval
├── templates/              # HTML templates
├── static/                 # Static assets (CSS, JS)
├── storage/                # Generated API storage
└── requirements.txt        # Python dependencies
```

## 🛠️ Installation

### Prerequisites

- Python 3.9+
- Git
- Google Cloud Platform account (for full functionality)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-powered-api-generator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

The application will be available at `http://localhost:8000`

### Docker Deployment

1. **Build the Docker image**
   ```bash
   docker build -t ai-api-generator .
   ```

2. **Run the container**
   ```bash
   docker run -p 8000:8000 ai-api-generator
   ```

## 📖 Usage

### Web Interface

1. **Open the application** in your browser at `http://localhost:8000`

2. **Upload Repository**:
   - Click on "Upload Repository" tab
   - Enter project name and description
   - Drag and drop or select a ZIP file containing your source code
   - Click "Generate API"

3. **Process Git Repository**:
   - Click on "Git Repository" tab
   - Enter project name and Git URL
   - Optionally specify branch and description
   - Click "Process Repository"

4. **View Results**:
   - Generated API specification
   - Comprehensive documentation
   - Download links for JSON/YAML formats

### API Endpoints

#### Upload Repository
```http
POST /upload-repository
Content-Type: multipart/form-data

file: <zip-file>
project_name: "My Project"
description: "Optional description"
```

#### Process Git Repository
```http
POST /process-git
Content-Type: application/x-www-form-urlencoded

git_url: "https://github.com/username/repository"
project_name: "My Project"
branch: "main"
description: "Optional description"
```

#### Get Generated API
```http
GET /api/{storage_id}
```

#### Get Documentation
```http
GET /docs/{storage_id}
```

#### Deploy API
```http
POST /deploy-api
Authorization: Bearer <jwt-token>

storage_id: "uuid"
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_CLOUD_PROJECT` | GCP project ID | `your-gcp-project-id` |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account JSON | None |
| `SECRET_KEY` | JWT secret key | `your-secret-key-here` |
| `TOKEN_EXPIRY_HOURS` | JWT token expiry | `24` |

### GCP Setup

1. **Create a GCP project**
2. **Enable required APIs**:
   - Vertex AI API
   - Cloud Run API
   - Cloud Storage API
3. **Create service account** with necessary permissions
4. **Download service account JSON** and set `GOOGLE_APPLICATION_CREDENTIALS`

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Manual Testing

1. **Test with sample repository**:
   - Create a simple Python project with functions
   - Zip the project
   - Upload through the web interface
   - Verify generated API endpoints

2. **Test Git integration**:
   - Use a public GitHub repository
   - Process through the Git interface
   - Verify results

## 📊 Generated Output

### API Specification (OpenAPI 3.0)

```yaml
openapi: 3.0.0
info:
  title: "Generated API"
  version: "1.0.0"
  description: "Auto-generated API from source code"
paths:
  /api/v1/endpoint:
    get:
      summary: "Endpoint description"
      parameters:
        - name: "param"
          in: "query"
          schema:
            type: "string"
      responses:
        "200":
          description: "Successful response"
components:
  securitySchemes:
    bearerAuth:
      type: "http"
      scheme: "bearer"
```

### Documentation

- **Overview**: API description, version, base URL
- **Authentication**: JWT and API key methods
- **Endpoints**: Detailed endpoint documentation
- **Examples**: cURL, Python, JavaScript, Java examples
- **Error Codes**: Comprehensive error documentation
- **Rate Limiting**: Usage limits and headers
- **Deployment**: Environment information

## 🔒 Security

- **JWT Authentication**: Secure token-based authentication
- **API Keys**: Optional API key authentication
- **Input Validation**: Comprehensive input sanitization
- **Rate Limiting**: Built-in rate limiting protection
- **HTTPS**: Secure communication in production

## 🚀 Deployment

### Google Cloud Run

1. **Build and push Docker image**
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/ai-api-generator
   ```

2. **Deploy to Cloud Run**
   ```bash
   gcloud run deploy ai-api-generator \
     --image gcr.io/PROJECT_ID/ai-api-generator \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

### Other Platforms

The application can be deployed to any platform that supports Docker:
- AWS ECS/Fargate
- Azure Container Instances
- DigitalOcean App Platform
- Heroku Container Registry

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for CME Bangalore Hackathon
- Powered by Google Cloud Platform
- Uses FastAPI for high-performance API framework
- Leverages Vertex AI for intelligent code analysis

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## 🔄 Version History

- **v1.0.0**: Initial release with core functionality
- AI-powered code analysis
- API generation and documentation
- Web interface
- Cloud deployment support
