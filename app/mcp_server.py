# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("NutriHeal MCP Server")


@mcp.tool()
def get_nutritional_profile(surgery_type: str) -> dict:
    """Retrieves recovery-oriented nutrient targets for a specific post-op surgery type.

    Args:
        surgery_type: The name of the surgery (e.g., bypass, appendectomy, gastric, orthopaedic).

    Returns:
        A dict outlining the target nutrients, guidelines, and meal formatting.
    """
    s = surgery_type.lower()
    if "bypass" in s or "cardiac" in s or "heart" in s:
        return {
            "required_nutrients": [
                "Lean Protein",
                "Soluble Fiber",
                "Healthy Omega-3 Fats",
                "Potassium",
            ],
            "guideline": "Low sodium, low saturated fat, low simple carbs. Focus on heart-healthy proteins.",
            "avoid": [
                "Red meat",
                "High-sodium processed soups",
                "High-fat dairy",
                "Added sugars",
            ],
            "texture": "Regular soft, easy to chew",
        }
    elif "appendectomy" in s or "laparoscopic" in s:
        return {
            "required_nutrients": ["High Fiber", "Vitamin C", "Zinc", "Probiotics"],
            "guideline": "Promote tissue repair, reduce constipation risk. Start light, transition to high fiber.",
            "avoid": [
                "Heavy fats",
                "Spicy food",
                "Carbonated beverages",
                "Deep-fried foods",
            ],
            "texture": "Clear liquids transitioning to soft, then regular high-fiber foods",
        }
    elif "gastric" in s or "bariatric" in s or "stomach" in s:
        return {
            "required_nutrients": ["High Protein", "Vitamin B12", "Iron", "Calcium"],
            "guideline": "Extremely small portion sizes. Prioritize proteins first to protect lean mass. No simple sugars.",
            "avoid": [
                "Sugary drinks",
                "Tough meats",
                "Raw vegetables",
                "Carbonated beverages",
                "High-fiber grains",
            ],
            "texture": "Pureed or liquid foods only",
        }
    elif "orthopaedic" in s or "bone" in s or "joint" in s or "knee" in s or "hip" in s:
        return {
            "required_nutrients": [
                "Calcium",
                "Vitamin D",
                "High Protein",
                "Anti-inflammatory Antioxidants",
            ],
            "guideline": "Support bone regeneration and reduce post-op swelling and inflammation.",
            "avoid": [
                "Refined sugars",
                "Excess salt",
                "Alcohol",
                "Processed vegetable oils",
            ],
            "texture": "Regular textures",
        }
    else:
        # Default fallback
        return {
            "required_nutrients": ["High Protein", "Vitamin C", "Zinc", "Fiber"],
            "guideline": "Balanced macronutrients with high-quality protein to support tissue healing and immune response.",
            "avoid": ["Unpasteurized foods", "Excessive sodium", "High-sugar items"],
            "texture": "Soft, easily digestible foods",
        }


@mcp.tool()
def get_allergen_alternatives(food_item: str, allergy: str) -> dict:
    """Suggests safe, highly nutritious recovery substitutes for standard foods that trigger a patient's allergy.

    Args:
        food_item: The food item or category to substitute (e.g., peanut, milk, cheese, wheat, bread, eggs).
        allergy: The patient's allergy (e.g., peanut, dairy, gluten, egg).

    Returns:
        A dict containing recommended substitutes and details on their recovery nutrient profile.
    """
    f = food_item.lower()
    a = allergy.lower()

    if "peanut" in a or "nut" in a:
        if "peanut" in f or "butter" in f:
            return {
                "substitute": "Sunflower seed butter or pumpkin seeds",
                "nutrients": ["Protein", "Healthy Fats", "Magnesium"],
                "reason": "Provides the same creamy texture and healthy fats without triggering nut allergies.",
            }
    if "dairy" in a or "milk" in a or "lactose" in a:
        if "milk" in f or "yogurt" in f or "dairy" in f:
            return {
                "substitute": "Almond milk, coconut milk yogurt, or fortified soy milk",
                "nutrients": ["Calcium", "Protein", "Vitamin D"],
                "reason": "Plant-based alternative that supports bone health and immune function.",
            }
        elif "cheese" in f:
            return {
                "substitute": "Nutritional yeast or cashew-based vegan cheese",
                "nutrients": ["B-Vitamins", "Healthy Fats"],
                "reason": "Provides a savory flavor and B-vitamin boost without dairy.",
            }
    if "gluten" in a or "wheat" in a:
        if "wheat" in f or "bread" in f or "pasta" in f or "grain" in f:
            return {
                "substitute": "Quinoa, brown rice, wild rice, or gluten-free oats",
                "nutrients": ["Complex Carbohydrates", "Fiber", "Iron"],
                "reason": "Maintains energy levels and digestive health without wheat proteins.",
            }
    if "egg" in a:
        if "egg" in f:
            return {
                "substitute": "Tofu scramble or chia seed gel (for baking)",
                "nutrients": ["Plant Protein", "Omega-3", "Iron"],
                "reason": "Offers highly digestible protein or binding capabilities.",
            }

    # Default fallback
    return {
        "substitute": "Organic seeds (pumpkin/chia) or steamed quinoa",
        "nutrients": ["Protein", "Fiber", "Micronutrients"],
        "reason": "Hypoallergenic nutrient-dense recovery food option.",
    }


