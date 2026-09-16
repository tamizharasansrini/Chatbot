import os
import sys
import time
import hashlib
import requests
import feedparser
from datetime import datetime

# =========================================================
# FIX WINDOWS CONSOLE ENCODING (cp1252 -> utf-8)
# =========================================================

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# =========================================================
# PROJECT ROOT
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# =========================================================
# DATABASE
# =========================================================

from database.db import get_connection


# =========================================================
# RSS REQUEST SETTINGS
# =========================================================

REQUEST_TIMEOUT = 20

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 "
        "(Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "Chrome/151.0 Safari/537.36"
    )
}


# =========================================================
# CATEGORY DETECTION
# =========================================================

CATEGORY_KEYWORDS = {

    "technology": [
        "technology",
        "tech",
        "ai",
        "artificial intelligence",
        "machine learning",
        "software",
        "hardware",
        "computer",
        "smartphone",
        "iphone",
        "android",
        "google",
        "microsoft",
        "apple",
        "amazon",
        "robot",
        "cyber",
        "internet",
        "digital",
        "startup",
        "app",
        "data",
        "cloud",
        "semiconductor",
        "chip"
    ],

    "business": [
        "business",
        "economy",
        "economic",
        "market",
        "stock",
        "shares",
        "company",
        "companies",
        "finance",
        "financial",
        "bank",
        "banking",
        "investment",
        "investor",
        "revenue",
        "profit",
        "loss",
        "trade",
        "industry",
        "corporate",
        "ipo"
    ],

    "politics": [
        "politics",
        "political",
        "election",
        "minister",
        "government",
        "parliament",
        "mla",
        "mp",
        "chief minister",
        "prime minister",
        "congress",
        "bjp",
        "dmk",
        "admk",
        "president",
        "party",
        "vote",
        "voting",
        "poll"
    ],

    "sports": [
        "sport",
        "sports",
        "cricket",
        "football",
        "soccer",
        "tennis",
        "hockey",
        "basketball",
        "olympic",
        "olympics",
        "ipl",
        "fifa",
        "match",
        "tournament",
        "player",
        "team",
        "coach",
        "medal",
        "world cup"
    ],

    "science": [
        "science",
        "scientist",
        "research",
        "space",
        "nasa",
        "isro",
        "astronomy",
        "physics",
        "chemistry",
        "biology",
        "climate",
        "environment",
        "planet",
        "moon",
        "mars",
        "satellite",
        "discovery"
    ],

    "education": [
        "education",
        "school",
        "college",
        "university",
        "student",
        "students",
        "exam",
        "examination",
        "neet",
        "jee",
        "teacher",
        "teachers",
        "education board",
        "admission",
        "degree",
        "course",
        "scholarship"
    ],

    "entertainment": [
        "entertainment",
        "movie",
        "movies",
        "film",
        "cinema",
        "actor",
        "actress",
        "director",
        "bollywood",
        "hollywood",
        "kollywood",
        "music",
        "song",
        "singer",
        "celebrity",
        "tv",
        "television",
        "series",
        "web series"
    ],

    "health": [
        "health",
        "medical",
        "medicine",
        "hospital",
        "doctor",
        "doctors",
        "disease",
        "diseases",
        "cancer",
        "covid",
        "virus",
        "vaccine",
        "vaccination",
        "healthcare",
        "treatment",
        "patient",
        "patients",
        "mental health",
        "fitness"
    ]
}


# =========================================================
# CATEGORY DETECTION FUNCTION
# =========================================================

def detect_category(title, description):

    text = (
        (title or "") + " " +
        (description or "")
    ).lower()

    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            if keyword in text:

                # Exact keyword match
                score += 1

        scores[category] = score

    # No matching category
    if not scores:
        return None

    best_category = max(
        scores,
        key=scores.get
    )

    # No keyword found
    if scores[best_category] == 0:
        return None

    return best_category


# =========================================================
# CONTENT HASH
# =========================================================

