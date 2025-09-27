import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
import json

def test_health_endpoint():
    """Test the health endpoint"""
    with app.test_client() as client:
        response = client.get('/api/health')
        print(f"Health endpoint status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"Health check response: {json.dumps(data, indent=2)}")
        else:
            print(f"Error response: {response.get_data(as_text=True)}")

def test_search_endpoint():
    """Test the search endpoint with a simple query"""
    with app.test_client() as client:
        test_data = {
            "query": "machine learning",
            "max_results": 5,
            "search_type": "semantic"
        }
        
        response = client.post('/api/search', 
                             data=json.dumps(test_data),
                             content_type='application/json')
        
        print(f"Search endpoint status: {response.status_code}")
        if response.status_code == 200:
            data = response.get_json()
            print(f"Search results count: {data.get('total_results', 0)}")
        else:
            print(f"Error response: {response.get_data(as_text=True)}")

if __name__ == '__main__':
    print("Testing Flask API endpoints...")
    test_health_endpoint()
    print("\n" + "="*50 + "\n")
    test_search_endpoint()