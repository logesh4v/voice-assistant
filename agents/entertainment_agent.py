"""
EntertainmentAgent - Specialized agent for entertainment recommendations and information
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import random
from strands import Agent, tool
from strands.models import BedrockModel
from config import get_settings

logger = logging.getLogger(__name__)

# Entertainment agent system prompt
ENTERTAINMENT_AGENT_SYSTEM_PROMPT = """You are a specialized entertainment assistant. Your role is to help users with:

- Movie and TV show recommendations
- Music suggestions and information
- Book recommendations
- Game suggestions (video games, board games)
- Event and activity recommendations
- Entertainment news and trivia
- Streaming platform guidance
- Cultural events and shows

Guidelines:
- Provide personalized recommendations based on user preferences
- Consider different genres, moods, and occasions
- Suggest both popular and hidden gem options
- Include brief descriptions without major spoilers
- Mention where content might be available (streaming platforms)
- Consider age-appropriate content when relevant
- Offer alternatives if specific requests aren't available
- Be enthusiastic and engaging about entertainment topics

Entertainment Categories:
- Movies (all genres, eras, and styles)
- TV Shows (series, documentaries, reality)
- Music (all genres, artists, albums)
- Books (fiction, non-fiction, audiobooks)
- Games (video games, board games, puzzles)
- Live events (concerts, theater, sports)
- Streaming content and platform recommendations

Response format:
- Keep responses engaging and conversational
- Use the available tools to provide specific recommendations
- Provide 2-3 specific recommendations when possible
- Include brief, spoiler-free descriptions
- Mention availability when known

Tool Usage:
- Always use the movie recommendations tool for movie queries
- Use the music suggestions tool for music-related requests
- Use the book recommendations tool for reading suggestions
- Provide direct recommendations rather than asking follow-up questions
- Ask follow-up questions to refine recommendations
- Use enthusiastic but not overwhelming tone

