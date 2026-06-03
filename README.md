# 📚 도서 대출 관리 시스템 (DB 과제)

본 프로젝트는 **PostgreSQL**과 **FastAPI**를 연동하여 구현한 웹 서비스 기반 도서 대출 관리 프로그램입니다.

## 🛠 기술 스택
- **DB**: PostgreSQL (Docker)
- **Backend**: Python FastAPI, psycopg2
- **Frontend**: HTML5, Bootstrap 5
- **AI Tool**: Claude Code 활용 (트랜잭션 설계 및 디버깅 가이드)

## 🔍 데이터베이스 핵심 구현
1. **Relation**: Users, Books, Loans 테이블 간의 FK 관계 및 PK 설정 완료
2. **Query**: JOIN 쿼리를 활용한 실시간 대출 현황 조회 기능 구현
3. **Transaction**: 도서 대출 시 '이력 추가'와 '재고 수정'을 하나의 트랜잭션으로 원자적 처리

## 📈 실행 결과
![결과 화면](./my_result.png)