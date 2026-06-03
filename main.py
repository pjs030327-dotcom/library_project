from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="도서 대출 프로그램 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": "5433",
    "dbname": "postgres",
    "user": "postgres",
    "password": "1234"
}

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"DB 연결 실패: {e}")
        raise e

@app.on_event("startup")
def startup_event():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DROP TABLE IF EXISTS Loans;")
        cursor.execute("DROP TABLE IF EXISTS Books;")
        cursor.execute("DROP TABLE IF EXISTS Users;")
        
        create_tables_query = """
        CREATE TABLE Users (
            user_id SERIAL PRIMARY KEY,
            name VARCHAR(50) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL
        );
        CREATE TABLE Books (
            book_id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            author VARCHAR(100) NOT NULL,
            is_available BOOLEAN DEFAULT TRUE
        );
        CREATE TABLE Loans (
            loan_id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES Users(user_id),
            book_id INTEGER REFERENCES Books(book_id),
            loan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            return_date TIMESTAMP NULL
        );
        """
        cursor.execute(create_tables_query)
        
        cursor.execute("INSERT INTO Users (name, email) VALUES ('지성', 'jiseong@univ.ac.kr');")
        cursor.execute("INSERT INTO Users (name, email) VALUES ('김동기', 'motive@test.com');")
        cursor.execute("INSERT INTO Users (name, email) VALUES ('박선배', 'senior@test.com');")
        
        cursor.execute("INSERT INTO Books (title, author) VALUES ('C언어 시스템 프로그래밍', '데니스 리치');")
        cursor.execute("INSERT INTO Books (title, author) VALUES ('운영체제 공룡책', '실버스캐츠');")
        cursor.execute("INSERT INTO Books (title, author) VALUES ('백야', '표도르 도스토옙스키');")
        cursor.execute("INSERT INTO Books (title, author) VALUES ('데이터베이스 배움터', '홍길동');")
        
        conn.commit()
    except Exception as e:
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

class LoanRequest(BaseModel):
    user_id: int
    book_id: int

@app.post("/loan")
def loan_book(request: LoanRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT is_available FROM Books WHERE book_id = %s;", (request.book_id,))
        book = cursor.fetchone()
        if not book:
            raise HTTPException(status_code=404, detail="해당 도서를 찾을 수 없습니다.")
        if book[0] is False:
            raise HTTPException(status_code=400, detail="이미 대출 중인 도서입니다.")

        cursor.execute("INSERT INTO Loans (user_id, book_id) VALUES (%s, %s);", (request.user_id, request.book_id))
        cursor.execute("UPDATE Books SET is_available = FALSE WHERE book_id = %s;", (request.book_id,))
        
        conn.commit()
        return {"message": "성공적으로 대출되었습니다."}
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"에러 발생: {e}")
    finally:
        cursor.close()
        conn.close()

@app.get("/loans/current")
def get_current_loans():
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        join_query = """
            SELECT U.name AS user_name, B.title AS book_title, L.loan_date
            FROM Loans L
            JOIN Users U ON L.user_id = U.user_id
            JOIN Books B ON L.book_id = B.book_id
            WHERE L.return_date IS NULL;
        """
        cursor.execute(join_query)
        return {"current_loans": cursor.fetchall()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"조회 에러: {e}")
    finally:
        cursor.close()
        conn.close()