"""
FastAPI interface for Enhanced AI System
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field
import time
import io
from pathlib import Path

from .core import EnhancedAI, AIResponse
from .utils import PerformanceMetrics

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Enhanced AI System - 300% Better than PLLuM",
    description="Next-generation AI system with superior performance",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Enhanced AI system
enhanced_ai = EnhancedAI()

def sanitize_for_json(data):
    """Sanitize data to ensure JSON compatibility"""
    def sanitize_value(value):
        """Convert non-JSON-compliant values to safe alternatives"""
        if isinstance(value, float):
            if value == float('inf'):
                return "infinity"
            elif value == float('-inf'):
                return "-infinity"
            elif value != value:  # NaN check
                return 0.0
        elif isinstance(value, dict):
            return {k: sanitize_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [sanitize_value(v) for v in value]
        return value
    
    return sanitize_value(data)

# Pydantic models for API requests/responses
class TextRequest(BaseModel):
    text: str = Field(..., description="Input text for processing")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    request_type: str = Field("general", description="Type of request")
    user_id: Optional[str] = Field(None, description="User identifier")

class ImageRequest(BaseModel):
    description: str = Field(..., description="Description or question about the image")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    user_id: Optional[str] = Field(None, description="User identifier")

class CodeRequest(BaseModel):
    code: str = Field(..., description="Code to analyze or process")
    language: str = Field("python", description="Programming language")
    task: str = Field("analyze", description="Task to perform on the code")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    user_id: Optional[str] = Field(None, description="User identifier")

class MultiModalRequest(BaseModel):
    text: Optional[str] = Field(None, description="Text input")
    image_description: Optional[str] = Field(None, description="Image description")
    code: Optional[str] = Field(None, description="Code input")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    user_id: Optional[str] = Field(None, description="User identifier")

class UserPreferencesRequest(BaseModel):
    user_id: str = Field(..., description="User identifier")
    preferences: Dict[str, Any] = Field(..., description="User preferences")

class PerformanceResponse(BaseModel):
    stats: Dict[str, Any]
    timestamp: str
    system_status: str

# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint with system information"""
    return {
        "message": "Enhanced AI System - 300% Better than PLLuM",
        "version": "2.0.0",
        "status": "operational",
        "endpoints": {
            "text": "/process-text",
            "image": "/process-image",
            "code": "/process-code",
            "multimodal": "/process-multimodal",
            "performance": "/performance",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Basic system check
        stats = enhanced_ai.get_performance_stats()
        
        # Sanitize stats to ensure JSON compatibility
        sanitized_stats = sanitize_for_json(stats)
        
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "system_stats": sanitized_stats,
            "uptime_seconds": sanitized_stats.get("uptime_seconds", 0)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"System error: {str(e)}")

@app.post("/process-text", response_model=Dict[str, Any])
async def process_text(request: TextRequest):
    """Process text input with Enhanced AI"""
    try:
        start_time = time.time()
        
        # Process the request
        response = await enhanced_ai.process_request(
            input_data=request.text,
            context=request.context,
            request_type=request.request_type
        )
        
        # Update user preferences if user_id provided
        if request.user_id:
            await enhanced_ai.context_manager.update_user_preferences(
                request.user_id, 
                {"last_text_request": time.time()}
            )
        
        # Calculate response time
        response_time = time.time() - start_time
        
        return {
            "success": True,
            "response": response.content,
            "confidence": response.confidence,
            "reasoning": response.reasoning,
            "alternatives": response.alternatives,
            "metadata": sanitize_for_json(response.metadata),
            "response_time": response_time,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Text processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/process-image", response_model=Dict[str, Any])
async def process_image(
    request: ImageRequest,
    file: UploadFile = File(...)
):
    """Process image input with Enhanced AI"""
    try:
        start_time = time.time()
        
        # Read and process image
        image_content = await file.read()
        
        # Create multimodal input
        input_data = {
            "image": image_content,
            "description": request.description
        }
        
        # Process the request
        response = await enhanced_ai.process_request(
            input_data=input_data,
            context=request.context,
            request_type="image_analysis"
        )
        
        # Update user preferences if user_id provided
        if request.user_id:
            await enhanced_ai.context_manager.update_user_preferences(
                request.user_id, 
                {"last_image_request": time.time()}
            )
        
        # Calculate response time
        response_time = time.time() - start_time
        
        return {
            "success": True,
            "response": response.content,
            "confidence": response.confidence,
            "reasoning": response.reasoning,
            "alternatives": response.alternatives,
            "metadata": sanitize_for_json(response.metadata),
            "response_time": response_time,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Image processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/process-code", response_model=Dict[str, Any])
async def process_code(request: CodeRequest):
    """Process code input with Enhanced AI"""
    try:
        start_time = time.time()
        
        # Create code input
        input_data = {
            "code": request.code,
            "language": request.language,
            "task": request.task
        }
        
        # Process the request
        response = await enhanced_ai.process_request(
            input_data=input_data,
            context=request.context,
            request_type="code_analysis"
        )
        
        # Update user preferences if user_id provided
        if request.user_id:
            await enhanced_ai.context_manager.update_user_preferences(
                request.user_id, 
                {"last_code_request": time.time()}
            )
        
        # Calculate response time
        response_time = time.time() - start_time
        
        return {
            "success": True,
            "response": response.content,
            "confidence": response.confidence,
            "reasoning": response.reasoning,
            "alternatives": response.alternatives,
            "metadata": sanitize_for_json(response.metadata),
            "response_time": response_time,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Code processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/process-multimodal", response_model=Dict[str, Any])
async def process_multimodal(request: MultiModalRequest):
    """Process multimodal input with Enhanced AI"""
    try:
        start_time = time.time()
        
        # Build input data
        input_data = {}
        if request.text:
            input_data["text"] = request.text
        if request.image_description:
            input_data["image_description"] = request.image_description
        if request.code:
            input_data["code"] = request.code
        
        # Process the request
        response = await enhanced_ai.process_request(
            input_data=input_data,
            context=request.context,
            request_type="multimodal"
        )
        
        # Update user preferences if user_id provided
        if request.user_id:
            await enhanced_ai.context_manager.update_user_preferences(
                request.user_id, 
                {"last_multimodal_request": time.time()}
            )
        
        # Calculate response time
        response_time = time.time() - start_time
        
        return {
            "success": True,
            "response": response.content,
            "confidence": response.confidence,
            "reasoning": response.reasoning,
            "alternatives": response.alternatives,
            "metadata": sanitize_for_json(response.metadata),
            "response_time": response_time,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Multimodal processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/performance", response_model=PerformanceResponse)
async def get_performance():
    """Get system performance statistics"""
    try:
        stats = enhanced_ai.get_performance_stats()
        context_stats = enhanced_ai.context_manager.get_context_stats()
        
        # Sanitize stats to ensure JSON compatibility
        sanitized_stats = sanitize_for_json(stats)
        sanitized_context_stats = sanitize_for_json(context_stats)
        
        # Combine all statistics
        combined_stats = {
            **sanitized_stats,
            "context_stats": sanitized_context_stats,
            "system_health": "operational"
        }
        
        return PerformanceResponse(
            stats=combined_stats,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            system_status="operational"
        )
    
    except Exception as e:
        logger.error(f"Performance stats error: {e}")
        raise HTTPException(status_code=500, detail=f"Stats error: {str(e)}")

@app.post("/user-preferences")
async def update_user_preferences(request: UserPreferencesRequest):
    """Update user preferences"""
    try:
        await enhanced_ai.context_manager.update_user_preferences(
            request.user_id, 
            request.preferences
        )
        
        return {
            "success": True,
            "message": f"Preferences updated for user {request.user_id}",
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"User preferences update error: {e}")
        raise HTTPException(status_code=500, detail=f"Update error: {str(e)}")

@app.get("/user-preferences/{user_id}")
async def get_user_preferences(user_id: str):
    """Get user preferences"""
    try:
        preferences = await enhanced_ai.context_manager.get_user_preferences(user_id)
        
        return {
            "success": True,
            "user_id": user_id,
            "preferences": preferences,
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"User preferences retrieval error: {e}")
        raise HTTPException(status_code=500, detail=f"Retrieval error: {str(e)}")

@app.post("/optimize")
async def optimize_system(background_tasks: BackgroundTasks):
    """Trigger system optimization in background"""
    try:
        # Add optimization task to background
        background_tasks.add_task(enhanced_ai.optimize_performance)
        
        return {
            "success": True,
            "message": "System optimization started in background",
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Optimization error: {e}")
        raise HTTPException(status_code=500, detail=f"Optimization error: {str(e)}")

@app.post("/reset")
async def reset_system():
    """Reset system metrics and context"""
    try:
        enhanced_ai.reset_metrics()
        enhanced_ai.context_manager.clear_context()
        
        return {
            "success": True,
            "message": "System reset successfully",
            "timestamp": time.time()
        }
    
    except Exception as e:
        logger.error(f"Reset error: {e}")
        raise HTTPException(status_code=500, detail=f"Reset error: {str(e)}")

# Streaming response endpoint for real-time interactions
@app.post("/stream")
async def stream_response(request: TextRequest):
    """Stream AI response in real-time"""
    async def generate_response():
        try:
            # Process request
            response = await enhanced_ai.process_request(
                input_data=request.text,
                context=request.context,
                request_type=request.request_type
            )
            
            # Stream response word by word
            words = response.content.split()
            for i, word in enumerate(words):
                yield f"data: {json.dumps({'word': word, 'index': i, 'total': len(words)})}\n\n"
                await asyncio.sleep(0.1)  # Simulate streaming
            
            # Send completion signal
            yield f"data: {json.dumps({'status': 'complete', 'confidence': response.confidence})}\n\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_response(),
        media_type="text/plain",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "src.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 