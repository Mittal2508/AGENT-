
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
import requests
import os


api_key = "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"



@tool
def search_products(product_name: str) -> str:
    """Search products by name and return product details."""

    print("Product Search Tool Called")

    response = requests.get(
        f"https://dummyjson.com/products/search?q={product_name}",
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    products = data["products"]

    if not products:
        return "No products found."

    result = ""

    for product in products[:5]:
        result += (
            f"\nProduct ID: {product['id']}"
            f"\nTitle: {product['title']}"
            f"\nPrice: ${product['price']}"
            f"\nRating: {product['rating']}"
            f"\n------------------"
        )

    return result



@tool
def add_to_cart(product_id: int, quantity: int) -> str:
    """Add a product with specified quantity to shopping cart."""

    print("Add To Cart Tool Called")

    response = requests.post(
        "https://dummyjson.com/carts/add",
        json={
            "userId": 1,
            "products": [
                {
                    "id": product_id,
                    "quantity": quantity
                }
            ]
        },
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    return (
        f"Product added to cart successfully!"
        f"\nCart ID: {data['id']}"
        f"\nTotal Products: {data['totalProducts']}"
        f"\nTotal Amount: ${data['total']}"
    )




@tool
def view_cart(user_id: int) -> str:
    """View shopping cart details of a user."""

    print("View Cart Tool Called")

    response = requests.get(
        f"https://dummyjson.com/carts/user/{user_id}",
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    if not data["carts"]:
        return "Cart is empty."

    result = ""

    for cart in data["carts"]:
        for product in cart["products"]:
            result += (
                f"\nProduct: {product['title']}"
                f"\nQuantity: {product['quantity']}"
                f"\nPrice: ${product['price']}"
                f"\n------------------"
            )

    return result



llm = ChatOpenAI(
    api_key=api_key,
    model="gpt-4o"
)


tools = [
    search_products,
    add_to_cart,
    view_cart
]

llm_with_tools = llm.bind_tools(tools)




prompt = input("Enter your prompt: ")

messages = [
    HumanMessage(content=prompt)
]

response = llm_with_tools.invoke(messages)

messages.append(response)




tool_map = {
    "search_products": search_products,
    "add_to_cart": add_to_cart,
    "view_cart": view_cart
}

if response.tool_calls:

    for tool_call in response.tool_calls:

        tool_name = tool_call["name"]
        tool_args = tool_call["args"]

        tool_output = tool_map[tool_name].invoke(tool_args)

        messages.append(
            ToolMessage(
                content=tool_output,
                tool_call_id=tool_call["id"]
            )
        )

  
    final_msg = llm_with_tools.invoke(messages)

    print("\nAI Response:")
    print(final_msg.content)

else:

    print(response.content)
