
# SMART AGRICULTURE ASSISTANT
# Complete Flask Backend - app.py
# ============================================================

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
    flash,
)
import os
import sqlite3
import hashlib
import requests
from datetime import datetime
from functools import wraps


# ============================================================
# APP CONFIGURATION
# ============================================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "smart-agriculture-assistant-secret-key-2026",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "smart_agriculture.db")

WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")


# ============================================================
# TRANSLATIONS
# ============================================================

TRANSLATIONS = {
    "English": {
        "welcome": "Welcome to Smart Agriculture",
        "crop_recommendation": "AI Crop Recommendation",
        "weather": "Weather Intelligence",
        "soil": "Soil Intelligence",
        "ai_agriculture": "AI Agriculture",
        "fertilizer": "Fertilizer Recommendation",
        "market": "Market Prices",
        "logout": "Logout",
        "login": "Login",
        "register": "Register",
        "open": "Open",
        "get_recommendation": "Get Recommendation",
        "smart_farming": "Smart Farming",
        "soil_intelligence": "Analyze soil conditions for better farming decisions.",
        "ai_decision": "AI-powered decision support for farmers.",
        "weather_intelligence": "Smart weather intelligence",
        "ai_recommendation": "AI-powered recommendation",
        "dashboard": "Dashboard",
        "profile": "Profile",
        "history": "History",
        "fertilizer_guidance": "Get suitable fertilizer guidance.",
        "market_information": "View agricultural market prices.",
    },
    "Hindi": {
        "welcome": "स्मार्ट कृषि में आपका स्वागत है",
        "crop_recommendation": "AI फसल सिफारिश",
        "weather": "मौसम जानकारी",
        "soil": "मृदा जानकारी",
        "ai_agriculture": "AI कृषि",
        "fertilizer": "उर्वरक सिफारिश",
        "market": "बाजार भाव",
        "logout": "लॉगआउट",
        "login": "लॉगिन",
        "register": "रजिस्टर",
        "open": "खोलें",
        "get_recommendation": "सिफारिश प्राप्त करें",
        "smart_farming": "स्मार्ट खेती",
        "soil_intelligence": "बेहतर कृषि निर्णयों के लिए मिट्टी की स्थिति का विश्लेषण करें।",
        "ai_decision": "किसानों के लिए AI आधारित निर्णय सहायता।",
        "weather_intelligence": "स्मार्ट मौसम जानकारी",
        "ai_recommendation": "AI आधारित सिफारिश",
        "dashboard": "डैशबोर्ड",
        "profile": "प्रोफाइल",
        "history": "इतिहास",
        "fertilizer_guidance": "उपयुक्त उर्वरक मार्गदर्शन प्राप्त करें।",
        "market_information": "कृषि बाजार के भाव देखें।",
    },
    "Marathi": {
        "welcome": "स्मार्ट शेतीमध्ये आपले स्वागत आहे",
        "crop_recommendation": "AI पीक शिफारस",
        "weather": "हवामान माहिती",
        "soil": "मातीची माहिती",
        "ai_agriculture": "AI शेती",
        "fertilizer": "खत शिफारस",
        "market": "बाजार भाव",
        "logout": "लॉगआउट",
        "login": "लॉगिन",
        "register": "नोंदणी",
        "open": "उघडा",
        "get_recommendation": "शिफारस मिळवा",
        "smart_farming": "स्मार्ट शेती",
        "soil_intelligence": "चांगल्या शेती निर्णयांसाठी मातीच्या स्थितीचे विश्लेषण करा.",
        "ai_decision": "शेतकऱ्यांसाठी AI आधारित निर्णय सहाय्य.",
        "weather_intelligence": "स्मार्ट हवामान माहिती",
        "ai_recommendation": "AI आधारित शिफारस",
        "dashboard": "डॅशबोर्ड",
        "profile": "प्रोफाइल",
        "history": "इतिहास",
        "fertilizer_guidance": "योग्य खत मार्गदर्शन मिळवा.",
        "market_information": "कृषी बाजारातील भाव पहा.",
    },
}


class Translation:
    def __init__(self, language="English"):
        self.language = language

    def __call__(self, key):
        return self.get(key)

    def __getitem__(self, key):
        return self.get(key)

    def __getattr__(self, key):
        if key.startswith("_"):
            raise AttributeError(key)
        return self.get(key)

    def get(self, key):
        language_data = TRANSLATIONS.get(
            self.language,
            TRANSLATIONS["English"],
        )
        return language_data.get(
            key,
            TRANSLATIONS["English"].get(key, key),
        )


