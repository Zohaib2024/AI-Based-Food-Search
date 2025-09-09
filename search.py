import streamlit as st
import requests
import nest_asyncio
import asyncio
from dotenv import load_dotenv
import os
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel
from agents.run import RunConfig

# --- Patch asyncio for Streamlit ---
nest_asyncio.apply()
asyncio.set_event_loop(asyncio.new_event_loop())

# --- Load environment variables ---
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

# --- External client ---
external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# --- Model config ---
Model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)
config = RunConfig(model=Model, model_provider=external_client, tracing_disabled=True)

# ---------- Agents ----------
dish_agent = Agent(
    name="Dish Agent",
    instructions="Extract the dish name the user wants from their prompt. If none, return 'None'.",
    model=Model,
)

cuisine_agent = Agent(
    name="Cuisine Agent",
    instructions="Extract the cuisine type (e.g., Italian, Pakistani, Chinese) from the user's prompt. If none, return 'None'.",
    model=Model,
)

category_agent = Agent(
    name="Category Agent",
    instructions="Extract the category (e.g., Seafood, Dessert, Vegetarian) from the user's prompt. If none, return 'None'.",
    model=Model,
)

disease_agent = Agent(
    name="Disease Agent",
    instructions="Extract any disease or health condition from the user's prompt (e.g., sugar, fever, cholesterol). If none, return 'None'.",
    model=Model,
)

weather_agent = Agent(
    name="Weather Agent",
    instructions="Extract the weather or season mentioned in the user's prompt (e.g., summer, winter, rainy). If none, return 'None'.",
    model=Model,
)

# ---------- MealDB Helpers ----------
def fetch_mealdb(query: str, search_by="dish"):
    try:
        if search_by == "dish":
            url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={query}"
        elif search_by == "cuisine":
            url = f"https://www.themealdb.com/api/json/v1/1/filter.php?a={query}"
        else:  # category
            url = f"https://www.themealdb.com/api/json/v1/1/filter.php?c={query}"

        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            return data.get("meals")
        return None
    except Exception:
        return None

def fetch_meal_details(meal_id: str):
    try:
        url = f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}"
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            return data.get("meals", [])[0]
        return None
    except Exception:
        return None

# ---------- Disease and Weather Mapping ----------
disease_dishes = {
    "sugar": ["Grilled Chicken Salad", "Vegetable Soup", "Quinoa Salad"],
    "fever": ["Chicken Soup", "Fruit Salad", "Oatmeal"],
    "cholesterol": ["Grilled Fish", "Steamed Vegetables", "Brown Rice"]
}

weather_dishes = {
    "summer": ["Cold Noodle Salad", "Fruit Smoothie", "Gazpacho"],
    "winter": ["Hot Chicken Soup", "Baked Casserole", "Roasted Vegetables"],
    "rainy": ["Masala Chai", "Pakoras", "Tomato Soup"]
}

def get_disease_meals(disease_name):
    return disease_dishes.get(disease_name.lower(), [])

def get_weather_meals(weather_name):
    return weather_dishes.get(weather_name.lower(), [])

# ---------- Streamlit UI ----------
st.set_page_config(page_title="AI Food Search", layout="centered")
st.title("AI Food Search")
# st.write("Ask me about any dish, cuisine, category, disease, or season.")

user_input = st.text_input("Type your prompt here for food ")

if user_input:
    # Run all agents
    dish_name = Runner.run_sync(dish_agent, user_input, run_config=config).final_output.strip()
    cuisine_name = Runner.run_sync(cuisine_agent, user_input, run_config=config).final_output.strip()
    category_name = Runner.run_sync(category_agent, user_input, run_config=config).final_output.strip()
    disease_name = Runner.run_sync(disease_agent, user_input, run_config=config).final_output.strip()
    weather_name = Runner.run_sync(weather_agent, user_input, run_config=config).final_output.strip()

    meals = []
    search_type = ""

    # Dish
    if dish_name.lower() != "none":
        fetched = fetch_mealdb(dish_name, search_by="dish")
        if fetched:
            meals.extend(fetched)
            search_type += f"Dish: {dish_name} "

    # Cuisine
    if cuisine_name.lower() != "none":
        fetched = fetch_mealdb(cuisine_name, search_by="cuisine")
        if fetched:
            meals.extend(fetched)
            search_type += f"Cuisine: {cuisine_name} "

    # Category
    if category_name.lower() != "none":
        fetched = fetch_mealdb(category_name, search_by="category")
        if fetched:
            meals.extend(fetched)
            search_type += f"Category: {category_name} "

    # Disease
    if disease_name.lower() != "none":
        for m in get_disease_meals(disease_name):
            fetched = fetch_mealdb(m, search_by="dish")
            if fetched:
                meals.extend(fetched)
        search_type += f"Disease: {disease_name} "

    # Weather
    if weather_name.lower() != "none":
        for m in get_weather_meals(weather_name):
            fetched = fetch_mealdb(m, search_by="dish")
            if fetched:
                meals.extend(fetched)
        search_type += f"Weather: {weather_name} "

    # Fallback: if no agent found, search general
    if not meals:
        fetched = fetch_mealdb(user_input, search_by="dish")
        if fetched:
            meals.extend(fetched)
            search_type += f"General search: {user_input}"

    if meals:
        # st.subheader(f"Results for {search_type.strip()}")

        # Display meals in rows of 3
        for i in range(0, min(len(meals), 12), 3):
            cols = st.columns(3)
            for j, col in enumerate(cols):
                if i + j < len(meals):
                    meal = meals[i + j]
                    detail_data = fetch_meal_details(meal['idMeal'])
                    with col:
                        if detail_data:
                            st.markdown(
                                f"""
                                <div style="border:1px solid #ddd; border-radius:12px; padding:15px; 
                                            margin:10px 0; box-shadow: 0 2px 5px rgba(0,0,0,0.1); 
                                            text-align:left">
                                    <h4 style="text-align:center">{meal['strMeal']}</h4>
                                    <img src="{meal['strMealThumb']}" width="200" style="display:block; margin:auto"/><br/>
                                    <b>Category:</b> {detail_data.get('strCategory', 'N/A')}<br/>
                                    <b>Area:</b> {detail_data.get('strArea', 'N/A')}<br/><br/>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
    else:
        st.error("❌ No meals found. Try another query.")
