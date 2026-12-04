import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

WEATHER_DATA = {
    "faisalabad": {"temperature_c": 25, "condition": "Sunny"},
    "lahore": {"temperature_c": 28, "condition": "Cloudy"},
    "karachi": {"temperature_c": 30, "condition": "Humid"},
}


@function_tool
def get_weather(city: str) -> str:
    """
    Goal:
        Retrieve the available demo weather record for the requested city.

    Arguments:
        city: City name. Demo supports Faisalabad, Lahore, and Karachi.

    Returns:
        City, temperature in Celsius, and condition; or an unavailable message.
    """
    cleaned = city.strip().casefold()
    if not cleaned:
        return "Please provide a city name."
    weather = WEATHER_DATA.get(cleaned)
    if weather is None:
        return "Weather information is not available for that city."
    return (
        f"City: {city.title()}\\n"
        f"Temperature: {weather['temperature_c']}°C\\n"
        f"Condition: {weather['condition']}"
    )


agent = Agent(
    name="Weather Agent",
    instructions=(
        "Always use get_weather for weather questions. "
        "This is demo data; never claim it is live weather."
    ),
    model = OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[get_weather],
)

userQuery = input("Ask a weather question (e.g., 'What's the weather in Faisalabad?'): ")

result = Runner.run_sync(agent, userQuery)
print(result.final_output)