# Makes t, app_name, current user information available to every template.
@app.context_processor
def inject_template_data():
    language = session.get("language", "English")

    if language not in TRANSLATIONS:
        language = "English"

    return {
        "t": Translation(language),
        "language": language,
        "app_name": "Smart Agriculture Assistant",
        "current_user_name": session.get("user_name", ""),
        "current_user_email": session.get("user_email", ""),
    }


# ============================================================
# DATABASE
# ============================================================

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS soil_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nitrogen REAL,
            phosphorus REAL,
            potassium REAL,
            ph REAL,
            temperature REAL,
            humidity REAL,
            rainfall REAL,
            recommendation TEXT,
            created_at TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            crop TEXT,
            reason TEXT,
            created_at TEXT NOT NULL
        )
        """
    )

    connection.commit()
    connection.close()


# ============================================================
# HELPERS
# ============================================================

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return function(*args, **kwargs)

    return wrapper


class UserView(dict):
    """Template-friendly user object.

    Keeps dictionary-style and dot-style access in Jinja templates,
    while rendering only the user's name instead of <sqlite3.Row object ...>.
    """

    def __str__(self):
        return str(self.get("name", ""))

    def __repr__(self):
        return self.__str__()


def user_view(row):
    return UserView(dict(row)) if row is not None else None


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# ============================================================
# REGISTER
# ============================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
            return render_template("register.html")

        connection = get_db()

        try:
            connection.execute(
                """
                INSERT INTO users
                (name, email, password, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    hash_password(password),
                    datetime.now().isoformat(),
                ),
            )
            connection.commit()

            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")
            return render_template("register.html")

        finally:
            connection.close()

    return render_template("register.html")


# ============================================================
# LOGIN
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter email and password.", "danger")
            return render_template("login.html")

        connection = get_db()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

        connection.close()

        if user and user["password"] == hash_password(password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ============================================================
# LANGUAGE
# ============================================================

@app.route("/set-language/<language>")
def set_language(language):
    if language not in TRANSLATIONS:
        language = "English"

    session["language"] = language

    return redirect(
        request.referrer or url_for("dashboard")
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
@login_required
def dashboard():
    connection = get_db()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],),
    ).fetchone()

    history = connection.execute(
        """
        SELECT *
        FROM recommendations
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 5
        """,
        (session["user_id"],),
    ).fetchall()

    connection.close()

    # Convert sqlite3.Row to a template-friendly object.
    # This prevents <sqlite3.Row object at ...> from appearing in the UI.
    user = user_view(user)
    history = [dict(row) for row in history]

    user_name = user["name"] if user else session.get("user_name", "")

    return render_template(
        "dashboard.html",
        user=user,
        user_name=user_name,
        user_email=user["email"] if user else session.get("user_email", ""),
        app_name="Smart Agriculture Assistant",
        history=history,
    )


# ============================================================
# CROP RECOMMENDATION
# Both URL styles are supported:
# /crop-recommendation
# /crop_recommendation
# ============================================================

@app.route("/crop-recommendation", methods=["GET", "POST"])
@app.route("/crop_recommendation", methods=["GET", "POST"])
@login_required
def crop_recommendation():
    result = None
    reason = None

    if request.method == "POST":
        try:
            nitrogen = float(request.form.get("nitrogen", 0))
            phosphorus = float(request.form.get("phosphorus", 0))
            potassium = float(request.form.get("potassium", 0))
            ph = float(request.form.get("ph", 7))
            temperature = float(request.form.get("temperature", 25))
            humidity = float(request.form.get("humidity", 60))
            rainfall = float(request.form.get("rainfall", 100))

            result, reason = recommend_crop(
                nitrogen,
                phosphorus,
                potassium,
                ph,
                temperature,
                humidity,
                rainfall,
            )

            connection = get_db()

            connection.execute(
                """
                INSERT INTO recommendations
                (user_id, crop, reason, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    result,
                    reason,
                    datetime.now().isoformat(),
                ),
            )

            connection.execute(
                """
                INSERT INTO soil_records
                (
                    user_id,
                    nitrogen,
                    phosphorus,
                    potassium,
                    ph,
                    temperature,
                    humidity,
                    rainfall,
                    recommendation,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    nitrogen,
                    phosphorus,
                    potassium,
                    ph,
                    temperature,
                    humidity,
                    rainfall,
                    result,
                    datetime.now().isoformat(),
                ),
            )

            connection.commit()
            connection.close()

        except ValueError:
            flash("Please enter valid numeric values.", "danger")

    return render_template(
        "crop_recommendation.html",
        result=result,
        reason=reason,
    )


