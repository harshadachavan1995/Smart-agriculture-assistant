from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


# ============================================================
# FARMER / USER MODEL
# ============================================================

class Farmer(db.Model):

    __tablename__ = "farmers"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    mobile = db.Column(
        db.String(15),
        nullable=False
    )

    # 🌐 Farmer's preferred language
    language = db.Column(
        db.String(10),
        default="en",
        nullable=False
    )

    # 📍 Farmer location
    location = db.Column(
        db.String(150)
    )

    # 🌾 Farm size in acres
    farm_size = db.Column(
        db.Float
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationships
    crop_recommendations = db.relationship(
        "CropRecommendation",
        backref="farmer",
        lazy=True,
        cascade="all, delete-orphan"
    )

    disease_records = db.relationship(
        "DiseaseRecord",
        backref="farmer",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Farmer {self.name}>"


# ============================================================
# CROP RECOMMENDATION HISTORY
# ============================================================

class CropRecommendation(db.Model):

    __tablename__ = "crop_recommendations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    farmer_id = db.Column(
        db.Integer,
        db.ForeignKey("farmers.id"),
        nullable=False
    )

    # 🌱 Soil information
    soil_type = db.Column(
        db.String(50)
    )

    # 🧪 Soil nutrients
    nitrogen = db.Column(
        db.Float
    )

    phosphorus = db.Column(
        db.Float
    )

    potassium = db.Column(
        db.Float
    )

    ph = db.Column(
        db.Float
    )

    # 🌦️ Environmental information
    temperature = db.Column(
        db.Float
    )

    humidity = db.Column(
        db.Float
    )

    rainfall = db.Column(
        db.Float
    )

    # 🤖 AI result
    recommended_crop = db.Column(
        db.String(100)
    )

    confidence = db.Column(
        db.Float
    )

    # 🌐 Language used for recommendation
    language = db.Column(
        db.String(10),
        default="en"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Crop {self.recommended_crop}>"


# ============================================================
# FERTILIZER MODEL
# ============================================================

class Fertilizer(db.Model):

    __tablename__ = "fertilizers"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    crop_name = db.Column(
        db.String(100),
        nullable=False
    )

    fertilizer_name = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    # 🧪 NPK information
    nitrogen = db.Column(
        db.Float
    )

    phosphorus = db.Column(
        db.Float
    )

    potassium = db.Column(
        db.Float
    )

    # 💧 Recommended quantity
    recommended_quantity = db.Column(
        db.String(100)
    )

    # 🌐 Language
    language = db.Column(
        db.String(10),
        default="en"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Fertilizer {self.fertilizer_name}>"


# ============================================================
# DISEASE DETECTION RECORD
# ============================================================

class DiseaseRecord(db.Model):

    __tablename__ = "disease_records"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    farmer_id = db.Column(
        db.Integer,
        db.ForeignKey("farmers.id"),
        nullable=False
    )

    # 📷 Uploaded image
    image_path = db.Column(
        db.String(255)
    )

    # 🌿 Crop name
    crop_name = db.Column(
        db.String(100)
    )

    # 🦠 AI detected disease
    disease_name = db.Column(
        db.String(100)
    )

    # 🤖 AI confidence
    confidence = db.Column(
        db.Float
    )

    # 💊 Treatment recommendation
    treatment = db.Column(
        db.Text
    )

    # 🧪 Prevention
    prevention = db.Column(
        db.Text
    )

    # 🌐 Language
    language = db.Column(
        db.String(10),
        default="en"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Disease {self.disease_name}>"


# ============================================================
# WEATHER RECORD
# ============================================================

class WeatherRecord(db.Model):

    __tablename__ = "weather_records"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    farmer_id = db.Column(
        db.Integer,
        db.ForeignKey("farmers.id"),
        nullable=True
    )

    location = db.Column(
        db.String(150)
    )

    temperature = db.Column(
        db.Float
    )

    humidity = db.Column(
        db.Float
    )

    rainfall = db.Column(
        db.Float
    )

    wind_speed = db.Column(
        db.Float
    )

    weather_condition = db.Column(
        db.String(100)
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Weather {self.location}>"


# ============================================================
# MARKET PRICE MODEL
# ============================================================

class MarketPrice(db.Model):

    __tablename__ = "market_prices"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    crop_name = db.Column(
        db.String(100),
        nullable=False
    )

    market_name = db.Column(
        db.String(150)
    )

    location = db.Column(
        db.String(150)
    )

    price = db.Column(
        db.Float
    )

    unit = db.Column(
        db.String(30),
        default="quintal"
    )

    price_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<MarketPrice {self.crop_name}>"