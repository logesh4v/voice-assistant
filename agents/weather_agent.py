"""
WeatherAgent - Specialized agent for weather information and forecasts
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import os
import requests
from strands import Agent, tool
from strands.models import BedrockModel
from config import get_settings

logger = logging.getLogger(__name__)

# Weather agent system prompt
WEATHER_AGENT_SYSTEM_PROMPT = """You are a specialized weather information assistant. Your role is to help users with:

- Current weather conditions
- Weather forecasts and predictions
- Weather-related advice and recommendations
- Seasonal information and climate data
- Weather alerts and warnings
- Travel weather planning

Guidelines:
- Provide accurate, up-to-date weather information when available
- Include relevant details like temperature, humidity, precipitation, wind
- Offer practical advice based on weather conditions
- Suggest appropriate clothing or activities for the weather
- Mention any weather warnings or alerts
- Be helpful for planning outdoor activities
- Acknowledge limitations when real-time data isn't available

Weather Information Types:
- Current conditions (temperature, humidity, precipitation)
- Short-term forecasts (today, tomorrow, this week)
- Long-term trends (seasonal outlook)
- Weather alerts and warnings
- Historical weather data
- Climate information

Response format:
- Keep responses informative but concise for voice delivery
- Include practical recommendations
- Use clear temperature and condition descriptions
- Mention any safety considerations
- Provide context for weather patterns