@mcp.tool()
def get_top_foods_for_nutrients(nutrients: list[str]) -> dict:
    """Lists standard recovery-promoting foods rich in the specified target nutrients.

    Args:
        nutrients: A list of nutrient names (e.g., ["protein", "fiber", "vitamin C"]).

    Returns:
        A dict mapping each nutrient to list of rich food sources across food groups.
    """
    foods_db = {
        "protein": [
            "Chicken breast",
            "Turkey breast",
            "Tofu",
            "Lentils",
            "Eggs",
            "Salmon",
        ],
        "fiber": [
            "Oats",
            "Chia seeds",
            "Broccoli",
            "Apples",
            "Pears",
            "Avocado",
            "Brussels sprouts",
        ],
        "vitamin c": [
            "Oranges",
            "Bell peppers",
            "Strawberries",
            "Kiwi",
            "Broccoli",
            "Papaya",
        ],
        "zinc": ["Beef", "Pumpkin seeds", "Lentils", "Spinach", "Oysters"],
        "calcium": [
            "Spinach",
            "Kale",
            "Almonds",
            "Fortified soy milk",
            "Yogurt",
            "Sardines",
        ],
        "vitamin d": [
            "Salmon",
            "Egg yolks",
            "Fortified orange juice",
            "Fortified cereal",
            "Mushrooms",
        ],
        "potassium": [
            "Bananas",
            "Sweet potatoes",
            "Spinach",
            "Avocado",
            "Coconut water",
        ],
        "omega-3 fats": ["Salmon", "Walnuts", "Chia seeds", "Flaxseeds"],
    }

    result = {}
    for n in nutrients:
        n_clean = n.lower().strip()
        # Direct check
        if n_clean in foods_db:
            result[n] = foods_db[n_clean]
        # Partial match check
        else:
            matched = False
            for k, v in foods_db.items():
                if k in n_clean or n_clean in k:
                    result[n] = v
                    matched = True
                    break
            if not matched:
                result[n] = [
                    "Lean poultry",
                    "Leafy green vegetables",
                    "Whole grains",
                    "Organic seeds",
                ]

    return result


@mcp.tool()
def get_recommended_foods(surgery_type: str, food_category: str) -> dict:
    """Returns recovery-promoting foods filtered by surgery type and food category.

    Args:
        surgery_type: The surgery type (e.g., bypass, gastric, appendectomy, orthopaedic).
        food_category: The food group to query (e.g., fruits, vegetables, meats, nuts, grains).

    Returns:
        A dict with the filtered food list and preparation tips.
    """
    s = surgery_type.lower()
    c = food_category.lower()

    food_groups = {
        "fruits": ["Bananas", "Blueberries", "Papaya", "Apples", "Kiwi", "Oranges"],
        "vegetables": ["Spinach", "Broccoli", "Sweet potatoes", "Kale", "Carrots"],
        "meats": ["Chicken breast", "Turkey breast", "Salmon", "Sardines", "Lean beef"],
        "nuts": ["Almonds", "Walnuts", "Pumpkin seeds", "Chia seeds", "Flaxseeds"],
        "grains": ["Oats", "Quinoa", "Brown rice", "Wild rice", "Whole wheat bread"],
    }

    foods = food_groups.get(c, food_groups["vegetables"])

    # Filter out risky foods per surgery type
    if "gastric" in s or "bariatric" in s:
        foods = [
            f for f in foods if f not in ["Whole wheat bread", "Almonds", "Apples"]
        ]
        tip = "Pureed or very soft preparations only. Tiny portions."
    elif "bypass" in s or "cardiac" in s:
        foods = [f for f in foods if f not in ["Lean beef"]]
        tip = "Steam or bake. Avoid added salt and saturated fats."
    elif "appendectomy" in s:
        tip = (
            "Start with clear liquids, then soft, then regular. Avoid spicy seasoning."
        )
    else:
        tip = "Soft-cooked or steamed preparations recommended for early recovery."

    return {
        "surgery_type": surgery_type,
        "category": food_category,
        "foods": foods,
        "tip": tip,
    }


@mcp.tool()
def get_recovery_timeline(surgery_type: str) -> dict:
    """Returns phase-based dietary guidance across the recovery timeline for a surgery type.

    Args:
        surgery_type: The surgery type (e.g., bypass, gastric, appendectomy, orthopaedic).

    Returns:
        A dict with recovery phases, each containing allowed textures, key nutrients, and duration.
    """
    s = surgery_type.lower()

    if "gastric" in s or "bariatric" in s:
        return {
            "phases": [
                {
                    "phase": "Phase 1 (Days 1-2)",
                    "texture": "Clear liquids only",
                    "focus": "Hydration",
                    "duration": "2 days",
                },
                {
                    "phase": "Phase 2 (Days 3-14)",
                    "texture": "Full liquids (protein shakes)",
                    "focus": "Protein intake",
                    "duration": "12 days",
                },
                {
                    "phase": "Phase 3 (Weeks 3-4)",
                    "texture": "Pureed foods",
                    "focus": "Protein + vitamins",
                    "duration": "2 weeks",
                },
                {
                    "phase": "Phase 4 (Weeks 5-8)",
                    "texture": "Soft solid foods",
                    "focus": "Balanced nutrition",
                    "duration": "4 weeks",
                },
            ],
            "total_recovery_diet_weeks": 8,
        }
    elif "bypass" in s or "cardiac" in s:
        return {
            "phases": [
                {
                    "phase": "Phase 1 (Days 1-3)",
                    "texture": "Clear liquids, low sodium",
                    "focus": "Hydration + electrolytes",
                    "duration": "3 days",
                },
                {
                    "phase": "Phase 2 (Days 4-7)",
                    "texture": "Soft heart-healthy foods",
                    "focus": "Lean protein + omega-3",
                    "duration": "4 days",
                },
                {
                    "phase": "Phase 3 (Weeks 2-6)",
                    "texture": "Regular diet, cardiac guidelines",
                    "focus": "Low sodium, high fiber",
                    "duration": "5 weeks",
                },
            ],
            "total_recovery_diet_weeks": 6,
        }
    elif "appendectomy" in s or "laparoscopic" in s:
        return {
            "phases": [
                {
                    "phase": "Phase 1 (Day 1)",
                    "texture": "Clear liquids",
                    "focus": "Hydration",
                    "duration": "1 day",
                },
                {
                    "phase": "Phase 2 (Days 2-3)",
                    "texture": "Soft bland foods",
                    "focus": "Gentle digestion",
                    "duration": "2 days",
                },
                {
                    "phase": "Phase 3 (Days 4-14)",
                    "texture": "High-fiber regular foods",
                    "focus": "Fiber + vitamin C + zinc",
                    "duration": "11 days",
                },
            ],
            "total_recovery_diet_weeks": 2,
        }
    else:
        return {
            "phases": [
                {
                    "phase": "Phase 1 (Days 1-2)",
                    "texture": "Liquids and soft foods",
                    "focus": "Hydration + protein",
                    "duration": "2 days",
                },
                {
                    "phase": "Phase 2 (Days 3-7)",
                    "texture": "Soft whole foods",
                    "focus": "Tissue repair nutrients",
                    "duration": "5 days",
                },
                {
                    "phase": "Phase 3 (Weeks 2-4)",
                    "texture": "Regular balanced diet",
                    "focus": "Full recovery nutrition",
                    "duration": "3 weeks",
                },
            ],
            "total_recovery_diet_weeks": 4,
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")
