import os
import sys
import time
import hashlib
import requests

from datetime import datetime
from dotenv import load_dotenv


# =========================================================
# PROJECT PATH
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


# =========================================================
# DATABASE
# =========================================================

from database.db import get_connection


# =========================================================
# ENV
# =========================================================

load_dotenv(
    os.path.join(
        BASE_DIR,
        ".env"
    )
)


# =========================================================
# API KEY
# =========================================================

NEWS_API_KEY = os.getenv(
    "NEWS_API_KEY"
)


# =========================================================
# API CONFIG
# =========================================================

API_URL = (
    "https://api.gdeltproject.org/"
    "api/v2/doc/doc"
)

MAX_RETRIES = 3

REQUEST_TIMEOUT = 30

RETRY_DELAY = 10


# =========================================================
# REGION DETECTION
# =========================================================

def detect_region(
    title,
    description="",
    source=""
):

    text = (
        str(title) + " " +
        str(description) + " " +
        str(source)
    ).lower()


    # -----------------------------------------------------
    # TAMIL NADU
    # -----------------------------------------------------

    tamil_nadu_keywords = [

        "tamil nadu",
        "tamilnadu",

        "chennai",
        "coimbatore",
        "madurai",
        "salem",
        "trichy",
        "tiruchirappalli",
        "tirunelveli",
        "erode",
        "vellore",
        "thanjavur",
        "tiruppur",
        "dindigul",
        "namakkal",
        "thoothukudi",
        "tiruvallur",
        "kanchipuram",

        "ooty",
        "nilgiris",
        "karur",
        "cuddalore",
        "nagapattinam",
        "villupuram",
        "sivaganga",
        "ramanathapuram",
        "virudhunagar"
    ]


    for keyword in tamil_nadu_keywords:

        if keyword in text:

            return "tamil-nadu"


    # -----------------------------------------------------
    # OTHER INDIAN STATES
    # -----------------------------------------------------

    other_states_keywords = [

        "kerala",
        "karnataka",
        "andhra pradesh",
        "telangana",
        "maharashtra",
        "gujarat",
        "rajasthan",
        "punjab",
        "haryana",
        "bihar",
        "odisha",
        "assam",
        "west bengal",
        "uttar pradesh",
        "madhya pradesh",
        "jharkhand",
        "chhattisgarh",
        "goa",

        "hyderabad",
        "bengaluru",
        "bangalore",
        "mumbai",
        "kolkata",
        "jaipur",
        "lucknow",
        "ahmedabad",
        "pune",
        "bhopal",
        "patna",
        "kochi",
        "thiruvananthapuram"
    ]


    for keyword in other_states_keywords:

        if keyword in text:

            return "other-states"


    # -----------------------------------------------------
    # INDIA
    # -----------------------------------------------------

    india_keywords = [

        "india",
        "indian",
        "new delhi",
        "delhi",

        "lok sabha",
        "rajya sabha",

        "rbi",
        "reserve bank of india",

        "supreme court of india",

        "indian government",
        "central government",

        "narendra modi",
        "modi",

        "bjp",
        "congress party",

        "indian army",
        "indian navy",
        "indian air force"
    ]


    for keyword in india_keywords:

        if keyword in text:

            return "india"


    # -----------------------------------------------------
    # DEFAULT
    # -----------------------------------------------------

    return "world"


# =========================================================
# CATEGORY DETECTION
# =========================================================