def generate_content_hash(title, url):

    raw = (
        str(title or "") +
        "|" +
        str(url or "")
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


# =========================================================
# CLEAN TEXT
# =========================================================

def clean_text(value):

    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    return str(value).strip()


# =========================================================
# PARSE DATE
# =========================================================

def parse_date(entry):

    try:

        if hasattr(entry, "published_parsed"):

            if entry.published_parsed:

                return datetime(
                    *entry.published_parsed[:6]
                )

        if hasattr(entry, "updated_parsed"):

            if entry.updated_parsed:

                return datetime(
                    *entry.updated_parsed[:6]
                )

    except Exception as e:

        print(
            "Date parse warning:",
            e
        )

    return None


# =========================================================
# GET IMAGE
# =========================================================

def get_image_url(entry):

    # media_content
    try:

        media_content = entry.get(
            "media_content"
        )

        if media_content:

            for media in media_content:

                url = media.get("url")

                if url:
                    return url

    except Exception:
        pass

    # media_thumbnail
    try:

        media_thumbnail = entry.get(
            "media_thumbnail"
        )

        if media_thumbnail:

            for media in media_thumbnail:

                url = media.get("url")

                if url:
                    return url

    except Exception:
        pass

    # enclosures
    try:

        enclosures = entry.get(
            "enclosures"
        )

        if enclosures:

            for enclosure in enclosures:

                url = enclosure.get("href")

                if not url:
                    url = enclosure.get("url")

                if url:
                    return url

    except Exception:
        pass

    return ""


# =========================================================
# FETCH RSS FEED
# =========================================================

def fetch_rss_feed(
    source_name,
    feed_url,
    region_id
):

    print()
    print("-" * 70)
    print("SOURCE :", source_name)
    print("REGION ID :", region_id)
    print("FEED :", feed_url)
    print("-" * 70)

    try:

        response = requests.get(
            feed_url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        feed = feedparser.parse(
            response.content
        )

        if feed.bozo:

            print(
                "RSS warning:",
                feed.bozo_exception
            )

        entries = feed.entries

        print(
            "Articles found:",
            len(entries)
        )

        articles = []

        for entry in entries:

            title = clean_text(
                entry.get("title")
            )

            if not title:
                continue

            description = clean_text(
                entry.get("summary")
                or entry.get("description")
            )

            url = clean_text(
                entry.get("link")
            )

            image_url = get_image_url(
                entry
            )

            published_at = parse_date(
                entry
            )

            category = detect_category(
                title,
                description
            )

            article = {

                "title": title,

                "description": description,

                "url": url,

                "image_url": image_url,

                "published_at": published_at,

                "region_id": region_id,

                "category": category,

                "source": source_name
            }

            articles.append(article)

        return articles

    except requests.exceptions.Timeout:

        print(
            "RSS Error: Request timeout"
        )

        return []

    except requests.exceptions.RequestException as e:

        print(
            "RSS Request Error:",
            e
        )

        return []

    except Exception as e:

        print(
            "RSS Parsing Error:",
            e
        )

        return []


# =========================================================
# GET ACTIVE RSS SOURCES
# =========================================================

def get_rss_sources():

    connection = get_connection()

    if connection is None:

        print(
            "Database connection failed."
        )

        return []

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT
                id,
                source_name,
                feed_url,
                website_url,
                region_id,
                category_id,
                language,
                is_active
            FROM rss_sources
            WHERE is_active = 1
              AND feed_url IS NOT NULL
              AND feed_url <> ''
            ORDER BY id
            """
        )

        return cursor.fetchall()

    except Exception as e:

        print(
            "RSS source error:",
            e
        )

        return []

    finally:

        cursor.close()
        connection.close()


# =========================================================
# GET REGION NAME
# =========================================================

def get_region_name(
    cursor,
    region_id
):

    cursor.execute(
        """
        SELECT name
        FROM regions
        WHERE id = %s
        """,
        (region_id,)
    )

    result = cursor.fetchone()

    if result:

        return result[0]

    return "Unknown"


# =========================================================
# GET CATEGORY ID
# =========================================================

def get_category_id(
    cursor,
    category
):

    if not category:

        return None

    cursor.execute(
        """
        SELECT id
        FROM categories
        WHERE slug = %s
        """,
        (category,)
    )

    result = cursor.fetchone()

    if result:

        return result[0]

    return None


# =========================================================
# GET OR CREATE SOURCE
# =========================================================

def get_or_create_source(
    cursor,
    source_name,
    feed_url,
    website_url,
    region_id
):

    cursor.execute(
        """
        SELECT id
        FROM rss_sources
        WHERE feed_url = %s
        """,
        (feed_url,)
    )

    result = cursor.fetchone()

    if result:

        source_id = result[0]

        cursor.execute(
            """
            UPDATE rss_sources
            SET
                source_name = %s,
                website_url = %s,
                region_id = %s,
                last_fetched_at = NOW(),
                fetch_status = 'success'
            WHERE id = %s
            """,
            (
                source_name,
                website_url,
                region_id,
                source_id
            )
        )

        return source_id

    cursor.execute(
        """
        INSERT INTO rss_sources
        (
            source_name,
            feed_url,
            website_url,
            region_id,
            language,
            is_active,
            last_fetched_at,
            fetch_status
        )
        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            'English',
            1,
            NOW(),
            'success'
        )
        """,
        (
            source_name,
            feed_url,
            website_url,
            region_id
        )
    )

    return cursor.lastrowid


# =========================================================
# SAVE SINGLE ARTICLE
# =========================================================

def save_article(article):

    connection = get_connection()

    if connection is None:

        print(
            "Database connection failed."
        )

        return False

    cursor = connection.cursor()

    try:

        title = clean_text(
            article.get("title")
        )

        description = clean_text(
            article.get("description")
        )

        url = clean_text(
            article.get("url")
        )

        image_url = clean_text(
            article.get("image_url")
        )

        published_at = article.get(
            "published_at"
        )

        region_id = article.get(
            "region_id"
        )

        category = article.get(
            "category"
        )

        source_name = clean_text(
            article.get("source")
        )

        # -------------------------------------------------
        # HASH
        # -------------------------------------------------

        content_hash = generate_content_hash(
            title,
            url
        )

        # -------------------------------------------------
        # DUPLICATE CHECK
        # -------------------------------------------------

        cursor.execute(
            """
            SELECT id
            FROM news
            WHERE content_hash = %s
            """,
            (content_hash,)
        )

        existing = cursor.fetchone()

        if existing:

            print(
                "Already exists:",
                title[:70]
            )

            return False

        # -------------------------------------------------
        # CATEGORY
        # -------------------------------------------------

        category_id = get_category_id(
            cursor,
            category
        )

        # -------------------------------------------------
        # SOURCE
        # -------------------------------------------------

        cursor.execute(
            """
            SELECT
                id,
                website_url
            FROM rss_sources
            WHERE source_name = %s
              AND region_id = %s
            LIMIT 1
            """,
            (
                source_name,
                region_id
            )
        )

        source_result = cursor.fetchone()

        if source_result:

            source_id = source_result[0]

        else:

            source_id = get_or_create_source(
                cursor,
                source_name,
                "",
                "",
                region_id
            )

        # -------------------------------------------------
        # INSERT
        # -------------------------------------------------

        cursor.execute(
            """
            INSERT INTO news
            (
                source_id,
                region_id,
                category_id,
                title,
                short_description,
                image_url,
                article_url,
                published_at,
                keywords,
                content_hash
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                source_id,
                region_id,
                category_id,
                title,
                description,
                image_url,
                url,
                published_at,
                category,
                content_hash
            )
        )

        connection.commit()

        print(
            "Inserted:",
            title[:70]
        )

        print(
            "   Region ID :",
            region_id
        )

        print(
            "   Category  :",
            category
        )

        print(
            "   Category ID:",
            category_id
        )

        return True

    except Exception as e:

        connection.rollback()

        print(
            "Insert error:",
            e
        )

        return False

    finally:

        cursor.close()
        connection.close()