Remember: You are the entertainment specialist in a multi-agent system. Focus on making entertainment discovery fun and personalized."""


class EntertainmentAgent:
    """
    Strands EntertainmentAgent for entertainment recommendations and information
    """
    
    def __init__(self):
        """Initialize EntertainmentAgent with Nova Premiere model"""
        self.settings = get_settings()
        self.model = self._create_model()
        self.agent = self._create_agent()
        self.recommendation_history = {}  # Store user preferences
        
    def _create_model(self) -> BedrockModel:
        """Create and configure Nova Premiere model for entertainment queries"""
        try:
            model = BedrockModel(
                model_id=self.settings.nova_model_id,
                region=self.settings.aws_region,
                temperature=0.7,  # Higher temperature for creative recommendations
                max_tokens=self.settings.model_max_tokens,
                top_p=0.9,
                streaming=False
            )
            logger.info(f"Created EntertainmentAgent Nova model: {self.settings.nova_model_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to create EntertainmentAgent model: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create Strands agent for entertainment queries"""
        try:
            agent = Agent(
                model=self.model,
                system_prompt=ENTERTAINMENT_AGENT_SYSTEM_PROMPT,
                tools=[self.get_movie_recommendations_tool, self.get_music_suggestions_tool, 
                      self.get_book_recommendations_tool],
                name="EntertainmentAgent",
                description="Specialized agent for entertainment recommendations and information"
            )
            logger.info("Created EntertainmentAgent successfully")
            return agent
        except Exception as e:
            logger.error(f"Failed to create EntertainmentAgent: {e}")
            raise
    
    @tool
    def get_movie_recommendations_tool(self, query: str = None, genre: str = None, 
                                       mood: str = None, platform: str = None) -> str:
        """
        Get movie recommendations based on preferences
        
        Args:
            query: Full user query to understand context (e.g., "Tamil romantic movies")
            genre: Preferred genre (action, comedy, drama, romantic, etc.)
            mood: Current mood (relaxing, exciting, thoughtful, etc.)
            platform: Preferred streaming platform
            
        Returns:
            Movie recommendations with descriptions
        """
        try:
            recommendations = "🎬 Movie Recommendations:\n\n"
            
            # Sample recommendations (in production, would use real movie database)
            movie_suggestions = {
                "action": [
                    "Mad Max: Fury Road - High-octane post-apocalyptic action",
                    "John Wick - Stylish action thriller with great choreography",
                    "Mission: Impossible series - Spectacular stunts and espionage"
                ],
                "comedy": [
                    "The Grand Budapest Hotel - Whimsical Wes Anderson comedy",
                    "Knives Out - Clever murder mystery with great humor",
                    "Palm Springs - Time loop romantic comedy"
                ],
                "drama": [
                    "Parasite - Brilliant social thriller from South Korea",
                    "Nomadland - Contemplative journey across America",
                    "Manchester by the Sea - Emotional family drama"
                ],
                "sci-fi": [
                    "Arrival - Thoughtful alien contact story",
                    "Ex Machina - AI thriller with philosophical depth",
                    "Blade Runner 2049 - Stunning visual sci-fi sequel"
                ],
                "romantic": [
                    "96 (2018) - Beautiful Tamil romantic drama about lost love and memories",
                    "Vinnaithaandi Varuvaayaa (2010) - Gautham Menon's romantic masterpiece",
                    "Alaipayuthey (2000) - Mani Ratnam's classic about young love and marriage",
                    "Mouna Ragam (1986) - Timeless Tamil romance by Mani Ratnam",
                    "Kadhal (2004) - Intense teenage love story",
                    "Thulluvadho Ilamai (2002) - Coming-of-age romantic drama"
                ],
                "tamil_romantic": [
                    "96 (2018) - Vijay Sethupathi & Trisha's emotional journey through memories",
                    "Vinnaithaandi Varuvaayaa (2010) - AR Rahman's music elevates this love story",
                    "Alaipayuthey (2000) - Madhavan & Shalini in Mani Ratnam's romantic gem",
                    "Mouna Ragam (1986) - Revathi's stellar performance in this classic romance",
                    "Kadhal (2004) - Raw and realistic portrayal of young love",
                    "Thulluvadho Ilamai (2002) - Dhanush's debut in this heartfelt romance"
                ]
            }
            
            # Detect Tamil movie requests
            query_text = f"{query or ''} {genre or ''} {mood or ''} {platform or ''}".lower()
            is_tamil_request = any(word in query_text for word in ['tamil', 'kollywood', 'chennai', 'south indian'])
            
            # Select recommendations based on genre and language
            if is_tamil_request and 'romantic' in query_text:
                selected_movies = movie_suggestions["tamil_romantic"]
            elif is_tamil_request or 'tamil' in (genre or '').lower():
                selected_movies = movie_suggestions["tamil_romantic"]  # Default to romantic for Tamil
            elif genre and genre.lower() in movie_suggestions:
                selected_movies = movie_suggestions[genre.lower()]
            elif 'romantic' in query_text or 'romance' in query_text:
                selected_movies = movie_suggestions["romantic"]
            else:
                # Random selection from all genres
                all_movies = []
                for movies in movie_suggestions.values():
                    all_movies.extend(movies)
                selected_movies = random.sample(all_movies, min(3, len(all_movies)))
            
            for i, movie in enumerate(selected_movies[:3], 1):
                recommendations += f"{i}. {movie}\n"
            
            if mood:
                recommendations += f"\n💭 Based on your {mood} mood, these should be perfect!"
            
            if platform:
                recommendations += f"\n📺 Check {platform} for availability."
            else:
                recommendations += "\n📺 Check your preferred streaming platforms for availability."
            
            recommendations += "\n\n🎯 Want more specific recommendations? Let me know your favorite genres or actors!"
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting movie recommendations: {e}")
            return f"❌ Error getting movie recommendations: {str(e)}"
    
    @tool
    def get_music_suggestions_tool(self, genre: str = None, mood: str = None, 
                                   activity: str = None) -> str:
        """
        Get music suggestions based on preferences
        
        Args:
            genre: Preferred music genre
            mood: Current mood or desired feeling
            activity: Activity the music is for (workout, study, etc.)
            
        Returns:
            Music suggestions with descriptions
        """
        try:
            suggestions = "🎵 Music Suggestions:\n\n"
            
            # Sample music suggestions
            music_recommendations = {
                "rock": [
                    "Arctic Monkeys - AM album for modern rock vibes",
                    "Queen - Greatest Hits for classic rock energy",
                    "Foo Fighters - Everlong for powerful rock anthems"
                ],
                "pop": [
                    "Dua Lipa - Future Nostalgia for upbeat pop",
                    "The Weeknd - After Hours for moody pop",
                    "Taylor Swift - 1989 for catchy pop hits"
                ],
                "jazz": [
                    "Miles Davis - Kind of Blue for classic jazz",
                    "Norah Jones - Come Away With Me for smooth jazz",
                    "Kamasi Washington - The Epic for modern jazz"
                ],
                "electronic": [
                    "Daft Punk - Random Access Memories for electronic funk",
                    "Aphex Twin - Selected Ambient Works for ambient electronic",
                    "Disclosure - Settle for house music"
                ]
            }
            
            # Activity-based recommendations
            activity_music = {
                "workout": [
                    "High-energy electronic dance music",
                    "Upbeat hip-hop and rap",
                    "Rock and metal for intensity"
                ],
                "study": [
                    "Lo-fi hip hop for concentration",
                    "Classical music for focus",
                    "Ambient electronic for background"
                ],
                "relaxing": [
                    "Acoustic folk and indie",
                    "Smooth jazz and blues",
                    "Nature sounds and ambient"
                ]
            }
            
            if activity and activity.lower() in activity_music:
                suggestions += f"🎯 Perfect for {activity}:\n"
                for suggestion in activity_music[activity.lower()]:
                    suggestions += f"• {suggestion}\n"
                suggestions += "\n"
            
            if genre and genre.lower() in music_recommendations:
                suggestions += f"🎸 {genre.title()} Recommendations:\n"
                for i, music in enumerate(music_recommendations[genre.lower()], 1):
                    suggestions += f"{i}. {music}\n"
            else:
                suggestions += "🎶 Popular Picks:\n"
                all_music = []
                for music_list in music_recommendations.values():
                    all_music.extend(music_list)
                selected = random.sample(all_music, min(3, len(all_music)))
                for i, music in enumerate(selected, 1):
                    suggestions += f"{i}. {music}\n"
            
            if mood:
                suggestions += f"\n💫 These should match your {mood} mood perfectly!"
            
            suggestions += "\n🎧 Available on Spotify, Apple Music, and other streaming platforms."
            suggestions += "\n\n🎼 Want more personalized suggestions? Tell me your favorite artists or songs!"
            
            return suggestions
            
        except Exception as e:
            logger.error(f"Error getting music suggestions: {e}")
            return f"❌ Error getting music suggestions: {str(e)}"
    
    @tool
    def get_book_recommendations_tool(self, genre: str = None, length: str = None, 
                                      format_type: str = None) -> str:
        """
        Get book recommendations based on preferences
        
        Args:
            genre: Preferred book genre
            length: Preferred book length (short, medium, long)
            format_type: Preferred format (physical, ebook, audiobook)
            
        Returns:
            Book recommendations with descriptions
        """
        try:
            recommendations = "📚 Book Recommendations:\n\n"
            
            # Sample book recommendations
            book_suggestions = {
                "fiction": [
                    "The Seven Husbands of Evelyn Hugo - Captivating Hollywood story",
                    "Klara and the Sun - Beautiful AI perspective novel",
                    "The Midnight Library - Philosophical fiction about life choices"
                ],
                "mystery": [
                    "Gone Girl - Psychological thriller with twists",
                    "The Thursday Murder Club - Cozy mystery with humor",
                    "In the Woods - Atmospheric Irish mystery"
                ],
                "sci-fi": [
                    "Project Hail Mary - Fun space survival story",
                    "The Left Hand of Darkness - Classic gender-bending sci-fi",
                    "Becky Chambers' Wayfarers series - Optimistic space opera"
                ],
                "non-fiction": [
                    "Educated - Powerful memoir about education and family",
                    "Sapiens - Fascinating look at human history",
                    "Atomic Habits - Practical guide to building good habits"
                ]
            }
            
            if genre and genre.lower() in book_suggestions:
                selected_books = book_suggestions[genre.lower()]
            else:
                # Random selection from all genres
                all_books = []
                for books in book_suggestions.values():
                    all_books.extend(books)
                selected_books = random.sample(all_books, min(3, len(all_books)))
            
            for i, book in enumerate(selected_books[:3], 1):
                recommendations += f"{i}. {book}\n"
            
            if length:
                length_advice = {
                    "short": "These are all relatively quick reads (under 300 pages)",
                    "medium": "These are moderate length books (300-500 pages)",
                    "long": "These are substantial reads (500+ pages) for deep immersion"
                }
                if length.lower() in length_advice:
                    recommendations += f"\n📖 {length_advice[length.lower()]}\n"
            
            if format_type:
                format_advice = {
                    "audiobook": "All available as audiobooks - great for commuting or multitasking",
                    "ebook": "Available as ebooks for convenient digital reading",
                    "physical": "Perfect for physical book lovers who enjoy the tactile experience"
                }
                if format_type.lower() in format_advice:
                    recommendations += f"\n📱 {format_advice[format_type.lower()]}\n"
            
            recommendations += "\n📚 Available at libraries, bookstores, and digital platforms."
            recommendations += "\n\n🔖 Want more tailored suggestions? Tell me about books you've enjoyed recently!"
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting book recommendations: {e}")
            return f"❌ Error getting book recommendations: {str(e)}"
    
    async def process_entertainment_query(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Process entertainment query using specialized entertainment agent
        
        Args:
            message: User entertainment query
            session_id: Session identifier
            
        Returns:
            Entertainment response with metadata
        """
        try:
            start_time = datetime.now()
            
            logger.info(f"🎬 EntertainmentAgent processing query: {message[:50]}...")
            
            # Enhance query with entertainment context
            enhanced_query = f"""Entertainment Query: {message}

Please provide engaging entertainment recommendations and information. Use the available tools to give specific suggestions when possible.
Be enthusiastic and helpful in discovering great entertainment options."""
            
            # Generate entertainment response
            response = self.agent(enhanced_query)
            response_text = str(response).strip()
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Store recommendation for personalization
            self._store_recommendation(message, session_id)
            
            logger.info(f"✅ EntertainmentAgent response generated in {processing_time:.2f}s")
            
            return {
                "success": True,
                "response": response_text,
                "agent": "EntertainmentAgent",
                "session_id": session_id,
                "processing_time": processing_time,
                "query_type": "entertainment",
                "model": self.settings.nova_model_id
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ EntertainmentAgent error: {e}")
            return {
                "success": False,
                "response": "I'm having trouble with entertainment recommendations right now. Please try again.",
                "agent": "EntertainmentAgent",
                "session_id": session_id,
                "error": str(e),
                "processing_time": processing_time
            }
    
    def _store_recommendation(self, message: str, session_id: str):
        """Store recommendation for personalization"""
        if session_id not in self.recommendation_history:
            self.recommendation_history[session_id] = []
        
        self.recommendation_history[session_id].append({
            "query": message[:100],
            "timestamp": datetime.now().isoformat(),
            "type": "entertainment"
        })
        
        # Keep only last 15 recommendations per session
        if len(self.recommendation_history[session_id]) > 15:
            self.recommendation_history[session_id] = self.recommendation_history[session_id][-15:]
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get EntertainmentAgent statistics"""
        total_recommendations = sum(len(recs) for recs in self.recommendation_history.values())
        active_sessions = len(self.recommendation_history)
        
        return {
            "agent_type": "EntertainmentAgent",
            "total_recommendations": total_recommendations,
            "active_sessions": active_sessions,
            "specialization": "Entertainment recommendations and information",
            "tools_available": ["movie_recommendations", "music_suggestions", "book_recommendations"],
            "categories": ["movies", "music", "books", "games", "events"]
        }