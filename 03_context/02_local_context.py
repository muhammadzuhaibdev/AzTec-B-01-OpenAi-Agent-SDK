import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from dataclasses import dataclass, field
from agents import RunContextWrapper

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


@dataclass
class CartContext:
    customer_name: str
    items: list = field(default_factory=list)

@function_tool
def add_to_cart(wrapper: RunContextWrapper[CartContext], product: str, quantity: int) -> str:
    """Goal: Add an item to this customer's in-memory cart.
    Arguments: product name and positive quantity.
    Returns: Confirmation of the updated cart."""
    
    if quantity <= 0:
        return "Quantity must be greater than zero."
    
    wrapper.context.items.append({"product": product, "quantity": quantity})
    
    return f"Added {quantity} x {product}. Current cart: {wrapper.context.items}"

@function_tool
def show_cart(wrapper: RunContextWrapper[CartContext]) -> str:
    """Goal: Show this customer's current cart.
    Arguments: None.
    Returns: Cart items or an empty-cart message."""
    
    if not wrapper.context.items:
        return f"{wrapper.context.customer_name}'s cart is empty."
    
    return f"Cart for {wrapper.context.customer_name}: {wrapper.context.items}"

agent = Agent[CartContext](
    name="Cart Agent",
    instructions="Use add_to_cart to add items and show_cart to view them. Only confirm changes made by a tool.",
    model= OpenAIChatCompletionsModel(model="gemini-3.5-flash-lite",openai_client=client),
    tools=[add_to_cart, show_cart],
)

cart_context = CartContext(customer_name="Hassan")

while True:
    query = input("Cart request (exit to stop): ")
    if query.strip().lower() == "exit":
        break
    result = Runner.run_sync(agent, query, context=cart_context)
    print(result.final_output)