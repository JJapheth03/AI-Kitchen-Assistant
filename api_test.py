import requests
import json

# 1. PASTE YOUR API KEY HERE
API_KEY = "0e0018d6658d4c5f924798a4bff89adb"

# 2. Define the ingredients we want to search for
ingredients = "apple,banana,sugar"

# 3. This is the URL we will send our request to.
#    We include the ingredients and our API key.
url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={ingredients}&number=2&apiKey={API_KEY}"

# 4. Send the request to the Spoonacular server
try:
    response = requests.get(url)
    response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

    # 5. Parse the JSON response and print the results neatly
    recipes = response.json()

    print(f"Found {len(recipes)} recipes with {ingredients}:\n")
    for recipe in recipes:
        print(f"- {recipe['title']}")
        print(f"  Likes: {recipe['likes']}")
        print(f"  Missed Ingredients: {len(recipe['missedIngredients'])}\n")

except requests.exceptions.RequestException as e:
    print(f"Error making API request: {e}")
except json.JSONDecodeError:
    print("Error parsing the response. The API might have sent back something other than JSON.")