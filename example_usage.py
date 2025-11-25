"""
Ví dụ sử dụng API với Python
"""
import requests
import time
from pathlib import Path

# API Configuration
API_URL = "http://localhost:8000"
USER_ID = "demo_user"

def print_separator(title=""):
    """In dòng phân cách"""
    print("\n" + "=" * 70)
    if title:
        print(f"  {title}")
        print("=" * 70)


def example_1_health_check():
    """Example 1: Kiểm tra health của API"""
    print_separator("Example 1: Health Check")
    
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")


def example_2_extract_single_image(image_path: str):
    """Example 2: Trích xuất features từ một ảnh"""
    print_separator("Example 2: Extract Features from Single Image")
    
    if not Path(image_path).exists():
        print(f"❌ Image not found: {image_path}")
        return None
    
    print(f"📤 Uploading image: {image_path}")
    
    with open(image_path, 'rb') as f:
        response = requests.post(
            f"{API_URL}/extract",
            data={
                'user_id': USER_ID,
                'image_id': Path(image_path).stem  # Lấy tên file làm image_id
            },
            files={'file': f}
        )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if result.get('success'):
        print("✅ Success!")
        print(f"   Vector file: {result['data']['vector_filename']}")
        print(f"   Dimension: {result['data']['vector_dimension']}")
        print(f"   Processing time: {result['data']['processing_time_ms']}ms")
        return result['data']['vector_filename']
    else:
        print(f"❌ Failed: {result}")
        return None


def example_3_extract_multiple_images(image_folder: str):
    """Example 3: Trích xuất features từ nhiều ảnh"""
    print_separator("Example 3: Extract Features from Multiple Images")
    
    folder_path = Path(image_folder)
    if not folder_path.exists():
        print(f"❌ Folder not found: {image_folder}")
        return
    
    # Lấy tất cả file ảnh
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
    image_files = [
        f for f in folder_path.iterdir() 
        if f.is_file() and f.suffix.lower() in image_extensions
    ]
    
    print(f"📁 Found {len(image_files)} images in folder")
    
    success_count = 0
    total_time = 0
    
    for i, image_file in enumerate(image_files, 1):
        print(f"\n[{i}/{len(image_files)}] Processing: {image_file.name}")
        
        with open(image_file, 'rb') as f:
            start_time = time.time()
            response = requests.post(
                f"{API_URL}/extract",
                data={
                    'user_id': USER_ID,
                    'image_id': image_file.stem
                },
                files={'file': f}
            )
            elapsed = time.time() - start_time
            total_time += elapsed
        
        if response.status_code == 200:
            success_count += 1
            print(f"   ✅ Done ({elapsed:.2f}s)")
        else:
            print(f"   ❌ Failed: {response.json()}")
    
    print(f"\n📊 Summary:")
    print(f"   Total: {len(image_files)} images")
    print(f"   Success: {success_count}")
    print(f"   Failed: {len(image_files) - success_count}")
    print(f"   Total time: {total_time:.2f}s")
    print(f"   Average time: {total_time/len(image_files):.2f}s per image")


def example_4_search(query: str, top_k: int = 5):
    """Example 4: Tìm kiếm ảnh bằng text"""
    print_separator(f"Example 4: Search with Query '{query}'")
    
    response = requests.post(
        f"{API_URL}/search",
        data={
            'user_id': USER_ID,
            'query': query,
            'top_k': top_k
        }
    )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if result.get('success'):
        data = result['data']
        print(f"✅ Search completed!")
        print(f"   Query: {data['query']}")
        print(f"   Total images: {data['total_images']}")
        print(f"   Results returned: {data['returned_results']}")
        print(f"   Processing time: {data['processing_time_ms']}ms")
        
        if data['results']:
            print(f"\n   🏆 Top {len(data['results'])} Results:")
            for i, item in enumerate(data['results'], 1):
                print(f"   {i}. Image ID: {item['image_id']}")
                print(f"      Similarity: {item['similarity_score']:.4f}")
                print(f"      Vector: {item['vector_filename']}")
                print()
        else:
            print("   No results found")
    else:
        print(f"❌ Failed: {result}")


