from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY, JSON
from datetime import datetime

Base = declarative_base()

# Association table for outfit items (many-to-many)
outfit_items = Table(
    'outfit_items',
    Base.metadata,
    Column('outfit_id', Integer, ForeignKey('outfits.id'), primary_key=True),
    Column('clothing_item_id', Integer, ForeignKey('clothing_items.id'), primary_key=True)
)

# Association table for user favorites
user_favorites = Table(
    'user_favorites',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('product_id', Integer, ForeignKey('affiliate_products.id'), primary_key=True)
)

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    
    # Style preferences
    style_preferences = Column(JSON)  # Store style profile as JSON
    body_type = Column(String)
    preferred_colors = Column(ARRAY(String))
    size_preferences = Column(JSON)  # Different sizes for different categories
    
    # Profile info
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    clothing_items = relationship("ClothingItem", back_populates="owner")
    outfits = relationship("Outfit", back_populates="owner")
    favorite_products = relationship("AffiliateProduct", secondary=user_favorites, back_populates="favorited_by")

class ClothingItem(Base):
    __tablename__ = "clothing_items"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic info
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # shirt, pants, dress, shoes, etc.
    subcategory = Column(String)  # casual shirt, formal shirt, etc.
    brand = Column(String)
    color = Column(String, nullable=False)
    size = Column(String)
    
    # Image data
    image_url = Column(String, nullable=False)
    image_path = Column(String)  # local storage path
    
    # AI-generated tags and features
    ai_tags = Column(ARRAY(String))  # AI-generated style tags
    fabric_type = Column(String)
    pattern = Column(String)  # solid, striped, floral, etc.
    season = Column(ARRAY(String))  # spring, summer, fall, winter
    occasion = Column(ARRAY(String))  # casual, formal, party, work, etc.
    
    # Style attributes (AI-generated)
    style_vector = Column(JSON)  # For ML-based recommendations
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    owner = relationship("User", back_populates="clothing_items")
    outfits = relationship("Outfit", secondary=outfit_items, back_populates="items")

class Outfit(Base):
    __tablename__ = "outfits"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic info
    name = Column(String, nullable=False)
    description = Column(Text)
    occasion = Column(String)  # casual, formal, date, work, etc.
    season = Column(String)
    
    # Style info
    style_tags = Column(ARRAY(String))
    color_scheme = Column(String)
    
    # Engagement metrics
    times_worn = Column(Integer, default=0)
    rating = Column(Float)  # user rating 1-5
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_favorite = Column(Boolean, default=False)
    
    # Relationships
    owner = relationship("User", back_populates="outfits")
    items = relationship("ClothingItem", secondary=outfit_items, back_populates="outfits")
    recommendations = relationship("OutfitRecommendation", back_populates="outfit")

class AffiliateProduct(Base):
    __tablename__ = "affiliate_products"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Product info
    name = Column(String, nullable=False)
    brand = Column(String, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String)
    description = Column(Text)
    
    # Pricing and availability
    price = Column(Float, nullable=False)
    original_price = Column(Float)  # for showing discounts
    currency = Column(String, default="USD")
    is_available = Column(Boolean, default=True)
    
    # Product attributes
    color = Column(String)
    sizes_available = Column(ARRAY(String))
    material = Column(String)
    pattern = Column(String)
    
    # Images
    image_urls = Column(ARRAY(String))
    thumbnail_url = Column(String)
    
    # Affiliate info
    affiliate_network = Column(String, nullable=False)  # Amazon, ShareASale, etc.
    affiliate_url = Column(String, nullable=False)
    commission_rate = Column(Float)
    
    # AI style attributes
    style_vector = Column(JSON)  # For matching with user items
    ai_tags = Column(ARRAY(String))
    season = Column(ARRAY(String))
    occasion = Column(ARRAY(String))
    
    # Performance metrics
    click_count = Column(Integer, default=0)
    conversion_count = Column(Integer, default=0)
    revenue_generated = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_featured = Column(Boolean, default=False)
    
    # Relationships
    favorited_by = relationship("User", secondary=user_favorites, back_populates="favorite_products")
    recommendations = relationship("OutfitRecommendation", back_populates="suggested_product")

class OutfitRecommendation(Base):
    __tablename__ = "outfit_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    outfit_id = Column(Integer, ForeignKey("outfits.id"))
    suggested_product_id = Column(Integer, ForeignKey("affiliate_products.id"))
    
    # Recommendation details
    recommendation_type = Column(String, nullable=False)  # "complete_outfit", "missing_piece", "upgrade"
    reason = Column(Text)  # Why this was recommended
    confidence_score = Column(Float)  # AI confidence in recommendation
    
    # User interaction
    was_clicked = Column(Boolean, default=False)
    was_purchased = Column(Boolean, default=False)
    user_rating = Column(Integer)  # 1-5 stars
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    outfit = relationship("Outfit", back_populates="recommendations")
    suggested_product = relationship("AffiliateProduct", back_populates="recommendations")

class StyleAnalysis(Base):
    __tablename__ = "style_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    clothing_item_id = Column(Integer, ForeignKey("clothing_items.id"), nullable=False)
    
    # AI analysis results
    detected_category = Column(String)
    detected_colors = Column(ARRAY(String))
    detected_patterns = Column(ARRAY(String))
    style_attributes = Column(JSON)
    
    # Confidence scores
    category_confidence = Column(Float)
    color_confidence = Column(Float)
    pattern_confidence = Column(Float)
    
    # Processing info
    model_version = Column(String)
    processing_time = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow) 