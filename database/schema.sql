USE newssense_ai;

-- =========================================================
-- NEWS SENSE AI
-- MySQL 5.0.51b Compatible Database Schema
-- =========================================================


-- =========================================================
-- 1. USERS
-- =========================================================

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- =========================================================
-- 2. REGIONS
-- =========================================================

CREATE TABLE IF NOT EXISTS regions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)
) ENGINE=InnoDB;


-- =========================================================
-- 3. CATEGORIES
-- =========================================================

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;


-- =========================================================
-- 4. RSS SOURCES
-- =========================================================

CREATE TABLE IF NOT EXISTS rss_sources (
    id INT AUTO_INCREMENT PRIMARY KEY,

    source_name VARCHAR(150) NOT NULL,

    feed_url VARCHAR(1000) NOT NULL,

    website_url VARCHAR(1000),

    region_id INT NULL,

    category_id INT NULL,

    language VARCHAR(50) DEFAULT 'English',

    is_active TINYINT(1) DEFAULT 1,

    last_fetched_at DATETIME NULL,

    fetch_status ENUM(
        'success',
        'failed',
        'pending'
    ) DEFAULT 'pending',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_rss_region (region_id),
    INDEX idx_rss_category (category_id),

    FOREIGN KEY (region_id)
        REFERENCES regions(id)
        ON DELETE SET NULL,

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
        ON DELETE SET NULL

) ENGINE=InnoDB;


-- =========================================================
-- 5. NEWS
-- =========================================================

CREATE TABLE IF NOT EXISTS news (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    source_id INT NULL,

    region_id INT NULL,

    category_id INT NULL,

    title TEXT NOT NULL,

    short_description TEXT,

    content TEXT,

    image_url VARCHAR(1000),

    article_url VARCHAR(1000) NOT NULL,

    author VARCHAR(255),

    published_at DATETIME NULL,

    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    language VARCHAR(50) DEFAULT 'English',

    keywords TEXT,

    content_hash VARCHAR(64) UNIQUE,

    view_count INT DEFAULT 0,

    save_count INT DEFAULT 0,

    share_count INT DEFAULT 0,

    is_breaking TINYINT(1) DEFAULT 0,

    is_trending TINYINT(1) DEFAULT 0,

    INDEX idx_news_source (source_id),
    INDEX idx_news_region (region_id),
    INDEX idx_news_category (category_id),
    INDEX idx_news_published (published_at),
    INDEX idx_news_trending (is_trending),
    INDEX idx_news_breaking (is_breaking),

    FOREIGN KEY (source_id)
        REFERENCES rss_sources(id)
        ON DELETE SET NULL,

    FOREIGN KEY (region_id)
        REFERENCES regions(id)
        ON DELETE SET NULL,

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
        ON DELETE SET NULL

) ENGINE=InnoDB;


-- =========================================================
-- 6. NEWS CLUSTERS
-- Detect multiple articles about same event/topic
-- =========================================================

CREATE TABLE IF NOT EXISTS news_clusters (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    cluster_title VARCHAR(500),

    topic_keywords TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- =========================================================
-- 7. NEWS CLUSTER MEMBERS
-- =========================================================

CREATE TABLE IF NOT EXISTS news_cluster_members (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    cluster_id BIGINT NOT NULL,

    news_id BIGINT NOT NULL,

    similarity_score DECIMAL(5,4) DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY unique_cluster_news (
        cluster_id,
        news_id
    ),

    FOREIGN KEY (cluster_id)
        REFERENCES news_clusters(id)
        ON DELETE CASCADE,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 8. USER BEHAVIOR
-- Instagram-style behavior tracking
-- =========================================================

CREATE TABLE IF NOT EXISTS user_behavior (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    news_id BIGINT NULL,

    action_type ENUM(
        'search',
        'view',
        'click',
        'read',
        'save',
        'unsave',
        'share',
        'open'
    ) NOT NULL,

    search_query VARCHAR(500) NULL,

    reading_time_seconds INT DEFAULT 0,

    metadata TEXT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_behavior_user (user_id),
    INDEX idx_behavior_news (news_id),
    INDEX idx_behavior_action (action_type),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 9. USER INTERESTS
-- Automatically calculated user preferences
-- =========================================================

CREATE TABLE IF NOT EXISTS user_interests (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    interest_type ENUM(
        'keyword',
        'category',
        'region',
        'source'
    ) NOT NULL,

    interest_value VARCHAR(255) NOT NULL,

    interest_score DECIMAL(8,4) DEFAULT 0,

    interaction_count INT DEFAULT 0,

    last_interaction_at DATETIME NULL,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY unique_user_interest (
        user_id,
        interest_type,
        interest_value
    ),

    INDEX idx_interest_user (user_id),
    INDEX idx_interest_score (interest_score),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 10. SAVED NEWS
-- =========================================================

CREATE TABLE IF NOT EXISTS saved_news (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    news_id BIGINT NOT NULL,

    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY unique_saved_news (
        user_id,
        news_id
    ),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 11. READING HISTORY
-- =========================================================

CREATE TABLE IF NOT EXISTS reading_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    news_id BIGINT NOT NULL,

    reading_time_seconds INT DEFAULT 0,

    completed TINYINT(1) DEFAULT 0,

    first_opened_at DATETIME NULL,

    last_read_at DATETIME NULL,

    INDEX idx_history_user (user_id),
    INDEX idx_history_news (news_id),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 12. AI SUMMARIES
-- LLM is used only for final summarization
-- =========================================================

CREATE TABLE IF NOT EXISTS ai_summaries (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    news_id BIGINT NOT NULL,

    summary TEXT,

    key_points TEXT,

    model_name VARCHAR(100),

    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY unique_news_summary (news_id),

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 13. POINT EXPLANATIONS
-- Detailed explanation when user clicks a point
-- =========================================================

CREATE TABLE IF NOT EXISTS point_explanations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    news_id BIGINT NOT NULL,

    point_text TEXT NOT NULL,

    explanation TEXT NOT NULL,

    model_name VARCHAR(100),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 14. SEARCH HISTORY
-- =========================================================

CREATE TABLE IF NOT EXISTS search_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    search_query VARCHAR(500) NOT NULL,

    result_count INT DEFAULT 0,

    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_search_user (user_id),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- =========================================================
-- 15. NEWS RECOMMENDATIONS
-- Personalized feed
-- =========================================================

CREATE TABLE IF NOT EXISTS news_recommendations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    news_id BIGINT NOT NULL,

    recommendation_score DECIMAL(10,6) DEFAULT 0,

    reason VARCHAR(255),

    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_recommendation_user (
        user_id
    ),

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    FOREIGN KEY (news_id)
        REFERENCES news(id)
        ON DELETE CASCADE

) ENGINE=InnoDB;