def example_5_list_vectors():
    """Example 5: Liệt kê tất cả vectors của user"""
    print_separator("Example 5: List All User Vectors")
    
    response = requests.get(f"{API_URL}/vectors/{USER_ID}")
    
    print(f"Status: {response.status_code}")
    result = response.json()
    
    if result.get('success'):
        data = result['data']
        print(f"✅ User: {data['user_id']}")
        print(f"   Total vectors: {data['total_vectors']}")
        
        if data['vectors']:
            print(f"\n   📋 Vectors:")
            for i, vector in enumerate(data['vectors'][:10], 1):  # Show first 10
                print(f"   {i}. {vector['image_id']} ({vector['vector_filename']})")
            
            if data['total_vectors'] > 10:
                print(f"   ... and {data['total_vectors'] - 10} more")
    else:
        print(f"❌ Failed: {result}")


def example_6_multiple_searches():
    """Example 6: Thử nhiều queries khác nhau"""
    print_separator("Example 6: Multiple Search Queries")
    
    queries = [
        "a cute cat",
        "a dog playing in the park",
        "beautiful sunset",
        "city skyline at night",
        "food on a plate"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n[{i}/{len(queries)}] Query: '{query}'")
        
        response = requests.post(
            f"{API_URL}/search",
            data={
                'user_id': USER_ID,
                'query': query,
                'top_k': 3
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            data = result['data']
            
            if data['results']:
                best_match = data['results'][0]
                print(f"   🏆 Best match: {best_match['image_id']} (score: {best_match['similarity_score']:.4f})")
                print(f"   📊 Found {data['returned_results']} results in {data['processing_time_ms']}ms")
            else:
                print(f"   ❌ No results")
        else:
            print(f"   ❌ Error: {response.status_code}")


def main():
    """Main function với menu examples"""
    print("""
    ╔════════════════════════════════════════════════════════════════════╗
    ║     Semantic Image Retrieval API - Python Usage Examples          ║
    ╚════════════════════════════════════════════════════════════════════╝
    """)
    
    print("⚠️  Make sure API is running on http://localhost:8000")
    print("   Run: ./run.sh or uvicorn app.main:app --reload")
    print()
    
    # Example 1: Health check
    try:
        example_1_health_check()
    except Exception as e:
        print(f"\n❌ Cannot connect to API: {e}")
        print("   Please start the API first!")
        return
    
    # Menu
    print("\n\n" + "=" * 70)
    print("Choose an example to run:")
    print("=" * 70)
    print("1. Extract single image")
    print("2. Extract multiple images from folder")
    print("3. Search with text query")
    print("4. List all user vectors")
    print("5. Multiple search queries")
    print("6. Run all examples (with demo data)")
    print("0. Exit")
    print("=" * 70)
    
    choice = input("\nEnter your choice (0-6): ").strip()
    
    if choice == "1":
        image_path = input("Enter image path: ").strip()
        example_2_extract_single_image(image_path)
        
    elif choice == "2":
        folder_path = input("Enter folder path: ").strip()
        example_3_extract_multiple_images(folder_path)
        
    elif choice == "3":
        query = input("Enter search query: ").strip()
        top_k = input("Top K results (default 5): ").strip() or "5"
        example_4_search(query, int(top_k))
        
    elif choice == "4":
        example_5_list_vectors()
        
    elif choice == "5":
        example_6_multiple_searches()
        
    elif choice == "6":
        print("\n⚠️  This requires demo images in a 'demo_images' folder")
        print("   Please run examples 1-5 individually with your own data")
        
    elif choice == "0":
        print("\n👋 Goodbye!")
        
    else:
        print("\n❌ Invalid choice")
    
    print("\n" + "=" * 70)
    print("✅ Done!")
    print("=" * 70)


if __name__ == "__main__":
    main()

