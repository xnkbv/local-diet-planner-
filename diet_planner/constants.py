from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "nepali_foods.csv"

NUMERIC_COLUMNS = [
    "Calories",
    "Protein",
    "Carbs",
    "Fat",
    "Fiber",
    "Iron",
    "Magnesium",
    "Omega3",
    "VitB6",
    "VitC",
    "Zinc",
]

DEFAULT_GROCERIES = [
    "White Rice",
    "Whole Wheat Flour",
    "Beaten Rice (Chiura)",
    "Red Lentils (Masoor)",
    "Chickpeas",
    "Spinach (Palungo)",
    "Mustard Greens (Rayo)",
    "Potato",
    "Tomato",
    "Egg",
    "Chicken (Boneless)",
    "Curd (Dahi)",
    "Whole Milk",
    "Mustard Oil",
    "Ghee",
    "Peanuts",
    "Banana",
    "Guava",
    "Turmeric",
    "Ginger",
    "Walnuts",
]

FOOD_CATEGORIES = {
    "Staple": [
        "White Rice",
        "Brown Rice",
        "Whole Wheat Flour",
        "Maize Flour",
        "Beaten Rice (Chiura)",
        "Millet (Kodo)",
    ],
    "Legume": [
        "Red Lentils (Masoor)",
        "Black-Eye Peas (Bodi)",
        "Chickpeas",
        "Soybean",
    ],
    "Vegetable": [
        "Spinach (Palungo)",
        "Fenugreek Leaves",
        "Mustard Greens (Rayo)",
        "Potato",
        "Tomato",
        "Cauliflower (Cauli)",
        "Pumpkin (Pharsi)",
        "Bitter Gourd (Karela)",
    ],
    "Protein": [
        "Egg",
        "Chicken (Boneless)",
        "Buffalo Meat",
        "Catfish (Mahaseer)",
        "Paneer",
        "Curd (Dahi)",
        "Whole Milk",
    ],
    "Healthy Fat": [
        "Mustard Oil",
        "Ghee",
        "Peanuts",
        "Walnuts",
    ],
    "Fruit": [
        "Banana",
        "Papaya",
        "Guava",
        "Mango",
    ],
    "Spice": [
        "Turmeric",
        "Ginger",
    ],
}

CATEGORY_SUGGESTIONS = {
    "Staple": {
        "White Rice": "Pair with dal and greens for a simple dal-bhat base.",
        "Brown Rice": "Works well for a higher-fiber lunch bowl.",
        "Whole Wheat Flour": "Good for roti in breakfast or dinner.",
        "Beaten Rice (Chiura)": "Easy base for a quick chiura bowl with curd.",
    },
    "Legume": {
        "Red Lentils (Masoor)": "A practical pick for a stress-supporting dal.",
        "Chickpeas": "Use in a light chana tarkari or salad bowl.",
        "Soybean": "Good protein-dense option for curry or bhat sides.",
    },
    "Vegetable": {
        "Spinach (Palungo)": "Useful for sautéed saag or mixed dal.",
        "Mustard Greens (Rayo)": "Great for a simple leafy saag side.",
        "Potato": "Works in alu tarkari with spices and greens.",
        "Tomato": "Adds vitamin C and fits into most curries.",
    },
    "Protein": {
        "Egg": "Easy breakfast option: boiled egg or masala omelette.",
        "Chicken (Boneless)": "Lean protein for grilled or light curry meals.",
        "Paneer": "Good vegetarian protein for curry or stir-fry.",
        "Curd (Dahi)": "Can be used as a cooling side with lunch.",
    },
    "Healthy Fat": {
        "Mustard Oil": "Use lightly for cooking and omega-3 support.",
        "Walnuts": "A simple snack for healthy fats and stress support.",
        "Peanuts": "Easy snack or crunchy topping for meals.",
    },
    "Fruit": {
        "Banana": "Easy breakfast fruit with curd or milk.",
        "Guava": "Strong vitamin C option for snacks.",
        "Papaya": "Light fruit for breakfast or evening snack.",
    },
    "Spice": {
        "Turmeric": "Good for curry bases or warm milk.",
        "Ginger": "Useful in tea, soups, and curry bases.",
    },
}

DEFAULT_PROFILE = {
    "weight_kg": 72,
    "height_cm": 168,
    "age": 30,
    "gender": "male",
    "goal": "maintain",
    "stress_level": "medium",
    "groceries": DEFAULT_GROCERIES,
}

STRESS_BOOSTS = {
    "low": {"Magnesium": 1.5, "VitC": 1.2, "Omega3": 1.2},
    "medium": {"Magnesium": 2.2, "VitC": 1.8, "Omega3": 1.8},
    "high": {"Magnesium": 3.0, "VitC": 2.4, "Omega3": 2.4},
}

WELLNESS_TIPS = {
    "low": [
        "Your stress setting is low, so the plan keeps a lighter focus on magnesium, vitamin C, and omega-3 foods.",
        "Keep meals regular and simple to maintain energy stability.",
    ],
    "medium": [
        "Your plan puts extra weight on magnesium-rich greens, vitamin C foods, and omega-3 sources.",
        "Skipping meals can make stress management harder, so consistent meal timing helps.",
    ],
    "high": [
        "High stress shifts the plan harder toward magnesium, vitamin C, and omega-3 support.",
        "This is still a food-planning tool, not a replacement for medical or mental-health care.",
        "If stress is persistent or severe, professional support matters more than food changes alone.",
    ],
}
