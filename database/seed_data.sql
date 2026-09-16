USE newssense_ai;

-- =========================================
-- REGIONS
-- =========================================

INSERT INTO regions (name, slug, description)
VALUES
('Tamil Nadu', 'tamil-nadu', 'News from Tamil Nadu'),
('Other States', 'other-states', 'News from Indian states other than Tamil Nadu'),
('India', 'india', 'National news from India'),
('World', 'world', 'International news');


-- =========================================
-- CATEGORIES
-- =========================================

INSERT INTO categories (name, slug)
VALUES
('Technology', 'technology'),
('Business', 'business'),
('Politics', 'politics'),
('Sports', 'sports'),
('Science', 'science'),
('Education', 'education'),
('Entertainment', 'entertainment'),
('Health', 'health');