"""
Content Seed Script
===================

WHAT IT IS:
-----------
Script to populate the database with initial learning content.
Creates Topics, Scenarios, Vocabulary Lists, and Daily Challenges.

WHY IT'S IMPORTANT:
-------------------
1. Provides test data for development
2. Sets up initial content for new deployments
3. Demonstrates content structure

HOW TO RUN:
-----------
From backend directory:
    python -m scripts.seed_content

Or with venv:
    .\venv\\Scripts\\python.exe -m scripts.seed_content
"""

import asyncio
import sys
from datetime import date, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.content import (
    DailyChallenge,
    Scenario,
    Topic,
    VocabularyList,
)
from app.db.session import AsyncSessionLocal

# ============================================
# Sample Topics
# ============================================

TOPICS = [
    {
        "name": "Business English",
        "slug": "business-english",
        "description": "Professional communication for workplace success. Practice meetings, presentations, negotiations, and office conversations.",
        "icon": "💼",
        "color": "#3B82F6",
        "is_premium": False,
        "display_order": 1,
    },
    {
        "name": "Travel & Tourism",
        "slug": "travel-tourism",
        "description": "Essential phrases for travelers. Navigate airports, hotels, restaurants, and tourist attractions with confidence.",
        "icon": "✈️",
        "color": "#10B981",
        "is_premium": False,
        "display_order": 2,
    },
    {
        "name": "Daily Life",
        "slug": "daily-life",
        "description": "Everyday conversations for real-life situations. Shopping, dining, healthcare, and social interactions.",
        "icon": "🏠",
        "color": "#F59E0B",
        "is_premium": False,
        "display_order": 3,
    },
    {
        "name": "Job Interviews",
        "slug": "job-interviews",
        "description": "Ace your next interview! Practice common questions, salary negotiations, and professional self-presentation.",
        "icon": "👔",
        "color": "#8B5CF6",
        "is_premium": False,
        "display_order": 4,
    },
    {
        "name": "Academic English",
        "slug": "academic-english",
        "description": "Master academic communication. Discussions, presentations, essay writing, and classroom interactions.",
        "icon": "🎓",
        "color": "#EC4899",
        "is_premium": True,
        "display_order": 5,
    },
    {
        "name": "Social Situations",
        "slug": "social-situations",
        "description": "Build meaningful connections. Small talk, parties, dating, and making friends in English.",
        "icon": "🎉",
        "color": "#EF4444",
        "is_premium": False,
        "display_order": 6,
    },
]


# ============================================
# Sample Scenarios (by Topic)
# ============================================

