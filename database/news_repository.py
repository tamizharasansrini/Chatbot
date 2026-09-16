import sys
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from database.db import get_connection
import hashlib


# =========================================================
# CONTENT HASH
# =========================================================

def generate_content_hash(title, url):

    raw = f"{title}|{url}"

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


# =========================================================
# GET OR CREATE SOURCE
# =========================================================

def get_or_create_source(
    cursor,
    source_name,
    region_id,
    category_id
):

    if not source_name:
        source_name = "Unknown Source"

    source_name = source_name.strip()

    # Check existing source
    cursor.execute(
        """
        SELECT id
        FROM rss_sources
        WHERE source_name = %s
        """,
        (source_name,)
    )

    result = cursor.fetchone()

    # -----------------------------------------------------
    # SOURCE ALREADY EXISTS
    # -----------------------------------------------------

    if result:

        source_id = result[0]

        cursor.execute(
            """
            UPDATE rss_sources
            SET region_id = %s,
                category_id = %s,
                last_fetched_at = NOW(),
                fetch_status = 'success'
            WHERE id = %s
            """,
            (
                region_id,
                category_id,
                source_id
            )
        )

        return source_id

    # -----------------------------------------------------
    # CREATE NEW SOURCE
    # -----------------------------------------------------

    cursor.execute(
        """
        INSERT INTO rss_sources (
            source_name,
            feed_url,
            website_url,
            region_id,
            category_id,
            language,
            is_active,
            last_fetched_at,
            fetch_status
        )
        VALUES (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            NOW(),
            %s
        )
        """,
        (
            source_name,
            "",
            "",
            region_id,
            category_id,
            "English",
            1,
            "success"
        )
    )

    return cursor.lastrowid


# =========================================================
# GET REGION ID
# =========================================================

def get_region_id(cursor, region):

    if not region:
        region = "world"

    slug = str(region).lower().strip()

    slug = slug.replace(
        "_",
        "-"
    )

    cursor.execute(
        """
        SELECT id
        FROM regions
        WHERE slug = %s
        """,
        (slug,)
    )

    result = cursor.fetchone()

    if result:

        return result[0]

    # Default = World
    return 4


# =========================================================
# GET CATEGORY ID
# =========================================================

def get_category_id(cursor, category):

    if not category:
        return None

    slug = str(category).lower().strip()

    # -----------------------------------------------------
    # GENERAL CATEGORY -> BUSINESS FALLBACK
    # -----------------------------------------------------

    if slug == "general":
        slug = "business"

    cursor.execute(
        """
        SELECT id
        FROM categories
        WHERE slug = %s
        """,
        (slug,)
    )

    result = cursor.fetchone()

    if result:

        return result[0]

    return None


# =========================================================
# SAVE SINGLE NEWS
# =========================================================

def save_news(article):

    connection = get_connection()

    if connection is None:

        print(
            "Database connection failed."
        )

        return False

    cursor = connection.cursor()

    try:

        # -------------------------------------------------
        # ARTICLE DATA
        # -------------------------------------------------

        title = (
            article.get("title")
            or ""
        )

        description = (
            article.get("description")
            or ""
        )

        content = (
            article.get("content")
            or ""
        )

        url = (
            article.get("url")
            or ""
        )

        image_url = (
            article.get("image_url")
            or ""
        )

        source = (
            article.get("source")
            or "Unknown Source"
        )

        published_at = (
            article.get("published_at")
        )

        region = (
            article.get("region")
            or "world"
        )

        category = (
            article.get("category")
            or "business"
        )

        # -------------------------------------------------
        # CONTENT HASH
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
                title[:60]
            )

            connection.close()

            return False

        # -------------------------------------------------
        # REGION
        # -------------------------------------------------

        region_id = get_region_id(
            cursor,
            region
        )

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

        source_id = get_or_create_source(
            cursor,
            source,
            region_id,
            category_id
        )

        # -------------------------------------------------
        # INSERT NEWS
        # -------------------------------------------------

        cursor.execute(
            """
            INSERT INTO news (
                source_id,
                region_id,
                category_id,
                title,
                short_description,
                content,
                image_url,
                article_url,
                published_at,
                keywords,
                content_hash
            )
            VALUES (
                %s,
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
                content,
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
            title[:60]
        )

        print(
            "   Source ID :",
            source_id
        )

        print(
            "   Region ID :",
            region_id
        )

        print(
            "   Category ID:",
            category_id
        )

        return True

    except Exception as e:

        connection.rollback()

        print(
            "News insert error:",
            e
        )

        return False

    finally:

        cursor.close()
        connection.close()


# =========================================================
# SAVE MULTIPLE NEWS
# =========================================================

def save_multiple_news(articles):

    inserted_count = 0

    for article in articles:

        try:

            success = save_news(
                article
            )

            if success:

                inserted_count += 1

        except Exception as e:

            print(
                "Error saving article:",
                e
            )

    print()

    print(
        "Total inserted:",
        inserted_count
    )

    return inserted_count