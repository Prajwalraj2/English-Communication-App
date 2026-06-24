-- ============================================
-- Database Initialization Script
-- Creates extensions and initial setup
-- ============================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For text search

-- Create test database for automated tests
SELECT 'CREATE DATABASE speakeasy_test'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'speakeasy_test')\gexec
