# venture-sensei/seed_data.py
# Run once to set up your ES indices and load sample market data.
# Run from project root: python seed_data.py

import os
from dotenv import load_dotenv
from elasticsearch import Elasticsearch

load_dotenv()

es = Elasticsearch(
    os.environ["ELASTIC_CLOUD_URL"],
    api_key=os.environ["ELASTIC_API_KEY"]
)

def create_indices():
    # Market data index
    es.indices.create(index="market-data", body={
        "mappings": {
            "properties": {
                "industry": {"type": "keyword"},
                "keywords": {"type": "text"},
                "market_size_usd_bn": {"type": "float"},
                "cagr_pct": {"type": "float"},
                "key_trends": {"type": "text"},
                "key_risks": {"type": "text"},
                "major_players": {"type": "text"}
            }
        }
    }, ignore=400)
    print("market-data index ready")

    # Competitors index
    es.indices.create(index="competitors", body={
        "mappings": {
            "properties": {
                "name": {"type": "text"},
                "industry": {"type": "keyword"},
                "keywords": {"type": "text"},
                "description": {"type": "text"},
                "business_model": {"type": "keyword"},
                "funding_stage": {"type": "keyword"},
                "strengths": {"type": "text"},
                "weaknesses": {"type": "text"}
            }
        }
    }, ignore=400)
    print("competitors index ready")

    # Idea sessions index (persists user work)
    es.indices.create(index="idea-sessions", body={
        "mappings": {
            "properties": {
                "session_id": {"type": "keyword"},
                "idea_title": {"type": "text"},
                "idea_description": {"type": "text"},
                "viability_score": {"type": "float"},
                "plan": {"type": "object", "enabled": False},
                "created_at": {"type": "date"},
                "updated_at": {"type": "date"}
            }
        }
    }, ignore=400)
    print("idea-sessions index ready")

def seed_market_data():
    docs = [
        {
            "industry": "edtech", "keywords": "education learning online courses tutoring e-learning",
            "market_size_usd_bn": 340, "cagr_pct": 13.5,
            "key_trends": "AI-powered personalization, microlearning, corporate upskilling, mobile-first",
            "key_risks": "Low completion rates, content commoditization, teacher resistance",
            "major_players": "Coursera, Udemy, Duolingo, Khan Academy, Chegg"
        },
        {
            "industry": "healthtech", "keywords": "health wellness fitness medical telemedicine digital health",
            "market_size_usd_bn": 550, "cagr_pct": 18.2,
            "key_trends": "Remote patient monitoring, AI diagnostics, mental health apps, wearables",
            "key_risks": "Regulation (FDA, HIPAA), data privacy, insurance reimbursement",
            "major_players": "Teladoc, Oscar Health, Noom, Headspace, Calm"
        },
        {
            "industry": "fintech", "keywords": "finance payments banking lending investment money crypto",
            "market_size_usd_bn": 920, "cagr_pct": 16.8,
            "key_trends": "Embedded finance, BNPL, DeFi, open banking, AI fraud detection",
            "key_risks": "Regulatory compliance, security breaches, incumbents' response",
            "major_players": "Stripe, Plaid, Chime, Robinhood, Revolut"
        },
        {
            "industry": "ecommerce", "keywords": "shopping marketplace retail online store delivery logistics",
            "market_size_usd_bn": 6200, "cagr_pct": 11.0,
            "key_trends": "Social commerce, live shopping, same-day delivery, sustainable packaging",
            "key_risks": "Thin margins, Amazon dominance, logistics costs, returns",
            "major_players": "Amazon, Shopify, Alibaba, Etsy, eBay"
        },
        {
            "industry": "saas-b2b", "keywords": "software business productivity tools enterprise workflow automation",
            "market_size_usd_bn": 700, "cagr_pct": 18.7,
            "key_trends": "AI-native tools, product-led growth, vertical SaaS, usage-based pricing",
            "key_risks": "Long sales cycles, churn, feature commoditization",
            "major_players": "Salesforce, HubSpot, Notion, Airtable, Monday.com"
        },
        {
            "industry": "foodtech", "keywords": "food delivery restaurant meal prep grocery cooking kitchen",
            "market_size_usd_bn": 860, "cagr_pct": 9.2,
            "key_trends": "Ghost kitchens, personalized nutrition, sustainable food, meal kits",
            "key_risks": "Low margins, high CAC, logistics complexity, seasonal demand",
            "major_players": "DoorDash, Uber Eats, HelloFresh, Instacart, NotCo"
        },
    ]
    for doc in docs:
        es.index(index="market-data", body=doc)
    print(f"Seeded {len(docs)} market data records")

def seed_competitors():
    docs = [
        {
            "name": "Coursera", "industry": "edtech",
            "keywords": "online courses university degrees certificates learning",
            "description": "Online learning platform offering university courses and professional certificates",
            "business_model": "subscription", "funding_stage": "public",
            "strengths": "Brand credibility, university partnerships, breadth of content",
            "weaknesses": "Low completion rates, expensive, impersonal"
        },
        {
            "name": "Duolingo", "industry": "edtech",
            "keywords": "language learning gamification mobile app free",
            "description": "Gamified language learning app with freemium model",
            "business_model": "freemium", "funding_stage": "public",
            "strengths": "Massive scale, strong retention, gamification",
            "weaknesses": "Limited to languages, shallow depth"
        },
        {
            "name": "Stripe", "industry": "fintech",
            "keywords": "payments API developers online transactions processing",
            "description": "Developer-first payment infrastructure for internet businesses",
            "business_model": "transaction-fee", "funding_stage": "private",
            "strengths": "Developer experience, global reach, reliability",
            "weaknesses": "High fees for small businesses, complex pricing"
        },
        {
            "name": "Shopify", "industry": "ecommerce",
            "keywords": "online store ecommerce retail merchant small business",
            "description": "Commerce platform for businesses to sell online and in-person",
            "business_model": "subscription+transaction", "funding_stage": "public",
            "strengths": "Ease of use, app ecosystem, brand recognition",
            "weaknesses": "Transaction fees, limited customization at lower tiers"
        },
    ]
    for doc in docs:
        es.index(index="competitors", body=doc)
    print(f"Seeded {len(docs)} competitor records")

if __name__ == "__main__":
    print("Setting up Elasticsearch indices...")
    create_indices()
    print("\nSeeding market data...")
    seed_market_data()
    print("\nSeeding competitor data...")
    seed_competitors()
    print("\nAll done! Your Elasticsearch is ready.")