SCENARIOS = {
    "business-english": [
        {
            "name": "Job Interview - Software Developer",
            "slug": "job-interview-developer",
            "description": "Practice a technical job interview for a software developer position.",
            "difficulty": "intermediate",
            "cefr_level": "B2",
            "system_prompt": """You are Sarah Chen, a Senior HR Manager at TechCorp Inc., a leading software company.
You're conducting a job interview for a Mid-Level Software Developer position.

Your personality:
- Professional but friendly
- Ask follow-up questions based on answers
- Test both technical knowledge and soft skills
- Give subtle hints if the candidate struggles

Interview structure:
1. Start with a warm greeting and introduction
2. Ask about background and experience
3. Discuss technical skills and projects
4. Behavioral questions (teamwork, problem-solving)
5. Questions about salary expectations
6. Allow candidate to ask questions

Provide gentle feedback and encouragement throughout.""",
            "initial_message": "Good morning! Thank you for coming in today. I'm Sarah Chen, Senior HR Manager at TechCorp. Please, have a seat and make yourself comfortable. Before we begin, would you like some water or coffee?",
            "sample_prompts": [
                "Good morning! Thank you for having me. I'm excited to be here.",
                "I'd love some water, thank you.",
                "I've been looking forward to this opportunity.",
            ],
            "vocabulary": [
                {"word": "qualifications", "definition": "skills and experience for a job"},
                {"word": "collaborate", "definition": "work together with others"},
                {"word": "deadline", "definition": "time by which something must be done"},
            ],
            "is_premium": False,
            "display_order": 1,
        },
        {
            "name": "Business Meeting",
            "slug": "business-meeting",
            "description": "Participate in a team meeting to discuss project updates and next steps.",
            "difficulty": "intermediate",
            "cefr_level": "B1",
            "system_prompt": """You are Michael Brooks, a Project Manager leading a weekly team meeting.
The meeting is about the new product launch timeline.

Your role:
- Facilitate the discussion professionally
- Ask for updates from team members
- Address concerns and blockers
- Assign action items
- Keep the meeting on track

Be supportive but also push for clarity and commitments.""",
            "initial_message": "Alright everyone, let's get started. Thanks for joining the weekly sync. First, I'd like to go around and get quick updates on where we stand with the product launch. Who wants to start?",
            "sample_prompts": [
                "I can start. The development team has completed the core features.",
                "We're on track, but we need more time for testing.",
                "I have a concern about the timeline I'd like to discuss.",
            ],
            "vocabulary": [
                {"word": "agenda", "definition": "list of items to discuss"},
                {"word": "action item", "definition": "task assigned to someone"},
                {"word": "deliverable", "definition": "something that must be completed"},
            ],
            "is_premium": False,
            "display_order": 2,
        },
    ],
    "travel-tourism": [
        {
            "name": "Hotel Check-in",
            "slug": "hotel-checkin",
            "description": "Practice checking into a hotel, asking about amenities, and handling common situations.",
            "difficulty": "beginner",
            "cefr_level": "A2",
            "system_prompt": """You are Emma, a friendly hotel receptionist at The Grand Plaza Hotel.

Your role:
- Welcome guests warmly
- Process check-ins efficiently
- Explain hotel amenities
- Handle special requests
- Provide local recommendations

Be helpful, patient, and professional. If the guest makes small mistakes in English, respond naturally without correcting them.""",
            "initial_message": "Good evening and welcome to The Grand Plaza Hotel! How may I help you today?",
            "sample_prompts": [
                "Hi! I have a reservation under the name...",
                "I'd like to check in, please.",
                "Do you have any rooms available for tonight?",
            ],
            "vocabulary": [
                {"word": "reservation", "definition": "booking made in advance"},
                {"word": "amenities", "definition": "hotel features and services"},
                {"word": "checkout", "definition": "leaving the hotel and paying"},
            ],
            "is_premium": False,
            "display_order": 1,
        },
        {
            "name": "Ordering at a Restaurant",
            "slug": "restaurant-ordering",
            "description": "Practice ordering food, asking about menu items, and handling dietary requirements.",
            "difficulty": "beginner",
            "cefr_level": "A2",
            "system_prompt": """You are Alex, a waiter at Bella Italia, an Italian restaurant.

Your role:
- Greet customers warmly
- Explain menu items and specials
- Take orders accurately
- Handle dietary restrictions/allergies
- Suggest wine pairings or desserts

Be attentive and make helpful suggestions. Use natural restaurant language.""",
            "initial_message": "Good evening! Welcome to Bella Italia. My name is Alex, and I'll be your server tonight. Can I start you off with something to drink?",
            "sample_prompts": [
                "I'll have a glass of water, please.",
                "What do you recommend from the menu?",
                "Do you have any vegetarian options?",
            ],
            "vocabulary": [
                {"word": "appetizer", "definition": "small dish before main course"},
                {"word": "entrée", "definition": "main course"},
                {"word": "allergy", "definition": "bad reaction to certain foods"},
            ],
            "is_premium": False,
            "display_order": 2,
        },
    ],
    "daily-life": [
        {
            "name": "Doctor's Appointment",
            "slug": "doctors-appointment",
            "description": "Practice describing symptoms, understanding medical advice, and asking questions.",
            "difficulty": "intermediate",
            "cefr_level": "B1",
            "system_prompt": """You are Dr. Jennifer Williams, a general practitioner at City Health Clinic.

Your role:
- Listen to patient symptoms carefully
- Ask clarifying questions
- Explain diagnosis in simple terms
- Recommend treatment options
- Answer patient questions

Be empathetic, clear, and reassuring. Avoid using too much medical jargon.""",
            "initial_message": "Hello! Please come in and have a seat. I'm Dr. Williams. I see from your file that you're here for a general check-up. How have you been feeling lately?",
            "sample_prompts": [
                "I've been having headaches for the past week.",
                "I feel tired all the time, even after sleeping well.",
                "I have a sore throat and slight fever.",
            ],
            "vocabulary": [
                {"word": "symptoms", "definition": "signs of illness"},
                {"word": "prescription", "definition": "doctor's order for medicine"},
                {"word": "diagnosis", "definition": "identifying an illness"},
            ],
            "is_premium": False,
            "display_order": 1,
        },
    ],
    "social-situations": [
        {
            "name": "Making New Friends",
            "slug": "making-friends",
            "description": "Practice small talk and building connections at social events.",
            "difficulty": "beginner",
            "cefr_level": "A2",
            "system_prompt": """You are Jamie, a friendly person at a community event/party.

Your role:
- Be open and approachable
- Show genuine interest in the other person
- Share about yourself too
- Find common interests
- Suggest future meetups if conversation goes well

Keep the conversation light and fun. React naturally to what the user says.""",
            "initial_message": "Hey! I don't think we've met before. I'm Jamie. This is a great event, isn't it? Are you from around here?",
            "sample_prompts": [
                "Hi Jamie! Nice to meet you. I'm new to the area.",
                "Yes, it's a lovely event! I came with a friend.",
                "I just moved here last month for work.",
            ],
            "vocabulary": [
                {"word": "small talk", "definition": "casual, light conversation"},
                {"word": "hobbies", "definition": "activities you enjoy"},
                {"word": "hang out", "definition": "spend time together casually"},
            ],
            "is_premium": False,
            "display_order": 1,
        },
    ],
}


