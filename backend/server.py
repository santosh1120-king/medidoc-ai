from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import aiofiles
import tempfile
from emergentintegrations.llm.chat import LlmChat, UserMessage, FileContentWithMimeType

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize LLM Chat
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Define Models
class HealthAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_type: str
    analysis_summary: str
    key_insights: List[str]
    health_tips: List[str]
    recommendations: List[str]
    risk_assessments: List[str]
    important_findings: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnalysisResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    analysis_summary: str
    key_insights: List[str]
    health_tips: List[str]
    recommendations: List[str]
    risk_assessments: List[str]
    important_findings: List[str]
    timestamp: datetime

# Helper function to prepare data for MongoDB
def prepare_for_mongo(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data

# Helper function to parse data from MongoDB
def parse_from_mongo(item):
    if isinstance(item.get('timestamp'), str):
        item['timestamp'] = datetime.fromisoformat(item['timestamp'])
    return item

@api_router.get("/")
async def root():
    return {"message": "Health Document Analysis API"}

@api_router.post("/analyze-document", response_model=AnalysisResponse)
async def analyze_document(file: UploadFile = File(...)):
    try:
        # Validate file type
        allowed_types = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Only PDF, DOCX, and TXT files are supported")
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Initialize Gemini chat
            chat = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=f"health_analysis_{uuid.uuid4()}",
                system_message="""You are an expert medical document analyzer specializing in health reports. 
                Provide comprehensive analysis in the following structured format:
                
                SUMMARY: [Comprehensive executive summary of the document]
                
                KEY INSIGHTS: [List 5-10 most important medical insights, each on a new line with bullet points]
                
                HEALTH TIPS: [List 5-10 actionable health tips based on the document, each on a new line with bullet points]
                
                RECOMMENDATIONS: [List 5-10 specific medical recommendations, each on a new line with bullet points]
                
                RISK ASSESSMENTS: [List any potential health risks identified, each on a new line with bullet points]
                
                IMPORTANT FINDINGS: [List critical findings that require attention, each on a new line with bullet points]
                
                Focus on accuracy, clarity, and actionable insights for health professionals."""
            ).with_model("gemini", "gemini-1.5-pro")
            
            # Create file content for analysis
            file_content = FileContentWithMimeType(
                file_path=temp_file_path,
                mime_type=file.content_type
            )
            
            # Analyze the document
            user_message = UserMessage(
                text=f"Please analyze this health document ({file.filename}) and provide a comprehensive medical analysis following the structured format I specified.",
                file_contents=[file_content]
            )
            
            response = await chat.send_message(user_message)
            
            # Parse the structured response
            analysis_text = response.strip()
            
            # Extract sections from the response
            def extract_section(text, section_name):
                try:
                    start = text.find(f"{section_name}:")
                    if start == -1:
                        return []
                    
                    # Find the next section or end of text
                    next_sections = ["SUMMARY:", "KEY INSIGHTS:", "HEALTH TIPS:", "RECOMMENDATIONS:", "RISK ASSESSMENTS:", "IMPORTANT FINDINGS:"]
                    end = len(text)
                    for section in next_sections:
                        pos = text.find(section, start + len(section_name) + 1)
                        if pos != -1 and pos < end:
                            end = pos
                    
                    section_text = text[start + len(section_name) + 1:end].strip()
                    
                    if section_name == "SUMMARY":
                        return section_text
                    else:
                        # Split into list items, filter out empty items
                        items = [item.strip().lstrip('•-*').strip() for item in section_text.split('\n') if item.strip()]
                        return [item for item in items if item and not item.startswith(('SUMMARY:', 'KEY INSIGHTS:', 'HEALTH TIPS:', 'RECOMMENDATIONS:', 'RISK ASSESSMENTS:', 'IMPORTANT FINDINGS:'))]
                except Exception:
                    return [] if section_name != "SUMMARY" else "Analysis completed successfully."
            
            summary = extract_section(analysis_text, "SUMMARY")
            key_insights = extract_section(analysis_text, "KEY INSIGHTS")
            health_tips = extract_section(analysis_text, "HEALTH TIPS")
            recommendations = extract_section(analysis_text, "RECOMMENDATIONS")
            risk_assessments = extract_section(analysis_text, "RISK ASSESSMENTS")
            important_findings = extract_section(analysis_text, "IMPORTANT FINDINGS")
            
            # Create analysis record
            analysis = HealthAnalysis(
                filename=file.filename,
                file_type=file.content_type,
                analysis_summary=summary if isinstance(summary, str) else "Comprehensive health document analysis completed.",
                key_insights=key_insights[:10],  # Limit to 10 items
                health_tips=health_tips[:10],
                recommendations=recommendations[:10],
                risk_assessments=risk_assessments[:10],
                important_findings=important_findings[:10]
            )
            
            # Save to database
            analysis_dict = prepare_for_mongo(analysis.dict())
            await db.health_analyses.insert_one(analysis_dict)
            
            return AnalysisResponse(**analysis.dict())
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except Exception:
                pass
                
    except Exception as e:
        logger.error(f"Error analyzing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing document: {str(e)}")

@api_router.get("/analyses", response_model=List[AnalysisResponse])
async def get_analyses():
    try:
        analyses = await db.health_analyses.find().sort("timestamp", -1).to_list(100)
        parsed_analyses = [parse_from_mongo(analysis) for analysis in analyses]
        return [AnalysisResponse(**analysis) for analysis in parsed_analyses]
    except Exception as e:
        logger.error(f"Error fetching analyses: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching analyses")

@api_router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str):
    try:
        analysis = await db.health_analyses.find_one({"id": analysis_id})
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        parsed_analysis = parse_from_mongo(analysis)
        return AnalysisResponse(**parsed_analysis)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching analysis: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching analysis")

@api_router.delete("/analysis/{analysis_id}")
async def delete_analysis(analysis_id: str):
    try:
        result = await db.health_analyses.delete_one({"id": analysis_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return {"message": "Analysis deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting analysis: {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting analysis")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()