def detect_category(
    title,
    description="",
    source=""
):

    text = (
        str(title) + " " +
        str(description) + " " +
        str(source)
    ).lower()


    # =====================================================
    # CATEGORY KEYWORDS
    # =====================================================

    categories = {

        "technology": [

            "artificial intelligence",
            "machine learning",
            "deep learning",

            "cybersecurity",
            "cyber security",
            "cyber attack",

            "software",
            "hardware",

            "smartphone",
            "iphone",
            "android",

            "google",
            "microsoft",
            "apple",
            "openai",
            "chatgpt",

            "robot",
            "robotics",

            "programming",
            "developer",
            "developers",

            "cloud computing",
            "cloud",

            "semiconductor",
            "chip",

            "database",

            "technology",
            "technologies",

            "tech news",

            "internet",
            "app",
            "application",

            "computer"
        ],


        "business": [

            "earnings call",
            "earnings report",
            "quarterly earnings",
            "quarterly results",

            "revenue",
            "profit",
            "profits",
            "loss",

            "stock market",
            "stock price",
            "stock prices",

            "shares",
            "share price",

            "investor",
            "investors",

            "investment",
            "investments",

            "ipo",

            "market",
            "markets",

            "finance",
            "financial",

            "banking",

            "economy",
            "economic",

            "corporate",

            "company earnings",
            "company results",

            "ceo",
            "cfo",

            "startup",
            "startups",

            "trade",
            "trading",

            "business"
        ],


        "politics": [

            "election",
            "elections",

            "president",
            "presidential",

            "prime minister",

            "politics",
            "political",

            "government",

            "parliament",
            "congress",
            "senate",

            "nypd",

            "politician",
            "politicians",

            "vote",
            "voting",

            "campaign",

            "lawmakers",

            "governor",
            "mayor",

            "legislation",

            "policy",

            "political party"
        ],


        "sports": [

            "cricket",
            "football",
            "soccer",
            "tennis",
            "basketball",
            "baseball",
            "hockey",
            "golf",

            "olympics",

            "fifa",
            "ipl",
            "nba",
            "nfl",

            "world cup",

            "tournament",
            "championship",

            "league",

            "match",
            "matches",

            "player",
            "players",

            "coach",
            "coaches",

            "goal",
            "goals",

            "wicket",
            "wickets",

            "medal",
            "medals",

            "sports"
        ],


        "science": [

            "science",
            "scientist",
            "scientists",

            "scientific",

            "research",
            "researcher",
            "researchers",

            "nasa",

            "space",
            "astronomy",

            "physics",
            "chemistry",
            "biology",

            "experiment",
            "experiments",

            "discovery",
            "discoveries",

            "climate",
            "environment",

            "planet",
            "mars",
            "moon",

            "earthquake",
            "volcano",

            "genetics",
            "genetic",

            "laboratory",
            "laboratories",

            "ocean"
        ],


        "education": [

            "education",
            "educational",

            "school",
            "schools",

            "college",
            "colleges",

            "university",
            "universities",

            "student",
            "students",

            "exam",
            "examination",
            "examinations",

            "teacher",
            "teachers",

            "professor",
            "professors",

            "admission",
            "admissions",

            "scholarship",
            "scholarships",

            "curriculum",

            "degree",
            "degrees",

            "classroom",

            "learning",

            "course",
            "courses",

            "academic",
            "academics",

            "quotes",
            "quote"
        ],


        "entertainment": [

            "movie",
            "movies",

            "film",
            "films",

            "actor",
            "actors",

            "actress",
            "actresses",

            "celebrity",
            "celebrities",

            "hollywood",
            "bollywood",

            "television",

            "tv series",

            "series",

            "music",
            "musician",
            "musicians",

            "singer",
            "singers",

            "song",
            "songs",

            "album",
            "albums",

            "concert",
            "concerts",

            "entertainment",

            "netflix",
            "disney",
            "spotify",

            "anime",
            "manga",

            "gaming",
            "video game",
            "video games",

            "rock music",
            "rock tour",
            "metal music",

            "tour",
            "tours"
        ],


        "health": [

            "health",
            "healthcare",

            "hospital",
            "hospitals",

            "doctor",
            "doctors",

            "medical",
            "medicine",

            "disease",
            "diseases",

            "cancer",

            "virus",
            "viruses",

            "vaccine",
            "vaccination",

            "patient",
            "patients",

            "treatment",

            "mental health",

            "fitness",

            "nutrition",

            "drug",
            "drugs",

            "addiction",

            "motherhood",

            "pregnancy",

            "illness",

            "therapy",

            "surgery"
        ]
    }


    # =====================================================
    # SPECIAL HIGH PRIORITY RULES
    # =====================================================

    # Anime -> Entertainment
    if (
        "anime" in text
        or "manga" in text
    ):

        return "entertainment"


    # Movie / Actor / Actress -> Entertainment
    if any(
        word in text
        for word in [
            "movie",
            "film",
            "actor",
            "actress",
            "hollywood",
            "bollywood"
        ]
    ):

        return "entertainment"


    # Quotes -> Education
    if (
        "quotes" in text
        or "quote" in text
    ):

        return "education"


    # Earnings -> Business
    if any(
        word in text
        for word in [
            "earnings call",
            "earnings report",
            "quarterly earnings",
            "quarterly results"
        ]
    ):

        return "business"


    # AI -> Technology
    if any(
        word in text
        for word in [
            "artificial intelligence",
            "machine learning",
            "deep learning",
            "chatgpt",
            "openai",
            "cybersecurity",
            "software",
            "semiconductor"
        ]
    ):

        return "technology"


    # =====================================================
    # SCORING
    # =====================================================

    scores = {}


    for category, keywords in categories.items():

        score = 0


        for keyword in keywords:

            if keyword in text:

                # Longer phrases get higher weight
                if len(keyword.split()) >= 2:

                    score += 3

                else:

                    score += 1


        scores[category] = score


    # =====================================================
    # GET BEST CATEGORY
    # =====================================================

    best_category = None

    best_score = 0


    for category, score in scores.items():

        if score > best_score:

            best_category = category

            best_score = score


    if best_score == 0:

        return None


    return best_category


