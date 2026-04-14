import random
import math

# Crop database with detailed info
CROP_DATA = {
    "Mahindi": {
        "yield_per_ha": (2.5, 6.0),  # tons per hectare
        "cost_per_ha": 350000,        # TZS
        "base_price_kg": 450,
        "water_need": "Medium",
        "growing_days": 120,
        "soil_preference": ["Tifutifu", "Sandy loam"],
        "season": ["Masika", "Vuli"],
        "risk_base": 0.35,
    },
    "Mpunga": {
        "yield_per_ha": (3.0, 7.0),
        "cost_per_ha": 550000,
        "base_price_kg": 800,
        "water_need": "High",
        "growing_days": 150,
        "soil_preference": ["Clay", "Loam"],
        "season": ["Masika"],
        "risk_base": 0.30,
    },
    "Mtama": {
        "yield_per_ha": (1.5, 4.0),
        "cost_per_ha": 200000,
        "base_price_kg": 350,
        "water_need": "Low",
        "growing_days": 90,
        "soil_preference": ["Sandy", "Sandy loam"],
        "season": ["Masika", "Vuli", "Kiangazi"],
        "risk_base": 0.20,
    },
    "Viazi": {
        "yield_per_ha": (10.0, 25.0),
        "cost_per_ha": 800000,
        "base_price_kg": 500,
        "water_need": "Medium",
        "growing_days": 90,
        "soil_preference": ["Sandy loam", "Loam"],
        "season": ["Masika", "Vuli"],
        "risk_base": 0.40,
    },
    "Kahawa": {
        "yield_per_ha": (0.8, 2.5),
        "cost_per_ha": 600000,
        "base_price_kg": 3200,
        "water_need": "Medium",
        "growing_days": 365,
        "soil_preference": ["Loam", "Tifutifu"],
        "season": ["Masika"],
        "risk_base": 0.45,
    },
    "Pamba": {
        "yield_per_ha": (1.0, 2.5),
        "cost_per_ha": 450000,
        "base_price_kg": 700,
        "water_need": "Medium",
        "growing_days": 160,
        "soil_preference": ["Clay loam", "Sandy loam"],
        "season": ["Masika"],
        "risk_base": 0.50,
    },
    "Alizeti": {
        "yield_per_ha": (1.0, 2.5),
        "cost_per_ha": 250000,
        "base_price_kg": 1200,
        "water_need": "Low",
        "growing_days": 100,
        "soil_preference": ["Sandy loam", "Loam"],
        "season": ["Kiangazi", "Masika"],
        "risk_base": 0.25,
    },
    "Mihogo": {
        "yield_per_ha": (8.0, 20.0),
        "cost_per_ha": 180000,
        "base_price_kg": 300,
        "water_need": "Low",
        "growing_days": 270,
        "soil_preference": ["Sandy", "Sandy loam"],
        "season": ["Masika", "Kiangazi"],
        "risk_base": 0.20,
    },
    "Maharagwe": {
        "yield_per_ha": (0.8, 2.0),
        "cost_per_ha": 200000,
        "base_price_kg": 1800,
        "water_need": "Low",
        "growing_days": 75,
        "soil_preference": ["Sandy loam", "Loam"],
        "season": ["Masika", "Vuli"],
        "risk_base": 0.30,
    },
    "Ndizi": {
        "yield_per_ha": (15.0, 35.0),
        "cost_per_ha": 400000,
        "base_price_kg": 400,
        "water_need": "High",
        "growing_days": 365,
        "soil_preference": ["Loam", "Clay loam"],
        "season": ["Masika"],
        "risk_base": 0.35,
    },
}

SOIL_SCORES = {
    "Tifutifu (Loam)": 0.95,
    "Mchanga mzito (Sandy loam)": 0.80,
    "Mfinyanzi (Clay)": 0.70,
    "Mchanga (Sandy)": 0.60,
    "Mawe (Rocky)": 0.40,
}

IRRIGATION_SCORES = {
    "Mvua tu (Rainfed)": 0.65,
    "Umwagiliaji mdogo": 0.80,
    "Umwagiliaji wa kati": 0.90,
    "Umwagiliaji kamili (Full)": 1.0,
}

FERTILIZER_SCORES = {
    "Hakuna mbolea": 0.50,
    "Samadi tu": 0.70,
    "Mbolea ya viwanda": 0.85,
    "Mbolea mseto (organic + inorganic)": 1.0,
}

SEASON_SCORES = {
    "Masika": 0.90,
    "Vuli": 0.80,
    "Kiangazi": 0.65,
}

