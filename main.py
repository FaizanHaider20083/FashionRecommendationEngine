from fastapi import FastAPI, Request, UploadFile, File, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Optional
import os
import shutil
from datetime import datetime
from pydantic import BaseModel

# Import our services
from services.ai_style_service import get_ai_style_service
from services.affiliate_service import get_affiliate_service
from data_loader import initialize_fashion_data, get_fashion_data

app = FastAPI(title="Wardrobe Styling Tool", description="AI-powered wardrobe styling with affiliate recommendations")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount data directory for product images
app.mount("/data", StaticFiles(directory="data"), name="data")

# Templates
templates = Jinja2Templates(directory="templates")

# Create upload directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize fashion data
print("🚀 Initializing fashion data...")
if initialize_fashion_data():
    print("✅ Fashion data loaded successfully!")
else:
    print("❌ Failed to load fashion data - using fallback data")

# Pydantic models for request/response
class ClothingItemCreate(BaseModel):
    name: str
    category: str
    color: str
    brand: Optional[str] = None
    size: Optional[str] = None

class OutfitRequest(BaseModel):
    user_id: int
    occasion: Optional[str] = "casual"
    season: Optional[str] = "all_seasons"

class StylePreferences(BaseModel):
    user_id: int
    style_tags: List[str]
    preferred_colors: List[str]
    body_type: Optional[str] = None

# User wardrobe data - will be populated from real fashion data
USER_WARDROBES = {}

# Routes

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/wardrobe", response_class=HTMLResponse)
async def wardrobe_page(request: Request):
    """Wardrobe management page"""
    return templates.TemplateResponse("wardrobe.html", {"request": request})

@app.get("/outfits", response_class=HTMLResponse)
async def outfits_page(request: Request):
    """Outfit generator page"""
    return templates.TemplateResponse("outfits.html", {"request": request})

@app.get("/stylize", response_class=HTMLResponse)
async def stylize_page(request: Request):
    """Stylize mode page - product recommendations"""
    return templates.TemplateResponse("stylize.html", {"request": request})

# API Endpoints

@app.post("/api/upload-clothing")
async def upload_clothing_item(
    file: UploadFile = File(...),
    name: str = "",
    category: str = "",
    color: str = "",
    brand: str = "",
    size: str = ""
):
    """Upload and analyze a clothing item"""
    try:
        # Save uploaded file
        file_extension = file.filename.split(".")[-1]
        file_path = os.path.join(UPLOAD_DIR, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}")
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Analyze the image with AI
        ai_service = get_ai_style_service()
        analysis_result = await ai_service.analyze_clothing_image(file_path)
        
        # Create clothing item record
        clothing_item = {
            "id": f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "name": name or "Untitled Item",
            "category": category or analysis_result.get('detected_category', 'unknown'),
            "color": color or (analysis_result.get('dominant_colors', ['unknown'])[0]),
            "brand": brand or "Unknown",
            "size": size or "Unknown",
            "image_path": file_path,
            "ai_tags": analysis_result.get('style_attributes', []),
            "season": analysis_result.get('season_suitability', []),
            "occasion": analysis_result.get('occasion_tags', []),
            "analysis_result": analysis_result,
            "created_at": datetime.now().isoformat(),
            "price": 0.0,  # User uploaded items don't have prices
            "uploaded": True  # Mark as user uploaded
        }
        
        # Add to user wardrobe
        user_id = 1  # Default user for now
        if user_id not in USER_WARDROBES:
            USER_WARDROBES[user_id] = []
        USER_WARDROBES[user_id].append(clothing_item)
        
        return JSONResponse({
            "success": True,
            "message": "Clothing item uploaded and analyzed successfully",
            "item": clothing_item
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Error uploading clothing item: {str(e)}"
        }, status_code=500)

