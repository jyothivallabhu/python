#!/usr/bin/env python3
"""
Test script for FastAPI-React Demo APIs
This script demonstrates how to use all the endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

# Test data
test_user = {
    "username": "testuser",
    "useremail": "test@example.com",
    "password": "testpass123"
}

test_post = {
    "title": "My Test Post",
    "description": "This is a test post"
}

updated_post = {
    "title": "Updated Test Post",
    "description": "This is an updated test post"
}

def test_registration():
    """Test user registration"""
    print("\n=== Testing User Registration ===")
    url = f"{BASE_URL}/auth/register"
    response = requests.post(url, json=test_user)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response

def test_login():
    """Test user login"""
    print("\n=== Testing User Login ===")
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": test_user["username"],
        "password": test_user["password"]
    }
    response = requests.post(url, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()["access_token"]

def test_get_current_user(token):
    """Test get current user info"""
    print("\n=== Testing Get Current User ===")
    url = f"{BASE_URL}/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_create_post(token):
    """Test post creation"""
    print("\n=== Testing Create Post ===")
    url = f"{BASE_URL}/posts"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, json=test_post, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code == 201:
        return response.json()["id"]
    return None

def test_get_all_posts():
    """Test get all posts"""
    print("\n=== Testing Get All Posts ===")
    url = f"{BASE_URL}/posts"
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_get_post(post_id):
    """Test get specific post"""
    print(f"\n=== Testing Get Post {post_id} ===")
    url = f"{BASE_URL}/posts/{post_id}"
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_update_post(token, post_id):
    """Test update post"""
    print(f"\n=== Testing Update Post {post_id} ===")
    url = f"{BASE_URL}/posts/{post_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.put(url, json=updated_post, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_get_user_posts(user_id):
    """Test get user's posts"""
    print(f"\n=== Testing Get User {user_id} Posts ===")
    url = f"{BASE_URL}/users/{user_id}/posts"
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_delete_post(token, post_id):
    """Test delete post"""
    print(f"\n=== Testing Delete Post {post_id} ===")
    url = f"{BASE_URL}/posts/{post_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 204:
        print("Response: Post deleted successfully (No Content)")
    else:
        print(f"Response: {response.text}")

def test_logout(token):
    """Test logout"""
    print("\n=== Testing Logout ===")
    url = f"{BASE_URL}/auth/logout"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    try:
        # Test registration
        test_registration()
        
        # Test login and get token
        token = test_login()
        
        # Test get current user
        user = test_get_current_user(token)
        user_id = user["id"]
        
        # Test create post
        post_id = test_create_post(token)
        
        # Test get all posts
        test_get_all_posts()
        
        # Test get specific post
        if post_id:
            test_get_post(post_id)
            
            # Test update post
            test_update_post(token, post_id)
            
            # Test get user posts
            test_get_user_posts(user_id)
            
            # Test delete post
            test_delete_post(token, post_id)
        
        # Test logout
        test_logout(token)
        
        print("\n=== All Tests Completed ===\n")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server.")
        print("Make sure the server is running at http://localhost:8000")
        print("Run: uvicorn main:app --reload")
    except Exception as e:
        print(f"Error: {e}")