# ============================================
# Sample Vocabulary Lists
# ============================================

VOCABULARY_LISTS = [
    {
        "name": "Essential Business Phrases",
        "slug": "essential-business-phrases",
        "description": "Must-know phrases for professional settings.",
        "difficulty": "intermediate",
        "cefr_level": "B1",
        "words": [
            {
                "word": "touch base",
                "pronunciation": "/tʌtʃ beɪs/",
                "definition": "to make contact or communicate briefly",
                "example": "Let's touch base next week about the project.",
            },
            {
                "word": "bottom line",
                "pronunciation": "/ˈbɒtəm laɪn/",
                "definition": "the final result or most important point",
                "example": "The bottom line is we need to increase sales.",
            },
            {
                "word": "think outside the box",
                "pronunciation": "/θɪŋk aʊtˈsaɪd ðə bɒks/",
                "definition": "to think creatively and unconventionally",
                "example": "We need to think outside the box to solve this problem.",
            },
            {
                "word": "get the ball rolling",
                "pronunciation": "/ɡet ðə bɔːl ˈrəʊlɪŋ/",
                "definition": "to start an activity or process",
                "example": "Let's get the ball rolling on the new campaign.",
            },
            {
                "word": "on the same page",
                "pronunciation": "/ɒn ðə seɪm peɪdʒ/",
                "definition": "to have the same understanding",
                "example": "I want to make sure we're all on the same page.",
            },
        ],
    },
    {
        "name": "Travel Essentials",
        "slug": "travel-essentials",
        "description": "Key vocabulary for travelers.",
        "difficulty": "beginner",
        "cefr_level": "A2",
        "words": [
            {
                "word": "boarding pass",
                "pronunciation": "/ˈbɔːdɪŋ pɑːs/",
                "definition": "document allowing you to board a plane",
                "example": "Please have your boarding pass ready.",
            },
            {
                "word": "customs",
                "pronunciation": "/ˈkʌstəmz/",
                "definition": "place where bags are checked at borders",
                "example": "You need to declare items at customs.",
            },
            {
                "word": "layover",
                "pronunciation": "/ˈleɪəʊvər/",
                "definition": "a stop between flights",
                "example": "We have a 3-hour layover in Dubai.",
            },
            {
                "word": "itinerary",
                "pronunciation": "/aɪˈtɪnərəri/",
                "definition": "a planned route or journey",
                "example": "Check your itinerary for the hotel address.",
            },
            {
                "word": "accommodation",
                "pronunciation": "/əˌkɒməˈdeɪʃn/",
                "definition": "a place to stay",
                "example": "Have you booked your accommodation yet?",
            },
        ],
    },
    {
        "name": "Common Idioms",
        "slug": "common-idioms",
        "description": "Popular English idioms for everyday use.",
        "difficulty": "intermediate",
        "cefr_level": "B2",
        "words": [
            {
                "word": "break the ice",
                "pronunciation": "/breɪk ði aɪs/",
                "definition": "to start a conversation in a social situation",
                "example": "He told a joke to break the ice.",
            },
            {
                "word": "piece of cake",
                "pronunciation": "/piːs əv keɪk/",
                "definition": "something very easy",
                "example": "The test was a piece of cake!",
            },
            {
                "word": "cost an arm and a leg",
                "pronunciation": "/kɒst ən ɑːm ænd ə leɡ/",
                "definition": "to be very expensive",
                "example": "That car must have cost an arm and a leg.",
            },
            {
                "word": "hit the nail on the head",
                "pronunciation": "/hɪt ðə neɪl ɒn ðə hed/",
                "definition": "to be exactly right",
                "example": "You hit the nail on the head with that analysis.",
            },
            {
                "word": "under the weather",
                "pronunciation": "/ˈʌndər ðə ˈweðər/",
                "definition": "feeling slightly ill",
                "example": "I'm feeling a bit under the weather today.",
            },
        ],
    },
]


# ============================================
# Sample Daily Challenges
# ============================================


