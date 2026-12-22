-- V1: Short URL service initial schema
CREATE TABLE IF NOT EXISTS shorturls (
    short_id TEXT PRIMARY KEY,
    original_url TEXT NOT NULL,
    clicks INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