def calculate_weather_score(region):
    """Simulate weather score based on region"""
    weather_map = {
        "Morogoro": 0.88, "Kilimanjaro": 0.85, "Kagera": 0.90,
        "Iringa": 0.82, "Mbeya": 0.87, "Arusha": 0.80,
        "Dar es Salaam": 0.75, "Pwani": 0.78, "Tanga": 0.82,
        "Dodoma": 0.60, "Singida": 0.58, "Shinyanga": 0.62,
        "Mwanza": 0.75, "Tabora": 0.65, "Kigoma": 0.80,
        "Lindi": 0.70, "Mtwara": 0.72, "Ruvuma": 0.85,
        "Manyara": 0.75, "Mara": 0.78, "Geita": 0.80,
        "Simiyu": 0.60, "Katavi": 0.70, "Rukwa": 0.75, "Njombe": 0.88,
    }
    return weather_map.get(region, 0.70) + random.uniform(-0.05, 0.05)

def predict_crop(crop_name, area_ha, soil_type, irrigation, fertilizer, season, region):
    if crop_name not in CROP_DATA:
        return None
    
    crop = CROP_DATA[crop_name]
    
    # Calculate factor scores
    soil_score = SOIL_SCORES.get(soil_type, 0.70)
    irrigation_score = IRRIGATION_SCORES.get(irrigation, 0.70)
    fertilizer_score = FERTILIZER_SCORES.get(fertilizer, 0.70)
    season_score = SEASON_SCORES.get(season, 0.75)
    weather_score = calculate_weather_score(region)
    
    # Overall productivity factor
    productivity = (
        soil_score * 0.25 +
        irrigation_score * 0.25 +
        fertilizer_score * 0.20 +
        season_score * 0.15 +
        weather_score * 0.15
    )
    
    # Yield calculation
    min_yield, max_yield = crop["yield_per_ha"]
    base_yield = min_yield + (max_yield - min_yield) * productivity
    actual_yield = base_yield * area_ha
    
    # Financial calculations
    price_kg = crop["base_price_kg"] * (1 + random.uniform(-0.1, 0.15))
    revenue = actual_yield * 1000 * price_kg  # convert tons to kg
    cost = crop["cost_per_ha"] * area_ha * (1 + random.uniform(-0.05, 0.10))
    profit = revenue - cost
    roi = (profit / cost * 100) if cost > 0 else 0
    
    # Risk calculation
    risk_base = crop["risk_base"]
    risk_adjustments = 0
    
    if soil_score < 0.65: risk_adjustments += 0.10
    if irrigation_score < 0.70: risk_adjustments += 0.15
    if weather_score < 0.65: risk_adjustments += 0.12
    if fertilizer_score < 0.60: risk_adjustments += 0.08
    if season_score < 0.70: risk_adjustments += 0.10
    
    risk_score = min(risk_base + risk_adjustments, 0.95)
    
    if risk_score < 0.30:
        risk_level = "Chini (Low)"
        risk_color = "🟢"
    elif risk_score < 0.50:
        risk_level = "Wastani (Medium)"
        risk_color = "🟡"
    elif risk_score < 0.70:
        risk_level = "Juu (High)"
        risk_color = "🟠"
    else:
        risk_level = "Hatari Sana (Very High)"
        risk_color = "🔴"
    
    # Generate recommendations
    recommendations = []
    if soil_score < 0.75:
        recommendations.append("Boresha udongo kwa kutumia mboji na samadi")
    if irrigation_score < 0.80:
        recommendations.append("Ongeza mfumo wa umwagiliaji ili kupunguza hatari ya ukame")
    if fertilizer_score < 0.80:
        recommendations.append("Tumia mbolea mseto (organic + inorganic) kwa mavuno bora")
    if weather_score < 0.70:
        recommendations.append("Zingatia hali ya hewa - fikiria mazao yanayostahimili ukame")
    if profit < 0:
        recommendations.append("Zingatia kupunguza gharama au kubadilisha zao")
    
    if not recommendations:
        recommendations.append("Hali nzuri! Endelea na mbinu hizi za kilimo")
    
    return {
        "crop_name": crop_name,
        "area_hectares": area_ha,
        "predicted_yield": round(actual_yield, 2),
        "predicted_revenue": round(revenue, 0),
        "predicted_cost": round(cost, 0),
        "predicted_profit": round(profit, 0),
        "roi_percent": round(roi, 1),
        "risk_level": f"{risk_color} {risk_level}",
        "risk_score": round(risk_score * 100, 1),
        "weather_score": round(weather_score * 100, 1),
        "soil_score": round(soil_score * 100, 1),
        "market_score": round(price_kg / crop["base_price_kg"] * 100, 1),
        "productivity_score": round(productivity * 100, 1),
        "recommendation": " | ".join(recommendations),
        "price_per_kg": round(price_kg, 0),
        "growing_days": crop["growing_days"],
    }

def get_crop_list():
    return list(CROP_DATA.keys())

def compare_crops(area_ha, soil_type, irrigation, fertilizer, season, region):
    results = []
    for crop_name in CROP_DATA:
        result = predict_crop(crop_name, area_ha, soil_type, irrigation, fertilizer, season, region)
        if result:
            results.append(result)
    return sorted(results, key=lambda x: x['predicted_profit'], reverse=True)
