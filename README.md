# 🍎 Food Analysis Backend API

A simple and powerful Python FastAPI backend for food nutrition analysis using Google's Gemini AI.

## Features

- **Gemini AI Integration**: Uses Google's Gemini 2.0 Flash for intelligent food analysis
- **Image Analysis**: AI-powered food nutrition analysis using Gemini Vision
- **Structured Response**: Returns detailed nutritional breakdown in JSON format
- **Simple & Fast**: No complex computer vision libraries, just pure AI analysis

## Quick Start

### 1. Get Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key
3. Copy the API key

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Setup

Create a `.env` file in the backend directory:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 4. Run the Server

```bash
# Using the startup script
python start.py

# Or directly with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Access the API

- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health & Status

- `GET /` - Root endpoint with API info
- `GET /health` - Detailed health check

### Analysis Endpoints

- `POST /api/analyze/image` - Analyze food nutrition by image upload

## Usage Examples

### Image Analysis

```bash
curl -X POST "http://localhost:8000/api/analyze/image" \\
  -H "Content-Type: multipart/form-data" \\
  -F "file=@food_image.jpg"
```

## How It Works

### Gemini AI Integration

The backend uses Google's Gemini 2.0 Flash model for intelligent food analysis:

1. **Image Analysis**: Sends food images to Gemini Vision for nutritional analysis
2. **Structured Response**: Returns detailed nutritional breakdown in JSON format

### AI Prompts

The system uses carefully crafted prompts to get structured responses from Gemini:

```python
prompt = """
Analyze the dish in this image and provide a detailed nutritional breakdown, including estimated calories, macronutrients (protein, carbs, fats), and any notable micronutrients or health considerations.

Please provide the response in this exact JSON format:
{
  "food": [
    {
      "name": "Food Item Name",
      "quantity": "Amount with units (e.g., 150g)",
      "calories": 0,
      "protein": 0,
      "carbs": 0,
      "fat": 0
    }
  ],
  "total": {
    "calories": 0,
    "protein": 0,
    "carbs": 0,
    "fat": 0
  }
}
"""
```

## Response Format

The image analysis endpoint returns a structured response with detailed nutritional information:

```json
{
  "status": "success",
  "food": [
    {
      "name": "Grilled Chicken Breast",
      "quantity": "150g",
      "calories": 240,
      "protein": 45,
      "carbs": 0,
      "fat": 5
    },
    {
      "name": "Steamed Broccoli",
      "quantity": "100g",
      "calories": 35,
      "protein": 3,
      "carbs": 7,
      "fat": 0
    }
  ],
  "total": {
    "calories": 275,
    "protein": 48,
    "carbs": 7,
    "fat": 5
  }
}
```

## Project Structure

```
backend/
├── main.py                 # FastAPI application with Gemini AI
├── start.py               # Startup script
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Dependencies

- **FastAPI**: Modern web framework
- **google-genai**: Google's Gemini AI SDK
- **uvicorn**: ASGI server
- **python-multipart**: File upload handling
- **pydantic**: Data validation

## Advantages of Gemini AI Approach

1. **Simplicity**: No complex computer vision setup
2. **Intelligence**: AI understands food items and provides accurate nutritional analysis
3. **Flexibility**: Easy to modify prompts for different analysis types
4. **Accuracy**: State-of-the-art AI model for food recognition
5. **Vision Capabilities**: Can analyze images without complex CV libraries

## Testing

```bash
# Test with a food image
curl -X POST "http://localhost:8000/api/analyze/image" \\
  -H "Content-Type: multipart/form-data" \\
  -F "file=@food_image.jpg"
```

## Production Deployment

### Environment Variables

```env
GEMINI_API_KEY=your_production_gemini_key
HOST=0.0.0.0
PORT=8000
```
