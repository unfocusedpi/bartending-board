from pathlib import Path

BASE_DIR = Path("C:/Users/RENTKAR/Desktop/Bartending")
BRIEFS_DIR = BASE_DIR / "briefs"
LOGS_DIR = BASE_DIR / "logs"

CLAUDE_MODEL = "claude-sonnet-4-6"  # kept for reference, not used in no-AI mode

# Section display names and color codes (R, G, B) for PDF header bars
SECTIONS = [
    {
        "key": "INFORMATION",
        "title": "INFORMATION",
        "color": (41, 98, 165),       # Navy
        "max_articles": 6,
    },
    {
        "key": "COLLABORATION",
        "title": "COLLABORATION",
        "color": (22, 138, 90),       # Green
        "max_articles": 5,
    },
    {
        "key": "EXECUTION",
        "title": "EXECUTION — BUSINESS MOVES",
        "color": (180, 90, 20),       # Orange
        "max_articles": 5,
    },
    {
        "key": "REVENUE",
        "title": "REVENUE STREAMS",
        "color": (120, 40, 140),      # Purple
        "max_articles": 5,
    },
]

# NewsAPI base URL
NEWS_API_BASE = "https://newsapi.org/v2/everything"

# NewsAPI queries per section — multiple queries, results are pooled and deduplicated
NEWSAPI_QUERIES = {
    "INFORMATION": [
        '"alcohol industry" OR "spirits market" OR "cocktail trend"',
        "Diageo OR \"Pernod Ricard\" OR \"United Spirits\" OR ABInBev",
        '"bartending India" OR "cocktail India" OR "Amrut" OR "Sula Wines"',
    ],
    "COLLABORATION": [
        '"cocktail influencer" OR "bartender Instagram" OR "mixology YouTube"',
        '"alcohol brand collaboration" OR "spirits brand ambassador"',
        '"cocktail creator" OR "home bartending trend"',
    ],
    "EXECUTION": [
        '"bartending business" OR "cocktail consulting" OR "spirits entrepreneur"',
        '"alcohol business India" OR "bar industry India" OR "cocktail event India"',
        '"mixology masterclass" OR "bartending workshop" OR "spirits education"',
    ],
    "REVENUE": [
        '"bartending online course" OR "spirits certification" OR "mixology school"',
        '"alcohol brand revenue" OR "cocktail subscription" OR "spirits DTC"',
        '"bartender entrepreneur" OR "cocktail business profitable"',
    ],
}

# RSS feeds per section
RSS_FEEDS = {
    "INFORMATION": [
        "https://www.thedrinksbusiness.com/feed/",
        "https://punchdrink.com/feed/",
        "https://www.diffordsguide.com/rss/news",
        "https://www.beveragedaily.com/rss/news",
    ],
    "COLLABORATION": [
        "https://www.beveragedaily.com/rss/news",
        "https://vinepair.com/feed/",
    ],
    "EXECUTION": [
        "https://www.livemint.com/rss/industry",
        "https://economictimes.indiatimes.com/rss.cms",
        "https://vinepair.com/feed/",
    ],
    "REVENUE": [
        "https://www.thedrinksbusiness.com/feed/",
        "https://punchdrink.com/feed/",
        "https://www.beveragedaily.com/rss/news",
    ],
}

# Keywords used to filter RSS articles for relevance per section
RSS_KEYWORDS = {
    "INFORMATION": [
        "alcohol", "spirits", "cocktail", "whisky", "whiskey", "gin", "rum",
        "vodka", "wine", "beer", "bartend", "mixology", "distill", "brewery",
        "diageo", "pernod", "abinbev", "amrut", "sula",
    ],
    "COLLABORATION": [
        "influencer", "instagram", "facebook", "social media", "creator",
        "brand ambassador", "collaboration", "partnership", "marketing",
        "cocktail", "bartender", "mixology",
    ],
    "EXECUTION": [
        "business", "entrepreneur", "startup", "consulting", "event",
        "workshop", "masterclass", "india", "revenue", "monetize",
        "bartend", "cocktail", "alcohol", "spirits",
    ],
    "REVENUE": [
        "course", "certification", "school", "education", "online",
        "revenue", "profitable", "subscription", "DTC", "brand",
        "bartend", "mixology", "spirits", "cocktail",
    ],
}
