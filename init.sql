-- 데이터베이스 초기화 스크립트

CREATE DATABASE IF NOT EXISTS testdb;
USE testdb;

-- 사용자 테이블 생성
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 테스트 데이터 삽입
INSERT INTO users (username, password, email) VALUES
('admin', 'password', 'admin@example.com'),
('user1', 'secret', 'user1@example.com'),
('user2', 'mypass', 'user2@example.com'),
('john_doe', 'john123', 'john@example.com'),
('alice', 'alice456', 'alice@example.com'),
('bob', 'bob789', 'bob@example.com');

-- 추가 테이블 (더 복잡한 SQL Injection 테스트용)
CREATE TABLE IF NOT EXISTS sensitive_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    secret_info VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

INSERT INTO sensitive_data (user_id, secret_info) VALUES
(1, 'Admin secret key: ABC123XYZ'),
(2, 'User1 private token: TOKEN456'),
(4, 'John confidential data: CONF789');