@app.get("/api/wardrobe/{user_id}")
async def get_user_wardrobe(user_id: int, page: int = 0, limit: int = 20):
    """Get user's wardrobe items with pagination"""
    # Generate or get cached wardrobe for user (larger set for pagination)
    fashion_data = get_fashion_data()
    if user_id not in USER_WARDROBES or len(USER_WARDROBES.get(user_id, [])) < 400:
        if fashion_data.loaded:
            print(f"🔄 Generating/Regenerating wardrobe for user {user_id}")
            print(f"📊 Total available fashion items: {len(fashion_data.get_all_items())}")
            # Generate a larger personalized wardrobe from real fashion data
            USER_WARDROBES[user_id] = fashion_data.get_random_wardrobe(size=500)  # Larger pool
            print(f"✅ Generated wardrobe with {len(USER_WARDROBES[user_id])} items")
        else:
            print("❌ Fashion data not loaded, using empty wardrobe")
            USER_WARDROBES[user_id] = []
    
    all_items = USER_WARDROBES[user_id]
    print(f"📖 Pagination request: user={user_id}, page={page}, limit={limit}, total_items={len(all_items)}")
    
    # Calculate pagination
    start_index = page * limit
    end_index = start_index + limit
    page_items = all_items[start_index:end_index]
    
    has_more = end_index < len(all_items)
    
    print(f"📄 Returning: start={start_index}, end={end_index}, items_returned={len(page_items)}, has_more={has_more}")
    
    return JSONResponse({
        "success": True,
        "items": page_items,
        "page": page,
        "limit": limit,
        "total_items": len(all_items),
        "has_more": has_more,
        "items_loaded": len(page_items),
        "start_index": start_index,
        "end_index": end_index,
        "debug_info": f"Page {page}: items {start_index}-{end_index-1} of {len(all_items)} total"
    })

@app.post("/api/wardrobe/{user_id}/regenerate")
async def regenerate_user_wardrobe(user_id: int):
    """Force regenerate user's wardrobe"""
    if user_id in USER_WARDROBES:
        del USER_WARDROBES[user_id]
    
    fashion_data = get_fashion_data()
    if fashion_data.loaded:
        print(f"🔄 Force regenerating wardrobe for user {user_id}")
        USER_WARDROBES[user_id] = fashion_data.get_random_wardrobe(size=500)
        print(f"✅ Regenerated wardrobe with {len(USER_WARDROBES[user_id])} items")
        
        return JSONResponse({
            "success": True,
            "message": f"Wardrobe regenerated with {len(USER_WARDROBES[user_id])} items"
        })
    else:
        return JSONResponse({
            "success": False,
            "message": "Fashion data not loaded"
        })

@app.get("/api/fashion-data/stats")
async def get_fashion_data_stats():
    """Get statistics about the loaded fashion data"""
    fashion_data = get_fashion_data()
    if not fashion_data.loaded:
        return JSONResponse({
            "success": False,
            "message": "Fashion data not loaded"
        })
    
    stats = fashion_data.get_stats()
    return JSONResponse({
        "success": True,
        "stats": stats
    })

@app.get("/api/fashion-data/search")
async def search_fashion_data(
    query: str = "",
    category: str = "",
    color: str = "",
    brand: str = "",
    price_min: float = 0,
    price_max: float = 10000,
    limit: int = 20
):
    """Search fashion data with filters"""
    fashion_data = get_fashion_data()
    if not fashion_data.loaded:
        return JSONResponse({
            "success": False,
            "message": "Fashion data not loaded"
        })
    
    # Build filters
    filters = {}
    if category:
        filters['category'] = category
    if color:
        filters['color'] = color
    if brand:
        filters['brand'] = brand
    if price_min > 0:
        filters['price_min'] = price_min
    if price_max < 10000:
        filters['price_max'] = price_max
    
    # Search
    results = fashion_data.search_items(query, filters)
    
    return JSONResponse({
        "success": True,
        "items": results[:limit],
        "total": len(results)
    })

@app.post("/api/generate-outfits")
async def generate_outfits(request: OutfitRequest):
    """Generate outfit recommendations from user's wardrobe"""
    try:
        user_items = USER_WARDROBES.get(request.user_id, [])
        
        if not user_items:
            return JSONResponse({
                "success": False,
                "message": "No items found in wardrobe. Please use the wardrobe page to load some items first."
            })
        
        # Get AI-generated outfit recommendations
        ai_service = get_ai_style_service()
        outfit_recommendations = await ai_service.generate_outfit_recommendations(
            user_items=user_items,
            user_preferences={"occasion": request.occasion, "season": request.season}
        )
        
        return JSONResponse({
            "success": True,
            "outfits": outfit_recommendations,
            "total_outfits": len(outfit_recommendations)
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Error generating outfits: {str(e)}"
        }, status_code=500)