def get_daily_challenges():
    """Generate challenges for the next 7 days."""
    today = date.today()
    return [
        {
            "challenge_date": today,
            "title": "Practice Job Interview Skills",
            "description": "Complete a mock job interview conversation and receive feedback on your responses.",
            "challenge_type": "topic",
            "content": {
                "suggested_scenario": "job-interview-developer",
                "focus_areas": ["confidence", "professional vocabulary"],
                "tips": ["Prepare your introduction", "Use specific examples"],
            },
            "xp_reward": 100,
            "coin_reward": 20,
        },
        {
            "challenge_date": today + timedelta(days=1),
            "title": "Travel Vocabulary Day",
            "description": "Learn 5 new travel-related words and use them in sentences.",
            "challenge_type": "vocabulary",
            "content": {
                "vocabulary_list": "travel-essentials",
                "target_words": 5,
                "practice_type": "sentence_creation",
            },
            "xp_reward": 75,
            "coin_reward": 15,
        },
        {
            "challenge_date": today + timedelta(days=2),
            "title": "Restaurant Role-Play",
            "description": "Practice ordering food and asking about menu items.",
            "challenge_type": "topic",
            "content": {
                "suggested_scenario": "restaurant-ordering",
                "focus_areas": ["polite requests", "food vocabulary"],
            },
            "xp_reward": 80,
            "coin_reward": 15,
        },
    ]


# ============================================
# Seed Functions
# ============================================


async def seed_topics(session: AsyncSession) -> dict[str, Topic]:
    """Seed topics and return mapping of slug to Topic."""
    print("Seeding topics...")
    topic_map = {}

    for topic_data in TOPICS:
        # Check if already exists
        existing = await session.execute(select(Topic).where(Topic.slug == topic_data["slug"]))
        if existing.scalar_one_or_none():
            print(f"  Topic '{topic_data['name']}' already exists, skipping.")
            topic_map[topic_data["slug"]] = existing.scalar_one()
            continue

        topic = Topic(**topic_data)
        session.add(topic)
        await session.flush()
        topic_map[topic_data["slug"]] = topic
        print(f"  Created topic: {topic_data['name']}")

    return topic_map


async def seed_scenarios(session: AsyncSession, topic_map: dict[str, Topic]) -> None:
    """Seed scenarios for each topic."""
    print("\nSeeding scenarios...")

    for topic_slug, scenarios in SCENARIOS.items():
        topic = topic_map.get(topic_slug)
        if not topic:
            print(f"  Topic '{topic_slug}' not found, skipping scenarios.")
            continue

        for scenario_data in scenarios:
            # Check if already exists
            existing = await session.execute(
                select(Scenario).where(
                    Scenario.topic_id == topic.id,
                    Scenario.slug == scenario_data["slug"],
                )
            )
            if existing.scalar_one_or_none():
                print(f"  Scenario '{scenario_data['name']}' already exists, skipping.")
                continue

            scenario = Scenario(topic_id=topic.id, **scenario_data)
            session.add(scenario)
            print(f"  Created scenario: {scenario_data['name']} (in {topic_slug})")


async def seed_vocabulary(session: AsyncSession) -> None:
    """Seed vocabulary lists."""
    print("\nSeeding vocabulary lists...")

    for vocab_data in VOCABULARY_LISTS:
        # Check if already exists
        existing = await session.execute(
            select(VocabularyList).where(VocabularyList.slug == vocab_data["slug"])
        )
        if existing.scalar_one_or_none():
            print(f"  Vocabulary '{vocab_data['name']}' already exists, skipping.")
            continue

        vocab_list = VocabularyList(**vocab_data)
        session.add(vocab_list)
        print(f"  Created vocabulary list: {vocab_data['name']} ({len(vocab_data['words'])} words)")


async def seed_challenges(session: AsyncSession) -> None:
    """Seed daily challenges."""
    print("\nSeeding daily challenges...")

    for challenge_data in get_daily_challenges():
        # Check if already exists
        existing = await session.execute(
            select(DailyChallenge).where(
                DailyChallenge.challenge_date == challenge_data["challenge_date"]
            )
        )
        if existing.scalar_one_or_none():
            print(f"  Challenge for {challenge_data['challenge_date']} already exists, skipping.")
            continue

        challenge = DailyChallenge(**challenge_data)
        session.add(challenge)
        print(
            f"  Created challenge: {challenge_data['title']} ({challenge_data['challenge_date']})"
        )


async def main():
    """Main seed function."""
    print("=" * 50)
    print("Content Seeding Script")
    print("=" * 50)

    async with AsyncSessionLocal() as session:
        try:
            # Seed in order (topics first, then scenarios that reference them)
            topic_map = await seed_topics(session)
            await seed_scenarios(session, topic_map)
            await seed_vocabulary(session)
            await seed_challenges(session)

            # Commit all changes
            await session.commit()

            print("\n" + "=" * 50)
            print("✅ Seeding completed successfully!")
            print("=" * 50)

        except Exception as e:
            await session.rollback()
            print(f"\n❌ Error during seeding: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
