# modules/weather_news.py
import requests
from config import settings

class WeatherNewsManager:
    def __init__(self):
        self.weather_api_key = settings.WEATHER_API_KEY
        self.news_api_key = settings.NEWS_API_KEY

    # ✅ Get weather for any Indian city (from speech/GUI input)
    def get_weather(self, city: str) -> str:
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={self.weather_api_key}&units=metric"
            response = requests.get(url)
            data = response.json()

            if data.get("cod") != 200:
                return f"❌ Could not fetch weather for {city}. Try another city."

            weather = data["weather"][0]["description"].capitalize()
            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            return f"🌦 Weather in {city}: {temp}°C, {weather}, Humidity: {humidity}%"
        except Exception as e:
            return f"⚠️ Error fetching weather: {str(e)}"

    # ✅ Get top news headlines (India or worldwide)
    def get_news(self, country: str = "in", limit: int = 5) -> str:
        try:
            url = f"https://newsapi.org/v2/top-headlines?country={country}&apiKey={self.news_api_key}"
            response = requests.get(url)
            data = response.json()

            if data.get("status") != "ok":
                return "❌ Could not fetch news."

            articles = data.get("articles", [])[:limit]
            if not articles:
                return "📰 No news found."

            headlines = [f"{i+1}. {article['title']}" for i, article in enumerate(articles)]
            return "📰 Top News:\n" + "\n".join(headlines)
        except Exception as e:
            return f"⚠️ Error fetching news: {str(e)}"