@app.post("/api/stylize-outfit")
async def stylize_outfit(request: dict):
    """Get product recommendations to complete or enhance an outfit"""
    try:
        outfit_items = request.get("outfit_items", [])
        user_id = request.get("user_id", 1)
        
        if not outfit_items:
            return JSONResponse({
                "success": False,
                "message": "No outfit items provided"
            })
        
        print(f"🎨 Getting style recommendations for {len(outfit_items)} items")
        
        # Get fashion data for internal recommendations
        fashion_data = get_fashion_data()
        if fashion_data.loaded:
            # Use our fashion data for smart recommendations
            available_items = fashion_data.get_all_items()
            
            # Create a simple AI-like scoring system
            recommendations = []
            
            # Get categories and colors of selected items
            selected_categories = [item.get('category', '') for item in outfit_items]
            selected_colors = [item.get('color', '') for item in outfit_items]
            selected_ids = [item.get('id', '') for item in outfit_items]
            
            print(f"📋 Selected categories: {selected_categories}")
            print(f"🎨 Selected colors: {selected_colors}")
            
            # Define what's missing from the outfit
            has_top = any(cat in ['tshirt', 'shirt', 'blouse', 'sweater', 'hoodie', 'dress'] for cat in selected_categories)
            has_bottom = any(cat in ['jeans', 'pants', 'shorts', 'skirt', 'dress'] for cat in selected_categories)
            has_shoes = any(cat in ['sneakers', 'dress_shoes', 'boots', 'sandals', 'heels'] for cat in selected_categories)
            
            # Score each available item
            for item in available_items:
                if item.get('id') in selected_ids:
                    continue  # Skip already selected items
                
                score = 0
                reasons = []
                item_category = item.get('category', '')
                item_color = item.get('color', '')
                
                # Category completion scoring
                if not has_shoes and 'shoes' in item_category:
                    score += 0.8
                    reasons.append("Completes your outfit with footwear")
                elif not has_top and item_category in ['tshirt', 'shirt', 'blouse', 'sweater']:
                    score += 0.7
                    reasons.append("Adds a perfect top to your look")
                elif not has_bottom and item_category in ['jeans', 'pants', 'shorts']:
                    score += 0.7
                    reasons.append("Great bottom piece to complete the outfit")
                
                # Color harmony scoring
                neutral_colors = ['black', 'white', 'gray', 'beige', 'navy']
                if item_color.lower() in [c.lower() for c in neutral_colors]:
                    score += 0.4
                    reasons.append("Versatile neutral color that works with everything")
                
                # Same color family bonus
                if item_color in selected_colors:
                    score += 0.3
                    reasons.append("Matches your existing color palette")
                
                # Style consistency (check AI tags)
                selected_tags = []
                for selected_item in outfit_items:
                    selected_tags.extend(selected_item.get('ai_tags', []))
                
                item_tags = item.get('ai_tags', [])
                common_tags = set(selected_tags) & set(item_tags)
                if common_tags:
                    score += 0.3
                    reasons.append("Matches your style preferences")
                
                # Add to recommendations if score is decent
                if score > 0.4:
                    recommendations.append({
                        "product": {
                            "id": item.get('id'),
                            "name": item.get('name'),
                            "brand": item.get('brand', 'H&M'),
                            "price": item.get('price', 0),
                            "thumbnail_url": f"/data/{item.get('image_path', '')}",
                            "category": item_category,
                            "color": item_color,
                            "tracked_url": f"/data/{item.get('image_path', '')}",  # For now, just show image
                            "affiliate_network": "H&M",
                            "commission_rate": 0.05
                        },
                        "recommendation_type": "essential" if score > 0.7 else "accessory" if score > 0.5 else "upgrade",
                        "reason": "; ".join(reasons[:2]),  # Top 2 reasons
                        "confidence_score": min(score, 1.0)
                    })
            
            # Sort by score and limit results
            recommendations.sort(key=lambda x: x['confidence_score'], reverse=True)
            internal_recommendations = recommendations[:8]  # Top 8 internal recommendations
            
            # 🛒 NEW: Add affiliate product recommendations for monetization
            missing_categories = []
            if not has_shoes:
                missing_categories.append('shoes')
            if not has_top:
                missing_categories.append('shirt')
            if not has_bottom:
                missing_categories.append('pants')
            
            affiliate_recommendations = []
            if missing_categories:
                try:
                    affiliate_service = get_affiliate_service()
                    affiliate_recommendations = await affiliate_service.find_complementary_affiliate_products(
                        missing_categories=missing_categories,
                        selected_items=outfit_items
                    )
                    print(f"🛒 Generated {len(affiliate_recommendations)} affiliate recommendations")
                except Exception as e:
                    print(f"❌ Error getting affiliate recommendations: {e}")
            
            # Combine internal H&M recommendations with affiliate products
            all_recommendations = internal_recommendations + affiliate_recommendations
            
            print(f"✨ Generated {len(internal_recommendations)} internal + {len(affiliate_recommendations)} affiliate recommendations")
            
            return JSONResponse({
                "success": True,
                "recommendations": all_recommendations,
                "internal_count": len(internal_recommendations),
                "affiliate_count": len(affiliate_recommendations),
                "total_recommendations": len(all_recommendations)
            })
        
        else:
            # Fallback to affiliate service if fashion data not loaded
            affiliate_service = get_affiliate_service()
            recommendations = await affiliate_service.get_product_recommendations_for_outfit(
                outfit_items=outfit_items,
                user_preferences={}
            )
            
            # Generate tracked affiliate URLs
            for rec in recommendations:
                rec['product']['tracked_url'] = affiliate_service.generate_affiliate_url(
                    rec['product'], user_id
                )
                
                # Calculate potential earnings
                earnings_info = affiliate_service.calculate_potential_earnings(rec['product'])
                rec['earnings_info'] = earnings_info
            
            return JSONResponse({
                "success": True,
                "recommendations": recommendations,
                "total_recommendations": len(recommendations)
            })
        
    except Exception as e:
        print(f"❌ Error getting style recommendations: {e}")
        return JSONResponse({
            "success": False,
            "message": f"Error getting style recommendations: {str(e)}"
        }, status_code=500)

