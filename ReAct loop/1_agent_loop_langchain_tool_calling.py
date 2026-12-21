from dotenv import load_dotenv

load_dotenv()

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langsmith import traceable

MAX_ITERATION = 10
MODEL = "qwen3.5:9b"


@tool
def get_product_price(product: str) -> float:
    """Get the price of a product in the catalog"""
    prices = {"laptop": 1299.99, "headphones": 149.95, "keyboard": 89.50}
    return prices.get(product, 0)


@tool
def apply_discount(price: float, discount_tier: str) -> float:
    """Apply a discount tier to a price. Available tiers are bronze, silver and gold"""
    discount_percentages = {"bronze": 10, "silver": 20, "gold": 30}
    return round(price * (1 - discount_percentages.get(discount_tier, 0) / 100), 2)


# --- Agent loop ---
@traceable(name="agent-loop")
def run_agent(query: str):
    tools = [get_product_price, apply_discount]
    tools_dict = {t.name: t for t in tools}

    llm = init_chat_model(f"ollama:{MODEL}", temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    messages = [
        SystemMessage(
            content="You are a helpful shopping assistant. "
                    "You have access to a product catalog tool "
                    "and a discount tool.\n\n"
                    "STRICT RULES — you must follow these exactly:\n"
                    "1. NEVER guess or assume any product price. "
                    "You MUST call get_product_price first to get the real price.\n"
                    "2. Only call apply_discount AFTER you have received "
                    "a price from get_product_price. Pass the exact price "
                    "returned by get_product_price — do NOT pass a made-up number.\n"
                    "3. NEVER calculate discounts yourself using math. "
                    "Always use the apply_discount tool.\n"
                    "4. If the user does not specify a discount tier, "
                    "ask them which tier to use — do NOT assume one."
        ),
        HumanMessage(content=query),
    ]

    for i in range(1, MAX_ITERATION + 1):
        print(f"\n=== Iteration {i} ===")
        response = llm_with_tools.invoke(messages)
        messages.append(response)

     
        if not response.tool_calls:
            return response.content

      
        for call in response.tool_calls:
            print(f"Tool call: {call['name']} {call['args']}")
            result = tools_dict[call["name"]].invoke(call["args"])
            print(f"Tool result: {result}")
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    return "Stopped: reached the maximum number of steps."


if __name__ == "__main__":
    print("hello")

    result = run_agent("What is the price of a laptop with gold discount applied")
    print(f"The Final result is: {result}")