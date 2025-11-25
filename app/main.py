"""
FastAPI Semantic Image Retrieval API
Simple demo version
"""

import io
import os
import time

# Load environment variables
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image

from app.model_manager import model_manager
from app.utils import (
    ensure_vector_db_exists,
    generate_vector_filename,
    get_user_vectors,
    parse_filename,
    save_vector,
    search_similar_vectors,
)


load_dotenv(dotenv_path="deployment/.env")

# Configuration
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "__vector_db")
MAX_IMAGE_SIZE_MB = int(os.getenv("MAX_IMAGE_SIZE_MB", "10"))
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024

# Initialize FastAPI app
app = FastAPI(
    title="Semantic Image Retrieval API",
    description="API for semantic image search using SigLIP model",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event():
    """Khởi tạo khi start API"""
    print("🚀 Starting Semantic Image Retrieval API...")
    ensure_vector_db_exists(VECTOR_DB_PATH)
    # Model sẽ tự động load thông qua singleton pattern
    print(f"📁 Vector DB path: {VECTOR_DB_PATH}")
    print(f"🎯 Model device: {model_manager.device}")
    print(f"📐 Embedding dimension: {model_manager.embedding_dim}")
    print("✅ API is ready!")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Semantic Image Retrieval API",
        "version": "1.0.0",
        "endpoints": {
            "extract": "/extract - Extract image features",
            "search": "/search - Search similar images",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_device": str(model_manager.device),
        "embedding_dim": model_manager.embedding_dim,
        "vector_db_path": VECTOR_DB_PATH,
    }


@app.post("/extract")
async def extract_features(
    user_id: str = Form(..., description="User ID"),
    image_id: str = Form(..., description="Image ID"),
    file: UploadFile = File(..., description="Image file"),
):
    """
    Extract features from an image and save to vector database

    Args:
        user_id: User ID
        image_id: Image ID
        file: Image file (JPEG, PNG, WebP)

    Returns:
        JSON response with extraction results
    """
    start_time = time.time()

    try:
        # Validate file size
        contents = await file.read()
        if len(contents) > MAX_IMAGE_SIZE_BYTES:
            raise HTTPException(
                status_code=400, detail=f"File size exceeds {MAX_IMAGE_SIZE_MB}MB limit"
            )

        # Validate image format
        try:
            image = Image.open(io.BytesIO(contents))
            image = image.convert("RGB")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")

        # Extract embedding
        embedding = model_manager.extract_image_embedding(image)

        # Generate filename and save vector
        filename = generate_vector_filename(user_id, image_id)
        filepath = os.path.join(VECTOR_DB_PATH, filename)
        save_vector(embedding, filepath)

        processing_time = (time.time() - start_time) * 1000  # Convert to ms

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Features extracted successfully",
                "data": {
                    "vector_filename": filename,
                    "user_id": user_id,
                    "image_id": image_id,
                    "vector_dimension": model_manager.embedding_dim,
                    "processing_time_ms": round(processing_time, 2),
                },
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/search")
async def search_images(
    user_id: str = Form(..., description="User ID"),
    query: str = Form(..., description="Search query text"),
    top_k: int = Form(10, description="Number of results to return", ge=1, le=2000),
):
    """
    Search for similar images using text query

    Args:
        user_id: User ID
        query: Search query text
        top_k: Number of results to return (1-100)

    Returns:
        JSON response with search results
    """
    start_time = time.time()

    try:
        # Validate query
        if not query or len(query.strip()) == 0:
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        if len(query) > 500:
            raise HTTPException(
                status_code=400, detail="Query too long (max 500 characters)"
            )

        # Extract text embedding
        query_embedding = model_manager.extract_text_embedding(query)
        query_vector = query_embedding.numpy().flatten()

        # Get all vectors for this user
        user_vectors = get_user_vectors(VECTOR_DB_PATH, user_id)

        if not user_vectors:
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "message": "No images found for this user",
                    "data": {
                        "query": query,
                        "user_id": user_id,
                        "total_images": 0,
                        "results": [],
                        "processing_time_ms": 0,
                    },
                },
            )

        # Search for similar vectors
        similar_vectors = search_similar_vectors(query_vector, user_vectors, top_k)

        # Format results
        results = []
        for filename, score in similar_vectors:
            parsed = parse_filename(filename)
            results.append(
                {
                    "image_id": parsed.get("image_id", "unknown"),
                    "vector_filename": filename,
                    "similarity_score": round(float(score), 4),
                }
            )

        processing_time = (time.time() - start_time) * 1000  # Convert to ms

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Search completed successfully",
                "data": {
                    "query": query,
                    "user_id": user_id,
                    "total_images": len(user_vectors),
                    "returned_results": len(results),
                    "results": results,
                    "processing_time_ms": round(processing_time, 2),
                },
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/vectors/{user_id}")
async def list_user_vectors(user_id: str):
    """
    List all vectors for a specific user

    Args:
        user_id: User ID

    Returns:
        JSON response with list of vectors
    """
    try:
        user_vectors = get_user_vectors(VECTOR_DB_PATH, user_id)

        vector_list = []
        for filename, _ in user_vectors:
            parsed = parse_filename(filename)
            vector_list.append(
                {
                    "vector_filename": filename,
                    "image_id": parsed.get("image_id", "unknown"),
                    "uuid": parsed.get("uuid", "unknown"),
                }
            )

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": {
                    "user_id": user_id,
                    "total_vectors": len(vector_list),
                    "vectors": vector_list,
                },
            },
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8386"))
    uvicorn.run(app, host=host, port=port)