@app.post("/api/search-products")
async def search_products(request: dict):
    """Search for affiliate products"""
    try:
        query = request.get("query", "")
        category = request.get("category", "")
        
        if not query:
            return JSONResponse({
                "success": False,
                "message": "Search query is required"
            })
        
        affiliate_service = get_affiliate_service()
        products = await affiliate_service.search_affiliate_products(
            query=query,
            category=category,
            price_range=request.get("price_range"),
            color=request.get("color"),
            size=request.get("size")
        )
        
        return JSONResponse({
            "success": True,
            "products": products,
            "total_products": len(products)
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Error searching products: {str(e)}"
        }, status_code=500)

@app.post("/api/track-affiliate-click")
async def track_affiliate_click(request: dict):
    """Track affiliate link clicks"""
    try:
        product_id = request.get("product_id")
        user_id = request.get("user_id", 1)
        
        affiliate_service = get_affiliate_service()
        success = await affiliate_service.track_affiliate_click(product_id, user_id)
        
        return JSONResponse({
            "success": success,
            "message": "Click tracked successfully" if success else "Failed to track click"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Error tracking click: {str(e)}"
        }, status_code=500)

@app.get("/api/analytics/dashboard")
async def get_analytics_dashboard():
    """Get analytics data for the dashboard"""
    try:
        # Mock analytics data
        analytics = {
            "total_users": 150,
            "total_wardrobe_items": 1200,
            "total_outfits_generated": 890,
            "affiliate_clicks": 45,
            "affiliate_conversions": 3,
            "revenue_generated": 47.85,
            "top_categories": [
                {"category": "shirts", "count": 45},
                {"category": "pants", "count": 32},
                {"category": "shoes", "count": 28}
            ],
            "recent_activity": [
                {"action": "outfit_generated", "user": "user_123", "timestamp": "2024-01-15T10:30:00"},
                {"action": "item_uploaded", "user": "user_456", "timestamp": "2024-01-15T10:25:00"},
                {"action": "affiliate_click", "product": "Nike Sneakers", "timestamp": "2024-01-15T10:20:00"}
            ]
        }
        
        return JSONResponse({
            "success": True,
            "analytics": analytics
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "message": f"Error getting analytics: {str(e)}"
        }, status_code=500)

# Legacy API endpoint (keeping for backward compatibility)
@app.get("/api/hello")
async def hello_api():
    return {"message": "Hello World from FastAPI!", "status": "success"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 