def recommend_crop(
    nitrogen,
    phosphorus,
    potassium,
    ph,
    temperature,
    humidity,
    rainfall,
):
    if (
        rainfall >= 180
        and humidity >= 70
        and 20 <= temperature <= 35
        and 5.0 <= ph <= 7.5
    ):
        return (
            "Rice",
            "High rainfall, suitable humidity and temperature conditions indicate that rice may be suitable.",
        )

    if (
        10 <= temperature <= 25
        and 40 <= rainfall <= 120
        and 6.0 <= ph <= 7.5
    ):
        return (
            "Wheat",
            "The temperature, rainfall and soil pH are compatible with wheat conditions.",
        )

    if (
        nitrogen >= 40
        and phosphorus >= 25
        and potassium >= 20
        and 18 <= temperature <= 32
        and 50 <= rainfall <= 150
    ):
        return (
            "Maize",
            "NPK levels and climate conditions are compatible with maize.",
        )

    if (
        21 <= temperature <= 35
        and 50 <= rainfall <= 150
        and 5.5 <= ph <= 8.0
    ):
        return (
            "Cotton",
            "Warm temperature and moderate rainfall conditions support cotton cultivation.",
        )

    if (
        20 <= temperature <= 35
        and rainfall >= 100
        and humidity >= 60
    ):
        return (
            "Sugarcane",
            "Warm conditions, humidity and sufficient rainfall can support sugarcane.",
        )

    if (
        15 <= temperature <= 30
        and 40 <= rainfall <= 100
        and 6.0 <= ph <= 8.0
    ):
        return (
            "Chickpea",
            "Moderate rainfall and suitable soil pH can support chickpea.",
        )

    return (
        "Maize",
        "Based on the supplied parameters, maize is provided as a general recommendation. Validate the result with local soil conditions and agricultural expertise.",
    )


# ============================================================
# SOIL INTELLIGENCE
# ============================================================

@app.route("/soil-intelligence", methods=["GET", "POST"])
@app.route("/soil_intelligence", methods=["GET", "POST"])
@login_required
def soil_intelligence():
    result = None

    if request.method == "POST":
        try:
            nitrogen = float(request.form.get("nitrogen", 0))
            phosphorus = float(request.form.get("phosphorus", 0))
            potassium = float(request.form.get("potassium", 0))
            ph = float(request.form.get("ph", 7))

            result = analyze_soil(
                nitrogen,
                phosphorus,
                potassium,
                ph,
            )

        except ValueError:
            flash("Please enter valid soil values.", "danger")

    return render_template(
        "soil_intelligence.html",
        result=result,
    )


def analyze_soil(nitrogen, phosphorus, potassium, ph):
    analysis = []

    if nitrogen < 40:
        analysis.append("Nitrogen is relatively low.")
    elif nitrogen > 120:
        analysis.append("Nitrogen is relatively high.")
    else:
        analysis.append("Nitrogen level is in a moderate range.")

    if phosphorus < 20:
        analysis.append("Phosphorus is relatively low.")
    elif phosphorus > 80:
        analysis.append("Phosphorus is relatively high.")
    else:
        analysis.append("Phosphorus level is in a moderate range.")

    if potassium < 20:
        analysis.append("Potassium is relatively low.")
    elif potassium > 100:
        analysis.append("Potassium is relatively high.")
    else:
        analysis.append("Potassium level is in a moderate range.")

    if ph < 5.5:
        analysis.append("Soil is acidic.")
    elif ph > 8.0:
        analysis.append("Soil is alkaline.")
    else:
        analysis.append("Soil pH is in a generally suitable range.")

    return {
        "nitrogen": nitrogen,
        "phosphorus": phosphorus,
        "potassium": potassium,
        "ph": ph,
        "analysis": analysis,
    }


# ============================================================
# FERTILIZER
# ============================================================