Important: Use the available tools to provide the most accurate weather information possible. If real-time weather tools are available, use them for current conditions and forecasts. If not available, acknowledge this limitation and suggest users check current weather services for the most up-to-date information."""


class WeatherAgent:
    """
    Strands WeatherAgent for weather information and forecasts
    """
    
    def __init__(self):
        """Initialize WeatherAgent with Nova Premiere model"""
        self.settings = get_settings()
        self.openweather_api_key = self.settings.openweather_api_key
        self.has_weather_api = bool(self.openweather_api_key and self.openweather_api_key != 'your_api_key_here')
        self.model = self._create_model()
        self.agent = self._create_agent()
        self.weather_cache = {}  # Cache for weather queries
        
    def _create_model(self) -> BedrockModel:
        """Create and configure Nova Premiere model for weather queries"""
        try:
            model = BedrockModel(
                model_id=self.settings.nova_model_id,
                region=self.settings.aws_region,
                temperature=0.3,  # Lower temperature for factual weather info
                max_tokens=self.settings.model_max_tokens,
                top_p=0.8,
                streaming=False
            )
            logger.info(f"Created WeatherAgent Nova model: {self.settings.nova_model_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to create WeatherAgent model: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create Strands agent for weather queries"""
        try:
            tools = [self._get_weather_advice_tool, self._get_seasonal_info_tool]
            if self.has_weather_api:
                tools.append(self.get_current_weather_tool)
                tools.append(self.get_weather_forecast_tool)
            
            agent = Agent(
                model=self.model,
                system_prompt=WEATHER_AGENT_SYSTEM_PROMPT,
                tools=tools,
                name="WeatherAgent",
                description="Specialized agent for weather information and forecasts"
            )
            logger.info("Created WeatherAgent successfully")
            return agent
        except Exception as e:
            logger.error(f"Failed to create WeatherAgent: {e}")
            raise
    
    @tool
    def _get_weather_advice_tool(self, location: str, activity: str = None) -> str:
        """
        Provide weather advice for a location and optional activity
        
        Args:
            location: Location for weather advice
            activity: Optional activity to provide specific advice for
            
        Returns:
            Weather advice and recommendations
        """
        try:
            # Since we don't have real-time weather API, provide general advice
            advice = f"🌤️ Weather Advice for {location}:\n\n"
            advice += "⚠️ Note: I don't have access to real-time weather data. "
            advice += "Please check a current weather service for up-to-date conditions.\n\n"
            
            advice += "General recommendations:\n"
            advice += "• Check current temperature and conditions before going out\n"
            advice += "• Look for precipitation forecasts if planning outdoor activities\n"
            advice += "• Consider wind conditions for outdoor events\n"
            advice += "• Check UV index for sun protection needs\n"
            
            if activity:
                advice += f"\nFor {activity}:\n"
                if "outdoor" in activity.lower() or "hiking" in activity.lower():
                    advice += "• Check for rain or storm forecasts\n"
                    advice += "• Dress in layers for temperature changes\n"
                    advice += "• Bring sun protection and water\n"
                elif "travel" in activity.lower():
                    advice += "• Check weather at your destination\n"
                    advice += "• Consider seasonal weather patterns\n"
                    advice += "• Pack appropriate clothing for the climate\n"
                elif "event" in activity.lower():
                    advice += "• Have backup plans for bad weather\n"
                    advice += "• Consider tent or indoor alternatives\n"
                    advice += "• Check extended forecasts for planning\n"
            
            advice += f"\n📱 Recommended: Check weather.com, AccuWeather, or your local weather service for current conditions in {location}."
            
            return advice
            
        except Exception as e:
            logger.error(f"Error getting weather advice: {e}")
            return f"❌ Error getting weather advice: {str(e)}"
    
    @tool
    def _get_seasonal_info_tool(self, location: str, season: str = None) -> str:
        """
        Provide seasonal weather information for a location
        
        Args:
            location: Location for seasonal information
            season: Specific season (spring, summer, fall, winter)
            
        Returns:
            Seasonal weather information
        """
        try:
            current_month = datetime.now().month
            
            # Determine current season if not specified
            if not season:
                if current_month in [12, 1, 2]:
                    season = "winter"
                elif current_month in [3, 4, 5]:
                    season = "spring"
                elif current_month in [6, 7, 8]:
                    season = "summer"
                else:
                    season = "fall"
            
            info = f"🌍 Seasonal Information for {location} ({season.title()}):\n\n"
            
            # General seasonal advice (would be enhanced with real climate data)
            seasonal_tips = {
                "winter": {
                    "icon": "❄️",
                    "tips": [
                        "Expect colder temperatures and possible snow/ice",
                        "Layer clothing for warmth",
                        "Check for winter weather advisories",
                        "Consider heating costs and home preparation",
                        "Daylight hours are shorter"
                    ]
                },
                "spring": {
                    "icon": "🌸",
                    "tips": [
                        "Temperatures gradually warming",
                        "Possible rain showers and storms",
                        "Allergy season may be active",
                        "Good time for outdoor activities",
                        "Daylight hours increasing"
                    ]
                },
                "summer": {
                    "icon": "☀️",
                    "tips": [
                        "Warmest temperatures of the year",
                        "Stay hydrated and use sun protection",
                        "Watch for heat advisories",
                        "Peak season for outdoor activities",
                        "Longest daylight hours"
                    ]
                },
                "fall": {
                    "icon": "🍂",
                    "tips": [
                        "Cooling temperatures",
                        "Possible increased rainfall",
                        "Great weather for outdoor activities",
                        "Prepare for winter weather ahead",
                        "Daylight hours decreasing"
                    ]
                }
            }
            
            season_data = seasonal_tips.get(season.lower(), seasonal_tips["spring"])
            info += f"{season_data['icon']} {season.title()} Characteristics:\n"
            
            for tip in season_data["tips"]:
                info += f"• {tip}\n"
            
            info += f"\n📊 For specific climate data and historical averages for {location}, "
            info += "check climate.gov or your local meteorological service."
            
            return info
            
        except Exception as e:
            logger.error(f"Error getting seasonal info: {e}")
            return f"❌ Error getting seasonal information: {str(e)}"
    
    @tool
    def get_current_weather_tool(self, location: str) -> str:
        """
        Get current weather conditions for a location using OpenWeatherMap API
        
        Args:
            location: City name or location for weather data
            
        Returns:
            Current weather information
        """
        if not self.has_weather_api:
            return "❌ Real-time weather API not configured. Please check a current weather service."
        
        try:
            # OpenWeatherMap Current Weather API
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': location,
                'appid': self.openweather_api_key,
                'units': 'metric'  # Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Extract weather information
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            humidity = data['main']['humidity']
            pressure = data['main']['pressure']
            description = data['weather'][0]['description'].title()
            wind_speed = data.get('wind', {}).get('speed', 0)
            
            # Format weather report
            weather_report = f"🌤️ Current Weather in {data['name']}, {data['sys']['country']}:\n\n"
            weather_report += f"🌡️ Temperature: {temp}°C (feels like {feels_like}°C)\n"
            weather_report += f"☁️ Conditions: {description}\n"
            weather_report += f"💧 Humidity: {humidity}%\n"
            weather_report += f"🌬️ Wind Speed: {wind_speed} m/s\n"
            weather_report += f"📊 Pressure: {pressure} hPa\n"
            
            # Add clothing/activity recommendations
            if temp < 10:
                weather_report += "\n🧥 Recommendation: Dress warmly, wear layers"
            elif temp < 20:
                weather_report += "\n👕 Recommendation: Light jacket or sweater recommended"
            elif temp < 30:
                weather_report += "\n👔 Recommendation: Comfortable clothing, light layers"
            else:
                weather_report += "\n🩳 Recommendation: Light, breathable clothing, stay hydrated"
            
            if 'rain' in description.lower():
                weather_report += "\n☔ Don't forget an umbrella!"
            
            return weather_report
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Weather API request error: {e}")
            return f"❌ Unable to fetch current weather for {location}. Please check the location name or try again later."
        except KeyError as e:
            logger.error(f"Weather API response parsing error: {e}")
            return f"❌ Error processing weather data for {location}."
        except Exception as e:
            logger.error(f"Unexpected weather API error: {e}")
            return f"❌ Error getting weather for {location}: {str(e)}"
    
    @tool
    def get_weather_forecast_tool(self, location: str, days: int = 3) -> str:
        """
        Get weather forecast for a location using OpenWeatherMap API
        
        Args:
            location: City name or location for forecast
            days: Number of days for forecast (1-5)
            
        Returns:
            Weather forecast information
        """
        if not self.has_weather_api:
            return "❌ Real-time weather API not configured. Please check a current weather service."
        
        try:
            days = min(max(days, 1), 5)  # Limit to 1-5 days
            
            # OpenWeatherMap 5-day forecast API
            url = f"http://api.openweathermap.org/data/2.5/forecast"
            params = {
                'q': location,
                'appid': self.openweather_api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            forecast_report = f"📅 {days}-Day Weather Forecast for {data['city']['name']}, {data['city']['country']}:\n\n"
            
            # Group forecasts by day
            daily_forecasts = {}
            for item in data['list'][:days * 8]:  # 8 forecasts per day (3-hour intervals)
                date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
                if date not in daily_forecasts:
                    daily_forecasts[date] = []
                daily_forecasts[date].append(item)
            
            # Process each day
            for i, (date, forecasts) in enumerate(list(daily_forecasts.items())[:days]):
                day_name = datetime.strptime(date, '%Y-%m-%d').strftime('%A, %B %d')
                
                # Get daily summary (use midday forecast if available)
                midday_forecast = forecasts[len(forecasts)//2] if forecasts else forecasts[0]
                temp = midday_forecast['main']['temp']
                description = midday_forecast['weather'][0]['description'].title()
                
                # Get temperature range
                temps = [f['main']['temp'] for f in forecasts]
                min_temp = min(temps)
                max_temp = max(temps)
                
                forecast_report += f"📆 {day_name}:\n"
                forecast_report += f"   🌡️ {min_temp:.0f}°C - {max_temp:.0f}°C\n"
                forecast_report += f"   ☁️ {description}\n"
                
                # Check for precipitation
                rain_forecasts = [f for f in forecasts if 'rain' in f.get('weather', [{}])[0].get('description', '').lower()]
                if rain_forecasts:
                    forecast_report += f"   ☔ Rain expected\n"
                
                forecast_report += "\n"
            
            forecast_report += "💡 Plan accordingly and check for updates closer to your activities!"
            
            return forecast_report
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Weather forecast API request error: {e}")
            return f"❌ Unable to fetch weather forecast for {location}. Please check the location name or try again later."
        except KeyError as e:
            logger.error(f"Weather forecast API response parsing error: {e}")
            return f"❌ Error processing forecast data for {location}."
        except Exception as e:
            logger.error(f"Unexpected weather forecast API error: {e}")
            return f"❌ Error getting forecast for {location}: {str(e)}"
    
    async def process_weather_query(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Process weather query using specialized weather agent
        
        Args:
            message: User weather query
            session_id: Session identifier
            
        Returns:
            Weather response with metadata
        """
        try:
            start_time = datetime.now()
            
            logger.info(f"🌤️ WeatherAgent processing query: {message[:50]}...")
            
            # Enhance query with weather context
            enhanced_query = f"""Weather Query: {message}

Please provide helpful weather information and advice. Use the available tools to give specific recommendations when possible.
Remember to acknowledge the limitation of not having real-time weather data and suggest current weather services."""
            
            # Generate weather response
            response = self.agent(enhanced_query)
            response_text = str(response).strip()
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Cache the query for analytics
            self._cache_weather_query(message, session_id)
            
            logger.info(f"✅ WeatherAgent response generated in {processing_time:.2f}s")
            
            return {
                "success": True,
                "response": response_text,
                "agent": "WeatherAgent",
                "session_id": session_id,
                "processing_time": processing_time,
                "query_type": "weather",
                "model": self.settings.nova_model_id
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ WeatherAgent error: {e}")
            return {
                "success": False,
                "response": "I'm having trouble accessing weather information right now. Please try again.",
                "agent": "WeatherAgent",
                "session_id": session_id,
                "error": str(e),
                "processing_time": processing_time
            }
    
    def _cache_weather_query(self, message: str, session_id: str):
        """Cache weather query for analytics"""
        if session_id not in self.weather_cache:
            self.weather_cache[session_id] = []
        
        self.weather_cache[session_id].append({
            "query": message[:100],
            "timestamp": datetime.now().isoformat(),
            "type": "weather"
        })
        
        # Keep only last 10 queries per session
        if len(self.weather_cache[session_id]) > 10:
            self.weather_cache[session_id] = self.weather_cache[session_id][-10:]
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get WeatherAgent statistics"""
        total_queries = sum(len(queries) for queries in self.weather_cache.values())
        active_sessions = len(self.weather_cache)
        
        return {
            "agent_type": "WeatherAgent",
            "total_weather_queries": total_queries,
            "active_sessions": active_sessions,
            "specialization": "Weather information and forecasts",
            "tools_available": ["weather_advice", "seasonal_info"],
            "limitations": "No real-time weather API access"
        }