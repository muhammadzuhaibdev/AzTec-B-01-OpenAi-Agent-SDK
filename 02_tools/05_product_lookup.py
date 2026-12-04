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


PRODUCTS = [
    {"id": 1, "name": "iPhone 17", "price_pkr": 250000, "stock": 10},
    {"id": 2, "name": "Samsung S25", "price_pkr": 220000, "stock": 5},
]


@function_tool
def get_product(name: str) -> str:
    """Find a product and return its price and stock.

    Goal:
        Retrieve product details when asked about a product by name.

    Arguments:
        name: Product name to search for. Matching ignores letter case.

    Returns:
        Product name, price in PKR, and stock quantity; or 'Product not found.'
    """
    cleaned = name.strip().casefold()
    if not cleaned:
        return "Please provide a product name."
    for product in PRODUCTS:
        if product["name"].casefold() == cleaned:
            return (
                f"Product: {product['name']}\\n"
                f"Price: PKR {product['price_pkr']:,}\\n"
                f"Available stock: {product['stock']}"
            )
    return "Product not found."


agent = Agent(
    name="E-commerce Assistant",
    instructions=(
        "Use get_product for price or stock questions. "
        "Never guess missing product information."
    ),
    model = OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[get_product],
)

result = Runner.run_sync(agent, "What is the price and stock of iPhone 17?")
print(result.final_output)