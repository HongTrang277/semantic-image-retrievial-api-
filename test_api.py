"""
Script đơn giản để test API
"""

import sys
from pathlib import Path

import requests


API_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint"""
    print("🔍 Testing /health endpoint...")
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"   {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print("   Make sure API is running with: uvicorn app.main:app --reload")
        return False


def test_extract(image_path: str):
    """Test extract endpoint"""
    print(f"\n🔍 Testing /extract endpoint with image: {image_path}")

    if not Path(image_path).exists():
        print(f"❌ Image file not found: {image_path}")
        return False

    try:
        with open(image_path, "rb") as f:
            response = requests.post(
                f"{API_URL}/extract",
                data={"user_id": "test_user", "image_id": "test_image_1"},
                files={"file": f},
            )

        if response.status_code == 200:
            print("✅ Extract successful!")
            data = response.json()
            print(f"   Vector file: {data['data']['vector_filename']}")
            print(f"   Dimension: {data['data']['vector_dimension']}")
            print(f"   Processing time: {data['data']['processing_time_ms']}ms")
            return True
        else:
            print(f"❌ Extract failed: {response.status_code}")
            print(f"   {response.json()}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_search(query: str):
    """Test search endpoint"""
    print(f"\n🔍 Testing /search endpoint with query: '{query}'")

    try:
        response = requests.post(
            f"{API_URL}/search",
            data={"user_id": "test_user", "query": query, "top_k": 5},
        )

        if response.status_code == 200:
            print("✅ Search successful!")
            data = response.json()
            print(f"   Total images: {data['data']['total_images']}")
            print(f"   Results returned: {data['data']['returned_results']}")
            print(f"   Processing time: {data['data']['processing_time_ms']}ms")

            if data["data"]["results"]:
                print("\n   Top results:")
                for i, result in enumerate(data["data"]["results"][:3], 1):
                    print(
                        f"   {i}. {result['image_id']} - Score: {result['similarity_score']}"
                    )
            return True
        else:
            print(f"❌ Search failed: {response.status_code}")
            print(f"   {response.json()}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_list_vectors():
    """Test list vectors endpoint"""
    print(f"\n🔍 Testing /vectors/test_user endpoint...")

    try:
        response = requests.get(f"{API_URL}/vectors/test_user")

        if response.status_code == 200:
            print("✅ List vectors successful!")
            data = response.json()
            print(f"   Total vectors: {data['data']['total_vectors']}")
            return True
        else:
            print(f"❌ List vectors failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("🚀 Semantic Image Retrieval API - Test Script")
    print("=" * 60)

    # Test 1: Health check
    if not test_health():
        sys.exit(1)

    # Test 2: Extract (nếu có ảnh test)
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        test_extract(image_path)
    else:
        print("\n⚠️  Skipping extract test (no image provided)")
        print("   Usage: python test_api.py <path_to_image>")

    # Test 3: List vectors
    test_list_vectors()

    # Test 4: Search
    if len(sys.argv) > 1:
        test_search("a beautiful image")
    else:
        print("\n⚠️  Skipping search test (no vectors uploaded)")

    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
