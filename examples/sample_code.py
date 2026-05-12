"""
示例代码 — 包含多种常见问题，用于演示 CodeReview Agent 的检测能力
"""

# ❌ 示例1: SQL 注入 + O(n²) 复杂度
import sqlite3

def get_user(username, password):
    conn = sqlite3.connect("users.db")
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    result = conn.execute(query).fetchone()
    data = []
    for i in range(len(result)):
        data.append(result[i])
    return data

def find_duplicates(items):
    result = []
    for i in range(len(items)):
        for j in range(len(items)):
            if items[i] == items[j] and i != j:
                result.append(items[i])
    return result


# ❌ 示例2: 硬编码密钥 + 无错误处理
import requests

API_KEY = "sk-abcdef123456"  # 硬编码敏感信息

def call_api(data):
    r = requests.post("https://api.example.com/v1", 
                      headers={"Authorization": API_KEY}, 
                      json=data)
    return r.json()