@app.route("/fertilizer", methods=["GET", "POST"])
@app.route("/fertilizer-recommendation", methods=["GET", "POST"])
@login_required
def fertilizer():
    recommendation = None

    if request.method == "POST":
        try:
            crop = request.form.get("crop", "").strip().lower()
            nitrogen = float(request.form.get("nitrogen", 0))
            phosphorus = float(request.form.get("phosphorus", 0))
            potassium = float(request.form.get("potassium", 0))

            recommendation = fertilizer_recommendation(
                crop,
                nitrogen,
                phosphorus,
                potassium,
            )

        except ValueError:
            flash("Please enter valid numeric values.", "danger")

    return render_template(
        "fertilizer.html",
        recommendation=recommendation,
    )


def fertilizer_recommendation(
    crop,
    nitrogen,
    phosphorus,
    potassium,
):
    recommendations = []

    if nitrogen < 40:
        recommendations.append(
            "Nitrogen appears low. Consider a nitrogen source after confirming with a soil test."
        )

    if phosphorus < 20:
        recommendations.append(
            "Phosphorus appears low. A phosphorus source may be required depending on crop needs."
        )

    if potassium < 20:
        recommendations.append(
            "Potassium appears low. Consider potassium fertilization based on soil-test results."
        )

    if not recommendations:
        recommendations.append(
            "The supplied NPK values are not obviously low. Avoid unnecessary fertilizer application."
        )

    crop_notes = {
        "rice": "Rice requires balanced nutrient management.",
        "wheat": "Wheat requires appropriate nitrogen and phosphorus management.",
        "maize": "Maize commonly requires balanced NPK management.",
        "cotton": "Cotton nutrient requirements depend on soil and growth stage.",
        "sugarcane": "Sugarcane has substantial nutrient requirements and should be managed using soil testing.",
    }

    return {
        "crop": crop.title(),
        "recommendations": recommendations,
        "crop_note": crop_notes.get(
            crop,
            "Use crop-specific agricultural guidance.",
        ),
    }


# ============================================================
# WEATHER
# ============================================================

@app.route("/weather", methods=["GET", "POST"])
@app.route("/weather-intelligence", methods=["GET", "POST"])
@login_required
def weather():
    weather_data = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()

        if city:
            weather_data = get_weather(city)

    return render_template(
        "weather.html",
        weather=weather_data,
    )


def get_weather(city):
    if not WEATHER_API_KEY:
        return {
            "success": False,
            "message": (
                "Weather API key is not configured. "
                "Set WEATHER_API_KEY to use live weather."
            ),
        }

    try:
        api_url = "https://api.openweathermap.org/data/2.5/weather"

        parameters = {
            "q": city,
            "appid": WEATHER_API_KEY,
            "units": "metric",
        }

        response = requests.get(
            api_url,
            params=parameters,
            timeout=10,
        )

        if response.status_code != 200:
            return {
                "success": False,
                "message": "Unable to retrieve weather information.",
            }

        data = response.json()

        return {
            "success": True,
            "city": data.get("name"),
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
            "updated_at": datetime.now().strftime("%d-%m-%Y %H:%M"),
        }

    except requests.RequestException:
        return {
            "success": False,
            "message": "Weather service is currently unavailable.",
        }


# ============================================================
# MARKET
# ============================================================

@app.route("/market")
@app.route("/market-prices")
@login_required
def market():
    market_data = [
        {"crop": "Wheat", "price": 2500, "unit": "quintal"},
        {"crop": "Rice", "price": 3200, "unit": "quintal"},
        {"crop": "Maize", "price": 2200, "unit": "quintal"},
        {"crop": "Cotton", "price": 7000, "unit": "quintal"},
        {"crop": "Soybean", "price": 4500, "unit": "quintal"},
    ]

    return render_template(
        "market.html",
        market_data=market_data,
        updated_at=datetime.now().strftime("%d-%m-%Y %H:%M"),
    )


# ============================================================
# AI AGRICULTURE
# ============================================================

@app.route("/ai-agriculture", methods=["GET", "POST"])
@app.route("/ai_agriculture", methods=["GET", "POST"])
@login_required
def ai_agriculture():
    response = None

    if request.method == "POST":
        question = request.form.get("question", "").strip()

        if question:
            response = agriculture_ai_response(question)

    return render_template(
        "ai_agriculture.html",
        response=response,
    )


