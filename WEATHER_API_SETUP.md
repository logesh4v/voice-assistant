# Weather API Setup Guide

## Getting Real-Time Weather Data

The WeatherAgent can provide real-time weather information when configured with a weather API key.

### Option 1: OpenWeatherMap (Recommended - Free)

1. **Sign up for free account:**
   - Go to [OpenWeatherMap](https://openweathermap.org/api)
   - Click "Sign Up" and create a free account
   - Free tier includes: 1,000 API calls/day, current weather, 5-day forecast

2. **Get your API key:**
   - After signing up, go to your [API keys page](https://home.openweathermap.org/api_keys)
   - Copy your default API key

3. **Configure the application:**
   - Open `.env` file in the alexa-voice-assistant directory
   - Replace `your_api_key_here` with your actual API key:
   ```
   OPENWEATHER_API_KEY=your_actual_api_key_here
   ```

4. **Restart the application:**
   - Stop the current server (Ctrl+C)
   - Start it again: `python app.py`

### What You Get With Real-Time Weather:

✅ **Current Weather Conditions:**
- Temperature, humidity, pressure
- Weather description (sunny, cloudy, rainy, etc.)
- Wind speed and direction
- Clothing recommendations

✅ **Weather Forecasts:**
- 1-5 day forecasts
- Daily temperature ranges
- Precipitation predictions
- Activity planning advice

### Without API Key:

❌ **Limited to:**
- General climate information
- Seasonal advice
- Weather planning tips
- Recommendations to check current weather services

### Example Queries That Work Better With API:

- "What's the weather like in New York right now?"
- "Will it rain tomorrow in London?"
- "Should I bring a jacket to Paris this weekend?"
- "What's the 5-day forecast for Tokyo?"

### Troubleshooting:

**API Key Not Working?**
- Make sure you've activated your account via email
- Wait 10-15 minutes after creating the key (activation delay)
- Check that the key is correctly copied (no extra spaces)

**Rate Limits?**
- Free tier: 1,000 calls/day
- Each weather query uses 1-2 API calls
- Upgrade to paid plan if needed

**Location Not Found?**
- Try different location formats: "New York", "New York, NY", "New York, US"
- Use major city names when possible
- Check spelling of location names