-- Create test database
CREATE DATABASE semanticdb_test;

-- Enable pgvector extension on main database
CREATE EXTENSION IF NOT EXISTS vector;

-- Connect to test database and enable pgvector
\c semanticdb_test
CREATE EXTENSION IF NOT EXISTS vector;