# =========================================================
# GENERATE CONTENT HASH
# =========================================================

def generate_content_hash(
    title,
    url
):

    raw = (
        f"{title}|{url}"
    )


    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


# =========================================================
# GET REGION ID
# =========================================================

def get_region_id(
    cursor,
    region
):

    if not region:

        region = "world"


    slug = (
        str(region)
        .lower()
        .strip()
        .replace("_", "-")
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


    # World
    return 4


# =========================================================
# GET CATEGORY ID
# =========================================================

def get_category_id(
    cursor,
    category
):

    if not category:

        return None


    slug = (
        str(category)
        .lower()
        .strip()
    )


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
# GET OR CREATE SOURCE
# =========================================================

def get_or_create_source(
    cursor,
    source_name,
    article_url,
    region_id,
    category_id
):

    if not source_name:

        source_name = (
            "Unknown Source"
        )


    source_name = (
        source_name.strip()
    )


    # -----------------------------------------------------
    # EXISTING SOURCE
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM rss_sources
        WHERE source_name = %s
        """,
        (source_name,)
    )


    result = cursor.fetchone()


    if result:

        source_id = result[0]


        cursor.execute(
            """
            UPDATE rss_sources
            SET region_id = %s,
                category_id = %s,
                website_url = %s,
                last_fetched_at = NOW(),
                fetch_status = 'success'
            WHERE id = %s
            """,
            (
                region_id,
                category_id,
                article_url,
                source_id
            )
        )


        return source_id


    # -----------------------------------------------------
    # NEW SOURCE
    # -----------------------------------------------------

    cursor.execute(
        """
        INSERT INTO rss_sources
        (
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
        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            1,
            NOW(),
            'success'
        )
        """,
        (
            source_name,
            "",
            article_url,
            region_id,
            category_id,
            "English"
        )
    )


    return cursor.lastrowid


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
        # DATA
        # -------------------------------------------------

        title = (
            article.get("title")
            or ""
        )


        description = (
            article.get("description")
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
        )


        # -------------------------------------------------
        # HASH
        # -------------------------------------------------

        content_hash = (
            generate_content_hash(
                title,
                url
            )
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


        existing = (
            cursor.fetchone()
        )


        if existing:

            print(
                "Already exists:",
                title[:60]
            )

            return False


        # -------------------------------------------------
        # REGION ID
        # -------------------------------------------------

        region_id = (
            get_region_id(
                cursor,
                region
            )
        )


        # -------------------------------------------------
        # CATEGORY ID
        # -------------------------------------------------

        category_id = (
            get_category_id(
                cursor,
                category
            )
        )


        # -------------------------------------------------
        # SOURCE ID
        # -------------------------------------------------

        source_id = (
            get_or_create_source(
                cursor,
                source,
                url,
                region_id,
                category_id
            )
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

def save_multiple_news(
    articles
):

    inserted_count = 0


    for article in articles:

        success = (
            save_news(article)
        )


        if success:

            inserted_count += 1


    print()

    print(
        "Total inserted:",
        inserted_count
    )


    return inserted_count


# =========================================================
# API REQUEST WITH 429 HANDLING
# =========================================================

def request_news_api(
    params
):

    for attempt in range(
        1,
        MAX_RETRIES + 1
    ):

        try:

            print(
                f"\nAPI request attempt "
                f"{attempt}/{MAX_RETRIES}"
            )


            response = requests.get(
                API_URL,
                params=params,
                timeout=REQUEST_TIMEOUT
            )


            # ------------------------------------------------
            # SUCCESS
            # ------------------------------------------------

            if response.status_code == 200:

                return response


            # ------------------------------------------------
            # RATE LIMIT
            # ------------------------------------------------

            if response.status_code == 429:

                retry_after = (
                    response.headers.get(
                        "Retry-After"
                    )
                )


                if retry_after:

                    try:

                        wait_time = int(
                            retry_after
                        )

                    except ValueError:

                        wait_time = (
                            RETRY_DELAY * attempt
                        )

                else:

                    wait_time = (
                        RETRY_DELAY * attempt
                    )


                if attempt < MAX_RETRIES:

                    print(
                        "\nAPI rate limit "
                        "(429) reached."
                    )

                    print(
                        f"Waiting {wait_time} "
                        "seconds before retry..."
                    )


                    time.sleep(
                        wait_time
                    )


                    continue


                print(
                    "\nAPI rate limit "
                    "still active."
                )

                print(
                    "Please wait for the "
                    "API limit to reset."
                )


                return None


            # ------------------------------------------------
            # OTHER HTTP ERRORS
            # ------------------------------------------------

            print(
                "API HTTP Error:",
                response.status_code
            )


            if attempt < MAX_RETRIES:

                wait_time = (
                    RETRY_DELAY * attempt
                )


                print(
                    f"Retrying in "
                    f"{wait_time} seconds..."
                )


                time.sleep(
                    wait_time
                )


                continue


            return None


        except requests.exceptions.Timeout:

            print(
                "API request timed out."
            )


            if attempt < MAX_RETRIES:

                wait_time = (
                    RETRY_DELAY * attempt
                )


                print(
                    f"Retrying in "
                    f"{wait_time} seconds..."
                )


                time.sleep(
                    wait_time
                )


                continue


            return None


        except requests.exceptions.RequestException as e:

            print(
                "API request error:",
                e
            )


            if attempt < MAX_RETRIES:

                wait_time = (
                    RETRY_DELAY * attempt
                )


                time.sleep(
                    wait_time
                )


                continue


            return None


    return None


# =========================================================
# FETCH LIVE NEWS
# =========================================================

def fetch_live_news(
    locale="in",
    language="en",
    limit=20
):

    # -----------------------------------------------------
    # API KEY CHECK
    # -----------------------------------------------------

    if not NEWS_API_KEY:

        raise ValueError(
            "NEWS_API_KEY is not configured in .env"
        )


    # -----------------------------------------------------
    # PARAMETERS
    # -----------------------------------------------------

    params = {

        "query": "news",

        "mode": "artlist",

        "format": "json",

        "maxrecords": limit,

        "sort": "datedesc",

        "timespan": "24h"
    }


    # -----------------------------------------------------
    # REQUEST
    # -----------------------------------------------------

    response = (
        request_news_api(
            params
        )
    )


    if response is None:

        return []


    # -----------------------------------------------------
    # JSON
    # -----------------------------------------------------

    try:

        data = (
            response.json()
        )

    except ValueError:

        print(
            "API returned invalid JSON."
        )

        return []


    api_articles = (
        data.get(
            "articles",
            []
        )
    )


    articles = []


    # =====================================================
    # PROCESS ARTICLES
    # =====================================================

    for item in api_articles:

        title = (
            item.get("title")
            or ""
        )


        url = (
            item.get("url")
            or ""
        )


        source = (
            item.get("domain")
            or ""
        )


        image_url = (
            item.get("socialimage")
            or ""
        )


        published_raw = (
            item.get("seendate")
            or ""
        )


        description = (
            item.get("snippet")
            or ""
        )


        # -------------------------------------------------
        # DATE
        # -------------------------------------------------

        published_at = None


        if published_raw:

            try:

                clean_date = (
                    published_raw[:8]
                )

                clean_time = (
                    published_raw[9:15]
                )


                published_at = (
                    datetime.strptime(
                        clean_date +
                        clean_time,
                        "%Y%m%d%H%M%S"
                    )
                )


            except Exception:

                published_at = None


        # -------------------------------------------------
        # REGION
        # -------------------------------------------------

        region = detect_region(
            title,
            description,
            source
        )


        # -------------------------------------------------
        # CATEGORY
        # -------------------------------------------------

        category = detect_category(
            title,
            description,
            source
        )


        # -------------------------------------------------
        # ARTICLE
        # -------------------------------------------------

        article = {

            "title": title,

            "description": description,

            "url": url,

            "image_url": image_url,

            "source": source,

            "published_at": published_at,

            "region": region,

            "category": category
        }


        articles.append(
            article
        )


    return articles


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print()

    print(
        "=" * 75
    )

    print(
        "       NEWS SENSE AI - LIVE NEWS"
    )

    print(
        "=" * 75
    )


    # -----------------------------------------------------
    # FETCH
    # -----------------------------------------------------

    articles = fetch_live_news(
        locale="in",
        language="en",
        limit=20
    )


    print()

    print(
        "API Articles    :",
        len(articles)
    )

    print(
        "Filtered News   :",
        len(articles)
    )

    print(
        "=" * 75
    )


    # -----------------------------------------------------
    # DISPLAY
    # -----------------------------------------------------

    for index, article in enumerate(
        articles,
        start=1
    ):

        print()

        print(
            f"#{index}"
        )

        print(
            "TITLE    :",
            article["title"]
        )

        print(
            "SOURCE   :",
            article["source"]
        )

        print(
            "REGION   :",
            article["region"]
        )

        print(
            "CATEGORY :",
            article["category"]
        )

        print(
            "DATE     :",
            article["published_at"]
        )

        print(
            "IMAGE    :",
            article["image_url"]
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

    print(
        "=" * 75
    )

    print(
        "          SAVING NEWS TO MYSQL"
    )

    print(
        "=" * 75
    )


    if articles:

        save_multiple_news(
            articles
        )

    else:

        print(
            "No news available to save."
        )