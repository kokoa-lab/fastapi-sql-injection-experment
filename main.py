from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse
import mysql.connector
import os

app = FastAPI(title="SQL Injection Experiment", version="1.0.0")

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "mysql"),
        user=os.getenv("MYSQL_USER", "root"),
        port=os.getenv("MYSQL_PORT", 3306),
        password=os.getenv("MYSQL_PASSWORD", "password"),
        database=os.getenv("MYSQL_DATABASE", "testdb")
    )

@app.get("/", response_class=HTMLResponse)
async def home():
    """홈페이지 - 로그인 폼"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>SQL Injection 실험</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 600px; margin: 0 auto; }
            .form-group { margin: 15px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input[type="text"], input[type="password"] {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            button {
                background: #007bff;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
            }
            button:hover { background: #0056b3; }
            .warning {
                background: #fff3cd;
                border: 1px solid #ffeaa7;
                padding: 15px;
                border-radius: 4px;
                margin: 20px 0;
            }
            .examples {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 4px;
                margin: 20px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>SQL Injection 실험 프로젝트</h1>

            <div class="warning">
                <strong>⚠️ 경고:</strong> 이 애플리케이션은 교육 목적으로만 사용하세요.
                실제 서비스에서는 절대 이런 취약점을 만들어서는 안됩니다.
            </div>

            <h2>로그인</h2>
            <form action="/login" method="post">
                <div class="form-group">
                    <label for="username">사용자명:</label>
                    <input type="text" id="username" name="username" required>
                </div>

                <div class="form-group">
                    <label for="password">비밀번호:</label>
                    <input type="password" id="password" name="password" required>
                </div>

                <button type="submit">로그인</button>
            </form>

            <div class="examples">
                <h3>SQL Injection 테스트 예시:</h3>
                <p><strong>정상 로그인:</strong></p>
                <ul>
                    <li>사용자명: admin, 비밀번호: password</li>
                    <li>사용자명: user1, 비밀번호: secret</li>
                </ul>

                <p><strong>SQL Injection 시도:</strong></p>
                <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin: 10px 0;">
                    <p><strong>1. 인증 우회:</strong></p>
                    <p>사용자명: <input type="text" value="admin'#" style="width: 200px; padding: 5px; font-family: monospace;" readonly onclick="this.select()"></p>

                    <p><strong>2. 모든 사용자 조회:</strong></p>
                    <p>사용자명: <input type="text" value="' OR 1=1#" style="width: 200px; padding: 5px; font-family: monospace;" readonly onclick="this.select()"></p>

                    <p><strong>3. UNION 공격:</strong></p>
                    <p>사용자명: <input type="text" value="' UNION SELECT username, password, email, 1, 2 FROM users#" style="width: 500px; padding: 5px; font-family: monospace;" readonly onclick="this.select()"></p>
                </div>
            </div>

            <h2>사용자 검색</h2>
            <form action="/search" method="post">
                <div class="form-group">
                    <label for="search_term">사용자명 검색:</label>
                    <input type="text" id="search_term" name="search_term" required>
                </div>
                <button type="submit">검색</button>
            </form>

            <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin: 10px 0;">
                <p><strong>검색 SQL Injection 예시:</strong></p>
                <p>민감한 데이터 유출: <input type="text" value="' UNION SELECT secret_info, 'leaked' FROM sensitive_data#" style="width: 500px; padding: 5px; font-family: monospace;" readonly onclick="this.select()"></p>
                <p>데이터베이스 정보: <input type="text" value="' UNION SELECT version(), database()#" style="width: 400px; padding: 5px; font-family: monospace;" readonly onclick="this.select()"></p>
            </div>
        </div>
    </body>
    </html>
    """

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    """취약한 로그인 엔드포인트 - SQL Injection 가능"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 취약한 쿼리 - 사용자 입력을 직접 문자열에 삽입
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        print(f"실행되는 쿼리: {query}")  # 디버깅용

        cursor.execute(query)
        result = cursor.fetchall()

        cursor.close()
        conn.close()

        if result:
            return {"message": "로그인 성공!", "user_data": result, "executed_query": query}
        else:
            return {"message": "로그인 실패", "executed_query": query}

    except Exception as e:
        return {"error": str(e), "executed_query": query}

@app.post("/search")
async def search_users(search_term: str = Form(...)):
    """취약한 사용자 검색 엔드포인트"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 취약한 쿼리
        query = f"SELECT username, email FROM users WHERE username LIKE '%{search_term}%'"
        print(f"실행되는 쿼리: {query}")

        cursor.execute(query)
        result = cursor.fetchall()

        cursor.close()
        conn.close()

        return {"results": result, "executed_query": query}

    except Exception as e:
        return {"error": str(e), "executed_query": query}

@app.get("/users")
async def get_all_users():
    """모든 사용자 조회 (안전한 엔드포인트)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT username, email FROM users")
        result = cursor.fetchall()

        cursor.close()
        conn.close()

        return {"users": result}

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
