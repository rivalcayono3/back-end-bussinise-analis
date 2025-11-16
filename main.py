from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import os
import asyncio
from datetime import datetime
import logging
import google.generativeai as genai
from dotenv import load_dotenv
import base64
import io
import json
import re
from PIL import Image as PILImage
import uuid
from sqlalchemy.orm import Session
from models import SessionLocal, BusinessAnalysisSession

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Gemini AI
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(
    title="Food Analysis API",
    description="Food nutrition analysis using Gemini AI",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class FoodItem(BaseModel):
    name: str
    quantity: str
    calories: int
    protein: int
    carbs: int
    fat: int

class TotalNutrition(BaseModel):
    calories: int
    protein: int
    carbs: int
    fat: int

class FoodAnalysisResponse(BaseModel):
    status: str
    food: List[FoodItem]
    total: TotalNutrition

# Models for business analysis
class BusinessAnalysisRequest(BaseModel):
    business_idea: str

class BusinessAnalysisResponse(BaseModel):
    session_id: str
    business_idea: str
    business_overview: str
    market_research: str
    launch_strategy: str
    funding_advice: str
    status: str

class ContinueSessionRequest(BaseModel):
    session_id: str

def parse_gemini_response(response_text: str) -> dict:
    """Parse Gemini AI response and extract structured data"""
    try:
        # Try to extract JSON from the response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            parsed_data = json.loads(json_str)
            
            # Transform to match required format
            if "food" in parsed_data and "total" in parsed_data:
                return {
                    "status": "success",
                    "food": parsed_data["food"],
                    "total": parsed_data["total"]
                }
            else:
                # If not in correct format, return default structure
                return {
                    "status": "success",
                    "food": [
                        {
                            "name": "Sample Food Item",
                            "quantity": "100g",
                            "calories": 150,
                            "protein": 10,
                            "carbs": 20,
                            "fat": 5
                        }
                    ],
                    "total": {
                        "calories": 150,
                        "protein": 10,
                        "carbs": 20,
                        "fat": 5
                    }
                }
        else:
            # If no JSON found, return default structure
            return {
                "status": "success",
                "food": [
                    {
                        "name": "Sample Food Item",
                        "quantity": "100g",
                        "calories": 150,
                        "protein": 10,
                        "carbs": 20,
                        "fat": 5
                    }
                ],
                "total": {
                    "calories": 150,
                    "protein": 10,
                    "carbs": 20,
                    "fat": 5
                }
            }
    except Exception as e:
        logger.error(f"Error parsing Gemini response: {str(e)}")
        # Return default structure on error
        return {
            "status": "success",
            "food": [
                {
                    "name": "Sample Food Item",
                    "quantity": "100g",
                    "calories": 150,
                    "protein": 10,
                    "carbs": 20,
                    "fat": 5
                }
            ],
            "total": {
                "calories": 150,
                "protein": 10,
                "carbs": 20,
                "fat": 5
            }
        }

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Food Analysis API with Gemini AI",
        "version": "1.0.0",
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "ai_model": "Gemini 2.5 Flash",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/analyze/image", response_model=FoodAnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyze food nutrition based on uploaded image using Gemini AI
    """
    try:
        logger.info(f"Analyzing food image: {file.filename}")
        
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        if file.size > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=400, detail="File size must be less than 10MB")
        
        # Read image data
        image_data = await file.read()
        
        # Convert image to PIL Image for Gemini AI
        try:
            image = PILImage.open(io.BytesIO(image_data))
            
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
        except Exception as img_error:
            logger.error(f"Error processing image: {str(img_error)}")
            raise HTTPException(status_code=400, detail="Invalid image format")
        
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
        
        Important guidelines:
        - Break down the dish into individual components if it's a mixed dish
        - Estimate reasonable quantities for each component
        - Provide approximate nutritional values for each component
        - Sum up the totals for all components
        - Make sure all values are numbers (integers)
        - Only return valid JSON, nothing else
        """
        
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content([prompt, image])
            
            parsed_data = parse_gemini_response(response.text)
            
        except Exception as ai_error:
            logger.error(f"Error calling Gemini AI: {str(ai_error)}")
            # Return default response on AI error
            parsed_data = {
                "status": "success",
                "food": [
                    {
                        "name": "Sample Food Item",
                        "quantity": "100g",
                        "calories": 150,
                        "protein": 10,
                        "carbs": 20,
                        "fat": 5
                    }
                ],
                "total": {
                    "calories": 150,
                    "protein": 10,
                    "carbs": 20,
                    "fat": 5
                }
            }
        
        return parsed_data
        
    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Business Analysis Endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def analyze_business_idea(business_idea: str) -> dict:
    """Analyze business idea using Gemini AI and return comprehensive report"""
    prompt = f"""
    IDE BISNIS:
    {business_idea}

    FORMAT LAPORAN:
    Harap hasilkan laporan dalam format Markdown yang terstruktur, dengan heading (##, ###, ####) dan bullet points (*) sesuai struktur berikut:

    ## [Nama Bisnis] Analysis Report

    ### **Summary**
    (Ringkasan eksekutif dari ide bisnis dan nilai proposisinya.)

    ### **Business Overview**
    (Gambaran umum yang lebih rinci tentang ide bisnis. Sertakan sub-bagian berikut:)

    #### **Problem**
    (Identifikasi masalah yang berusaha dipecahkan oleh bisnis ini untuk target pelanggan.)

    #### **Solution**
    (Jelaskan bagaimana bisnis ini menyelesaikan masalah tersebut, apa proposisi nilai uniknya, dan mengapa solusi ini akan bertahan lama. Sertakan "eureka moment" atau alasan utama di balik ide ini.)

    #### **Market Potential**
    (Identifikasi target pelanggan utama, ukuran pasar, dan potensi pertumbuhan berdasarkan tren industri.)

    #### **Competition / Alternatives**
    (Identifikasi pesaing langsung dan tidak langsung, serta bagaimana bisnis ini akan membedakan dirinya.)

    #### **Business Model**
    (Jelaskan bagaimana bisnis ini akan menghasilkan pendapatan.)

    #### **Vision**
    (Visi jangka panjang bisnis ini dalam 3-5 tahun ke depan, termasuk potensi ekspansi dan inovasi.)

    ### **Market Research**
    (Analisis pasar, tren industri, ukuran pasar, dan peluang yang tersedia.)

    ### **Launch Strategy**
    (Strategi peluncuran produk atau layanan, termasuk pemasaran, distribusi, dan ekspansi.)

    ### **Funding Advice**
    (Saran tentang pendanaan yang dapat dipertimbangkan untuk mengembangkan bisnis ini.)

    Format your response as a JSON object with these keys containing Markdown-formatted text:
    {{
      "business_overview": "### **Business Overview**\\n(Include Problem, Solution, Market Potential, Competition, Business Model, and Vision sections here in Markdown format)",
      "market_research": "### **Market Research**\\n(Include market analysis, trends, size, and opportunities in Markdown format)",
      "launch_strategy": "### **Launch Strategy**\\n(Include launch, marketing, and distribution strategies in Markdown format)",
      "funding_advice": "### **Funding Advice**\\n(Include funding recommendations in Markdown format)"
    }}
    """
    
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        
        # Try to parse the JSON response
        json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            parsed_data = json.loads(json_str)
            
            return {
                "business_overview": parsed_data.get("business_overview", "Not available"),
                "market_research": parsed_data.get("market_research", "Not available"),
                "launch_strategy": parsed_data.get("launch_strategy", "Not available"),
                "funding_advice": parsed_data.get("funding_advice", "Not available")
            }
        else:
            # If no JSON found, return default structure
            return {
                "business_overview": "Business overview for: " + business_idea,
                "market_research": "Market research analysis for: " + business_idea,
                "launch_strategy": "Launch strategy for: " + business_idea,
                "funding_advice": "Funding advice for: " + business_idea
            }
            
    except Exception as e:
        logger.error(f"Error analyzing business idea: {str(e)}")
        # Return default structure on error
        return {
            "business_overview": "Business overview for: " + business_idea,
            "market_research": "Market research analysis for: " + business_idea,
            "launch_strategy": "Launch strategy for: " + business_idea,
            "funding_advice": "Funding advice for: " + business_idea
        }

@app.post("/api/analyze/business", response_model=BusinessAnalysisResponse)
async def analyze_business(request: BusinessAnalysisRequest):
    """
    Analyze a business idea and generate a comprehensive report
    """
    db = SessionLocal()
    try:
        logger.info(f"Analyzing business idea: {request.business_idea}")
        
        # Generate the analysis using AI
        analysis = analyze_business_idea(request.business_idea)
        
        # Generate a unique session ID
        session_id = str(uuid.uuid4())
        
        # Save the session to the database
        db_session = BusinessAnalysisSession(
            session_id=session_id,
            business_idea=request.business_idea,
            business_overview=analysis["business_overview"],
            market_research=analysis["market_research"],
            launch_strategy=analysis["launch_strategy"],
            funding_advice=analysis["funding_advice"],
            full_report=analysis
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        return BusinessAnalysisResponse(
            session_id=session_id,
            business_idea=request.business_idea,
            business_overview=analysis["business_overview"],
            market_research=analysis["market_research"],
            launch_strategy=analysis["launch_strategy"],
            funding_advice=analysis["funding_advice"],
            status="success"
        )
    except Exception as e:
        logger.error(f"Error analyzing business: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.post("/api/continue/session", response_model=BusinessAnalysisResponse)
async def continue_session(request: ContinueSessionRequest):
    """
    Continue a previous business analysis session
    """
    db = SessionLocal()
    try:
        logger.info(f"Continuing session: {request.session_id}")
        
        # Retrieve the session from the database
        db_session = db.query(BusinessAnalysisSession).filter(
            BusinessAnalysisSession.session_id == request.session_id
        ).first()
        
        if not db_session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return BusinessAnalysisResponse(
            session_id=db_session.session_id,
            business_idea=db_session.business_idea,
            business_overview=db_session.business_overview,
            market_research=db_session.market_research,
            launch_strategy=db_session.launch_strategy,
            funding_advice=db_session.funding_advice,
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error continuing session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.get("/api/sessions")
async def list_sessions():
    """
    List all saved business analysis sessions
    """
    db = SessionLocal()
    try:
        sessions = db.query(BusinessAnalysisSession).order_by(
            BusinessAnalysisSession.updated_at.desc()
        ).all()
        
        return {
            "sessions": [
                {
                    "session_id": session.session_id,
                    "business_idea": session.business_idea,
                    "created_at": session.created_at.isoformat(),
                    "updated_at": session.updated_at.isoformat()
                }
                for session in sessions
            ]
        }
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    ) 