def agriculture_ai_response(question):
    q = question.lower()

    if "crop" in q or "फसल" in q or "पीक" in q:
        return (
            "For crop selection, consider soil NPK, pH, temperature, rainfall, "
            "humidity, season and local conditions. Use the Crop Recommendation module."
        )

    if (
        "fertilizer" in q
        or "खत" in q
        or "उर्वरक" in q
    ):
        return (
            "Fertilizer selection should consider soil-test results, crop type "
            "and crop growth stage. Avoid excessive fertilizer."
        )

    if "weather" in q or "मौसम" in q or "हवामान" in q:
        return (
            "Weather information can support irrigation, spraying and harvesting planning. "
            "Check the Weather Intelligence module."
        )

    if "soil" in q or "मिट्टी" in q or "माती" in q:
        return (
            "Soil Intelligence analyzes nitrogen, phosphorus, potassium and pH values "
            "to provide basic soil information."
        )

    if (
        "market" in q
        or "price" in q
        or "बाजार" in q
        or "भाव" in q
    ):
        return (
            "Market prices can change frequently. Check the source and update time "
            "before making selling decisions."
        )

    return (
        "I can help with crop recommendation, soil analysis, fertilizer guidance, "
        "weather information and agricultural planning. Please ask a specific question."
    )


# ============================================================
# API - CROP RECOMMENDATION
# ============================================================

@app.route("/api/crop-recommendation", methods=["POST"])
@app.route("/api/crop_recommendation", methods=["POST"])
@login_required
def crop_recommendation_api():
    try:
        data = request.get_json(silent=True) or {}

        nitrogen = float(data.get("nitrogen", 0))
        phosphorus = float(data.get("phosphorus", 0))
        potassium = float(data.get("potassium", 0))
        ph = float(data.get("ph", 7))
        temperature = float(data.get("temperature", 25))
        humidity = float(data.get("humidity", 60))
        rainfall = float(data.get("rainfall", 100))

        crop, reason = recommend_crop(
            nitrogen,
            phosphorus,
            potassium,
            ph,
            temperature,
            humidity,
            rainfall,
        )

        return jsonify({
            "success": True,
            "crop": crop,
            "reason": reason,
        })

    except (TypeError, ValueError) as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400


# ============================================================
# API - SOIL
# ============================================================

@app.route("/api/soil-analysis", methods=["POST"])
@app.route("/api/soil_analysis", methods=["POST"])
@login_required
def soil_analysis_api():
    try:
        data = request.get_json(silent=True) or {}

        nitrogen = float(data.get("nitrogen", 0))
        phosphorus = float(data.get("phosphorus", 0))
        potassium = float(data.get("potassium", 0))
        ph = float(data.get("ph", 7))

        result = analyze_soil(
            nitrogen,
            phosphorus,
            potassium,
            ph,
        )

        return jsonify({
            "success": True,
            "result": result,
        })

    except (TypeError, ValueError) as error:
        return jsonify({
            "success": False,
            "error": str(error),
        }), 400


# ============================================================
# API - WEATHER
# ============================================================

@app.route("/api/weather")
@login_required
def weather_api():
    city = request.args.get("city", "Nagpur")
    return jsonify(get_weather(city))


# ============================================================
# PROFILE
# ============================================================

@app.route("/profile")
@login_required
def profile():
    connection = get_db()

    user = connection.execute(
        """
        SELECT id, name, email, created_at
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],),
    ).fetchone()

    connection.close()

    # Convert sqlite3.Row so templates never render the raw Row object.
    user = user_view(user)

    return render_template(
        "profile.html",
        user=user,
    )


# ============================================================
# HISTORY
# ============================================================

@app.route("/history")
@login_required
def history():
    connection = get_db()

    records = connection.execute(
        """
        SELECT *
        FROM recommendations
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (session["user_id"],),
    ).fetchall()

    connection.close()

    # Convert sqlite3.Row objects to normal dictionaries for Jinja.
    records = [dict(row) for row in records]

    return render_template(
        "history.html",
        records=records,
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():
    return jsonify({
        "status": "online",
        "application": "Smart Agriculture Assistant",
        "time": datetime.now().isoformat(),
    })


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def page_not_found(error):
    try:
        return render_template("404.html"), 404
    except Exception:
        return "404 - Page not found", 404


@app.errorhandler(500)
def internal_error(error):
    try:
        return render_template("500.html"), 500
    except Exception:
        return "500 - Internal server error", 500


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":
    init_db()

    print()
    print("=" * 60)
    print("🌱 SMART AGRICULTURE ASSISTANT")
    print("=" * 60)
    print("Database:", DATABASE)
    print("Server: http://127.0.0.1:5000")
    print("=" * 60)
    print()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )
