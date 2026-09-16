import sys

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


from flask import Flask, render_template, request
from database.db import get_connection


app = Flask(__name__)


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    connection = get_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # =================================================
        # URL PARAMETERS
        # =================================================

        region = request.args.get("region", "").strip().lower()
        category = request.args.get("category", "").strip().lower()
        search = request.args.get("q", "").strip()

        # =================================================
        # COMMON FILTER
        # =================================================

        where_sql = " WHERE 1 = 1 "
        params = []

        if region:
            where_sql += " AND LOWER(r.slug) = %s "
            params.append(region)

        if category:
            where_sql += " AND LOWER(c.slug) = %s "
            params.append(category)

        if search:

            where_sql += """
                AND (
                    LOWER(n.title) LIKE %s
                    OR LOWER(n.short_description) LIKE %s
                    OR LOWER(n.content) LIKE %s
                    OR LOWER(n.keywords) LIKE %s
                    OR LOWER(rs.source_name) LIKE %s
                )
            """

            value = "%" + search.lower() + "%"

            params.extend([
                value,
                value,
                value,
                value,
                value
            ])

        # =================================================
        # FEATURED NEWS
        # =================================================

        featured_query = """
            SELECT
                n.id,
                n.title,
                n.short_description,
                n.image_url,
                n.article_url,
                n.author,
                n.published_at,
                n.fetched_at,
                n.keywords,

                n.is_breaking,
                n.is_trending,
                n.view_count,

                r.name AS region_name,
                r.slug AS region_slug,

                c.name AS category_name,
                c.slug AS category_slug,

                rs.source_name

            FROM news n

            LEFT JOIN regions r
                ON n.region_id = r.id

            LEFT JOIN categories c
                ON n.category_id = c.id

            LEFT JOIN rss_sources rs
                ON n.source_id = rs.id

            WHERE 1 = 1
        """

        featured_params = []

        if region:
            featured_query += " AND LOWER(r.slug) = %s "
            featured_params.append(region)

        if category:
            featured_query += " AND LOWER(c.slug) = %s "
            featured_params.append(category)

        if search:

            featured_query += """
                AND (
                    LOWER(n.title) LIKE %s
                    OR LOWER(n.short_description) LIKE %s
                    OR LOWER(n.content) LIKE %s
                    OR LOWER(n.keywords) LIKE %s
                    OR LOWER(rs.source_name) LIKE %s
                )
            """

            value = "%" + search.lower() + "%"

            featured_params.extend([
                value,
                value,
                value,
                value,
                value
            ])

        featured_query += """
            ORDER BY
                n.is_breaking DESC,
                n.is_trending DESC,
                COALESCE(n.published_at, n.fetched_at) DESC
            LIMIT 1
        """

        cursor.execute(
            featured_query,
            tuple(featured_params)
        )

        featured = cursor.fetchone()

        # =================================================
        # TRENDING NEWS
        # =================================================

        trending_query = """
            SELECT
                n.id,
                n.title,
                n.short_description,
                n.image_url,
                n.article_url,
                n.author,
                n.published_at,
                n.fetched_at,
                n.is_breaking,
                n.is_trending,
                n.view_count,

                r.name AS region_name,
                r.slug AS region_slug,

                c.name AS category_name,
                c.slug AS category_slug,

                rs.source_name

            FROM news n

            LEFT JOIN regions r
                ON n.region_id = r.id

            LEFT JOIN categories c
                ON n.category_id = c.id

            LEFT JOIN rss_sources rs
                ON n.source_id = rs.id

            WHERE 1 = 1
        """

        trending_params = []

        if region:
            trending_query += " AND LOWER(r.slug) = %s "
            trending_params.append(region)

        if category:
            trending_query += " AND LOWER(c.slug) = %s "
            trending_params.append(category)

        if search:

            trending_query += """
                AND (
                    LOWER(n.title) LIKE %s
                    OR LOWER(n.short_description) LIKE %s
                    OR LOWER(n.content) LIKE %s
                    OR LOWER(n.keywords) LIKE %s
                    OR LOWER(rs.source_name) LIKE %s
                )
            """

            value = "%" + search.lower() + "%"

            trending_params.extend([
                value,
                value,
                value,
                value,
                value
            ])

        trending_query += """
            ORDER BY
                n.is_trending DESC,
                n.view_count DESC,
                COALESCE(n.published_at, n.fetched_at) DESC
            LIMIT 6
        """

        cursor.execute(
            trending_query,
            tuple(trending_params)
        )

        trending_news = cursor.fetchall()

        # =================================================
        # BREAKING NEWS
        # =================================================

        breaking_query = """
            SELECT
                n.id,
                n.title,
                n.published_at,
                n.fetched_at

            FROM news n

            WHERE n.is_breaking = 1

            ORDER BY
                COALESCE(n.published_at, n.fetched_at) DESC

            LIMIT 5
        """

        cursor.execute(breaking_query)

        breaking_news = cursor.fetchall()

        # =================================================
        # LATEST NEWS
        # =================================================

        latest_query = """
            SELECT
                n.id,
                n.title,
                n.short_description,
                n.content,
                n.image_url,
                n.article_url,
                n.author,
                n.published_at,
                n.fetched_at,
                n.keywords,

                n.is_breaking,
                n.is_trending,
                n.view_count,

                r.id AS region_id,
                r.name AS region_name,
                r.slug AS region_slug,

                c.id AS category_id,
                c.name AS category_name,
                c.slug AS category_slug,

                rs.source_name

            FROM news n

            LEFT JOIN regions r
                ON n.region_id = r.id

            LEFT JOIN categories c
                ON n.category_id = c.id

            LEFT JOIN rss_sources rs
                ON n.source_id = rs.id
        """

        latest_query += where_sql

        latest_query += """
            ORDER BY
                COALESCE(n.published_at, n.fetched_at) DESC
            LIMIT 100
        """

        cursor.execute(
            latest_query,
            tuple(params)
        )

        news = cursor.fetchall()

        # =================================================
        # REGIONS
        # =================================================

        cursor.execute("""
            SELECT
                id,
                name,
                slug
            FROM regions
            ORDER BY id
        """)

        regions = cursor.fetchall()

        # =================================================
        # CATEGORIES
        # =================================================

        cursor.execute("""
            SELECT
                id,
                name,
                slug
            FROM categories
            ORDER BY id
        """)

        categories = cursor.fetchall()

        # =================================================
        # REGION STATISTICS
        # =================================================

        cursor.execute("""
            SELECT
                r.name AS region,
                r.slug,
                COUNT(n.id) AS news_count

            FROM regions r

            LEFT JOIN news n
                ON n.region_id = r.id

            GROUP BY
                r.id,
                r.name,
                r.slug

            ORDER BY r.id
        """)

        region_stats = cursor.fetchall()

        # =================================================
        # PAGE TITLE
        # =================================================

        if search:

            page_title = 'Search Results for: "' + search + '"'

        elif region:

            region_name = region.replace("-", " ").title()

            page_title = "Latest " + region_name + " News"

        elif category:

            category_name = category.replace("-", " ").title()

            page_title = "Latest " + category_name + " News"

        else:

            page_title = "Latest News"

        # =================================================
        # RENDER
        # =================================================

        return render_template(
            "index.html",

            news=news,

            featured=featured,

            trending_news=trending_news,

            breaking_news=breaking_news,

            regions=regions,

            categories=categories,

            region_stats=region_stats,

            selected_region=region,

            selected_category=category,

            search_query=search,

            page_title=page_title
        )

    except Exception as e:

        print("HOME PAGE ERROR:", e)

        return f"""
        <h2>Home Page Error</h2>
        <pre>{e}</pre>
        """

    finally:

        cursor.close()
        connection.close()


# =========================================================
# NEWS DETAIL
# =========================================================

@app.route("/news/<int:news_id>")
def news_detail(news_id):

    connection = get_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT
                n.id,
                n.title,
                n.short_description,
                n.content,
                n.image_url,
                n.article_url,
                n.author,
                n.published_at,
                n.fetched_at,
                n.keywords,

                n.is_breaking,
                n.is_trending,
                n.view_count,

                r.name AS region_name,
                r.slug AS region_slug,

                c.name AS category_name,
                c.slug AS category_slug,

                rs.source_name

            FROM news n

            LEFT JOIN regions r
                ON n.region_id = r.id

            LEFT JOIN categories c
                ON n.category_id = c.id

            LEFT JOIN rss_sources rs
                ON n.source_id = rs.id

            WHERE n.id = %s
        """

        cursor.execute(query, (news_id,))

        article = cursor.fetchone()

        if article is None:

            return """
                <h2>News Not Found</h2>
                <a href="/">← Back to News</a>
            """

        # =================================================
        # INCREASE VIEW COUNT
        # =================================================

        try:

            cursor.execute("""
                UPDATE news
                SET view_count = COALESCE(view_count, 0) + 1
                WHERE id = %s
            """, (news_id,))

            connection.commit()

        except Exception as view_error:

            print("VIEW COUNT ERROR:", view_error)

        # =================================================
        # RELATED NEWS
        # =================================================

        cursor.execute("""
            SELECT
                n.id,
                n.title,
                n.image_url,
                n.published_at,

                r.name AS region_name,

                c.name AS category_name

            FROM news n

            LEFT JOIN regions r
                ON n.region_id = r.id

            LEFT JOIN categories c
                ON n.category_id = c.id

            WHERE n.id <> %s

            AND (
                n.region_id = %s
                OR n.category_id = %s
            )

            ORDER BY
                COALESCE(n.published_at, n.fetched_at) DESC

            LIMIT 5
        """, (
            news_id,
            article["region_id"] if "region_id" in article else 0,
            article["category_id"] if "category_id" in article else 0
        ))

        related_news = cursor.fetchall()

        return render_template(
            "news_detail.html",
            article=article,
            related_news=related_news
        )

    except Exception as e:

        print("NEWS DETAIL ERROR:", e)

        return f"""
        <h2>News Detail Error</h2>
        <pre>{e}</pre>
        """

    finally:

        cursor.close()
        connection.close()


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    print()
    print("=" * 65)
    print("              NEWS SENSE AI")
    print("=" * 65)
    print("RSS Powered News Portal")
    print()
    print("Server:")
    print("http://127.0.0.1:5050")
    print("=" * 65)
    print()

    app.run(
        host="127.0.0.1",
        port=5050,
        debug=True
    )