# =========================================================
# UPDATE RSS SOURCE STATUS
# =========================================================

def update_source_status(
    source_id,
    status
):

    connection = get_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            UPDATE rss_sources
            SET
                last_fetched_at = NOW(),
                fetch_status = %s
            WHERE id = %s
            """,
            (
                status,
                source_id
            )
        )

        connection.commit()

    except Exception as e:

        connection.rollback()

        print(
            "Status update error:",
            e
        )

    finally:

        cursor.close()
        connection.close()


# =========================================================
# MAIN RSS FETCHER
# =========================================================

def main():

    print()
    print("=" * 75)
    print(
        "              NEWS SENSE AI - RSS NEWS"
    )
    print("=" * 75)

    print()
    print(
        "Mode : RSS ONLY"
    )

    print(
        "API  : DISABLED"
    )

    print()

    sources = get_rss_sources()

    if not sources:

        print(
            "No active RSS sources found."
        )

        return

    print(
        "RSS Sources:",
        len(sources)
    )

    print("=" * 75)

    all_articles = []

    # -----------------------------------------------------
    # FETCH EACH RSS SOURCE
    # -----------------------------------------------------

    for source in sources:

        source_id = source["id"]

        source_name = source[
            "source_name"
        ]

        feed_url = source[
            "feed_url"
        ]

        website_url = source[
            "website_url"
        ]

        region_id = source[
            "region_id"
        ]

        print()
        print(
            "Fetching:",
            source_name
        )

        articles = fetch_rss_feed(
            source_name,
            feed_url,
            region_id
        )

        if articles:

            update_source_status(
                source_id,
                "success"
            )

            for article in articles:

                article[
                    "source_id"
                ] = source_id

                article[
                    "website_url"
                ] = website_url

                all_articles.append(
                    article
                )

        else:

            update_source_status(
                source_id,
                "failed"
            )

        # Small delay between feeds
        time.sleep(2)

    # -----------------------------------------------------
    # DISPLAY ARTICLES
    # -----------------------------------------------------

    print()
    print("=" * 75)
    print(
        "              FETCHED RSS NEWS"
    )
    print("=" * 75)

    print(
        "Total articles:",
        len(all_articles)
    )

    print("=" * 75)

    for index, article in enumerate(
        all_articles,
        start=1
    ):

        print()
        print(
            "#" + str(index)
        )

        print(
            "TITLE    :",
            article["title"][:100]
        )

        print(
            "SOURCE   :",
            article["source"]
        )

        print(
            "REGION ID:",
            article["region_id"]
        )

        print(
            "CATEGORY :",
            article["category"]
            or "general"
        )

        print(
            "DATE     :",
            article["published_at"]
        )

        print(
            "IMAGE    :",
            article["image_url"]
            or "No image"
        )

        print(
            "URL      :",
            article["url"]
        )

        print(
            "-" * 75
        )

    # -----------------------------------------------------
    # SAVE
    # -----------------------------------------------------

    print()
    print("=" * 75)
    print(
        "              SAVING RSS NEWS TO MYSQL"
    )
    print("=" * 75)

    if not all_articles:

        print(
            "No RSS news available to save."
        )

        return

    inserted_count = 0

    for article in all_articles:

        success = save_article(
            article
        )

        if success:

            inserted_count += 1

    # -----------------------------------------------------
    # FINAL RESULT
    # -----------------------------------------------------

    print()
    print("=" * 75)

    print(
        "Total fetched :",
        len(all_articles)
    )

    print(
        "Total inserted:",
        inserted_count
    )

    print("=" * 75)
    print()


# =========================================================
# START
# =========================================================

if __name__ == "__main__":

    main()