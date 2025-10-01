import asyncio
import aiohttp
import json
import hashlib
import hmac
import base64
import urllib.parse
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import os
from dataclasses import dataclass
import re

@dataclass
class ProductRecommendation:
    """Structure for affiliate product recommendations"""
    id: str
    name: str
    brand: str
    price: float
    original_price: Optional[float]
    image_url: str
    affiliate_url: str
    description: str
    category: str
    color: str
    rating: Optional[float]
    review_count: int
    availability: str
    affiliate_network: str
    commission_rate: float

class AffiliateMarketplaceService:
    """Service to find and generate affiliate links for fashion items"""
    
    def __init__(self):
        self.amazon_access_key = os.getenv('AMAZON_ACCESS_KEY')
        self.amazon_secret_key = os.getenv('AMAZON_SECRET_KEY') 
        self.amazon_associate_tag = os.getenv('AMAZON_ASSOCIATE_TAG', 'your-tag-20')
        self.amazon_host = 'webservices.amazon.com'
        self.amazon_region = 'us-east-1'
        
        # Other affiliate credentials
        self.shareasale_affiliate_id = os.getenv('SHAREASALE_AFFILIATE_ID')
        self.shareasale_api_token = os.getenv('SHAREASALE_API_TOKEN')
        
        # Fashion API keys
        self.asos_api_key = os.getenv('ASOS_API_KEY')
        self.target_api_key = os.getenv('TARGET_API_KEY')
        
    async def find_complementary_products(self, missing_categories: List[str], 
                                        selected_items: List[Dict],
                                        max_results: int = 12) -> List[Dict]:
        """
        Find affiliate products that complement the selected outfit
        """
        
        # Extract style context from selected items
        style_context = self._analyze_style_context(selected_items)
        
        all_recommendations = []
        
        # For each missing category, generate product recommendations
        for category in missing_categories:
            search_queries = self._generate_search_queries(category, style_context)
            
            for query in search_queries[:2]:  # Limit to top 2 queries per category
                # For MVP, let's use a simple product database approach
                # In production, you'd call real affiliate APIs here
                mock_products = await self._search_mock_affiliate_products(query, category, style_context)
                all_recommendations.extend(mock_products)
        
        # Score and rank recommendations
        scored_recommendations = self._score_and_format_recommendations(
            all_recommendations, selected_items, style_context
        )
        
        return scored_recommendations[:max_results]
    
    def _analyze_style_context(self, selected_items: List[Dict]) -> Dict:
        """Extract style information from selected items"""
        colors = [item.get('color', '').lower() for item in selected_items if item.get('color')]
        categories = [item.get('category', '') for item in selected_items]
        price_points = [item.get('price', 0) for item in selected_items if item.get('price', 0) > 0]
        
        # Extract style tags
        all_tags = []
        for item in selected_items:
            all_tags.extend(item.get('ai_tags', []))
        
        # Determine dominant style
        formal_keywords = ['formal', 'business', 'elegant', 'professional', 'dress']
        casual_keywords = ['casual', 'relaxed', 'comfortable', 'everyday']
        trendy_keywords = ['trendy', 'modern', 'fashion', 'stylish']
        
        formal_score = sum(1 for tag in all_tags for keyword in formal_keywords if keyword in tag.lower())
        casual_score = sum(1 for tag in all_tags for keyword in casual_keywords if keyword in tag.lower())
        trendy_score = sum(1 for tag in all_tags for keyword in trendy_keywords if keyword in tag.lower())
        
        if formal_score >= casual_score and formal_score >= trendy_score:
            dominant_style = 'formal'
        elif trendy_score >= casual_score:
            dominant_style = 'trendy'
        else:
            dominant_style = 'casual'
        
        return {
            'colors': colors,
            'categories': categories,
            'price_range': {
                'min': min(price_points) if price_points else 15,
                'max': max(price_points) if price_points else 80,
                'avg': sum(price_points) / len(price_points) if price_points else 40
            },
            'style': dominant_style,
            'tags': all_tags
        }
    
    def _generate_search_queries(self, category: str, style_context: Dict) -> List[str]:
        """Generate smart search queries based on category and style"""
        base_queries = {
            'shoes': ['shoes', 'sneakers', 'boots'],
            'jacket': ['jacket', 'blazer', 'cardigan'],
            'accessories': ['bag', 'purse', 'scarf', 'hat'],
            'dress': ['dress', 'sundress'],
            'pants': ['pants', 'jeans', 'trousers'],
            'shirt': ['shirt', 'blouse', 'top']
        }
        
        queries = base_queries.get(category, [category])
        style = style_context['style']
        colors = style_context['colors']
        
        enhanced_queries = []
        for base_query in queries:
            enhanced_queries.append(base_query)
            
            # Add style modifiers
            if style == 'formal':
                enhanced_queries.append(f"formal {base_query}")
                enhanced_queries.append(f"business {base_query}")
            elif style == 'trendy':
                enhanced_queries.append(f"trendy {base_query}")
                enhanced_queries.append(f"fashion {base_query}")
            else:
                enhanced_queries.append(f"casual {base_query}")
            
            # Add color variants for dominant colors
            if colors:
                for color in colors[:2]:  # Top 2 colors
                    if color and color != 'multi':
                        enhanced_queries.append(f"{color} {base_query}")
        
        return enhanced_queries[:4]  # Limit to top 4 queries
    
    async def _search_mock_affiliate_products(self, query: str, category: str, style_context: Dict) -> List[Dict]:
        """
        Mock affiliate product search - replace with real API calls in production
        """
        
        # This simulates calling Amazon, ASOS, Target, etc.
        # In production, you'd make real API calls here
        
        mock_products = [
            {
                'id': f'amazon_{query}_{category}_1',
                'name': f'{query.title()} - Classic Style',
                'brand': 'Amazon Brand',
                'price': style_context['price_range']['avg'] * 0.8,
                'image_url': 'https://via.placeholder.com/300x300?text=Fashion+Item',
                'description': f'High-quality {query} perfect for {style_context["style"]} occasions',
                'category': category,
                'rating': 4.2,
                'affiliate_network': 'Amazon Associates',
                'commission_rate': 0.05,
                'affiliate_url': f'https://amazon.com/search?tag={self.amazon_associate_tag}&q={query}'
            },
            {
                'id': f'target_{query}_{category}_1',
                'name': f'{query.title()} - Modern Fit',
                'brand': 'Target Brand',
                'price': style_context['price_range']['avg'] * 1.2,
                'image_url': 'https://via.placeholder.com/300x300?text=Target+Fashion',
                'description': f'Trendy {query} with contemporary design',
                'category': category,
                'rating': 4.0,
                'affiliate_network': 'Target Affiliate',
                'commission_rate': 0.04,
                'affiliate_url': f'https://target.com/search?q={query}&affid={self.shareasale_affiliate_id or "demo"}'
            },
            {
                'id': f'asos_{query}_{category}_1',
                'name': f'{query.title()} - Designer Style',
                'brand': 'ASOS',
                'price': style_context['price_range']['avg'] * 1.5,
                'image_url': 'https://via.placeholder.com/300x300?text=ASOS+Fashion',
                'description': f'Premium {query} from top fashion brands',
                'category': category,
                'rating': 4.5,
                'affiliate_network': 'ASOS Affiliate',
                'commission_rate': 0.07,
                'affiliate_url': f'https://asos.com/search?q={query}'
            }
        ]
        
        return mock_products
    
    def _score_and_format_recommendations(self, recommendations: List[Dict], 
                                        selected_items: List[Dict], 
                                        style_context: Dict) -> List[Dict]:
        """Score and format recommendations for the frontend"""
        
        formatted_recommendations = []
        
        for rec in recommendations:
            # Calculate relevance score
            score = 0
            reasons = []
            
            # Price compatibility (40%)
            avg_price = style_context['price_range']['avg']
            price_diff = abs(rec['price'] - avg_price) / avg_price if avg_price > 0 else 0
            price_score = max(0, 1 - price_diff)
            score += price_score * 0.4
            
            if price_score > 0.7:
                reasons.append("Great value for your budget")
            
            # Rating score (30%)
            rating_score = (rec['rating'] / 5.0) if rec.get('rating') else 0.5
            score += rating_score * 0.3
            
            if rec.get('rating', 0) >= 4.0:
                reasons.append("Highly rated by customers")
            
            # Commission rate bonus (20%)
            commission_score = min(rec['commission_rate'] / 0.08, 1.0)  # Normalize to 8% max
            score += commission_score * 0.2
            
            # Brand reputation (10%)
            brand_scores = {
                'Amazon Brand': 0.8,
                'Target Brand': 0.7,
                'ASOS': 0.9
            }
            brand_score = brand_scores.get(rec.get('brand'), 0.6)
            score += brand_score * 0.1
            
            # Style matching
            if style_context['style'] in rec['description'].lower():
                reasons.append(f"Perfect for {style_context['style']} style")
            
            # Category-specific reasons
            category_reasons = {
                'shoes': "Completes your outfit with perfect footwear",
                'jacket': "Adds the perfect layer to your look",
                'accessories': "The perfect finishing touch",
                'dress': "A stunning piece for any occasion",
                'pants': "Great bottom to complete your outfit",
                'shirt': "Perfect top to complement your style"
            }
            
            if rec['category'] in category_reasons:
                reasons.append(category_reasons[rec['category']])
            
            # Format for frontend
            formatted_rec = {
                "product": {
                    "id": rec['id'],
                    "name": rec['name'],
                    "brand": rec['brand'],
                    "price": rec['price'],
                    "thumbnail_url": rec['image_url'],
                    "tracked_url": self._generate_tracking_url(rec['affiliate_url'], rec['id']),
                    "affiliate_network": rec['affiliate_network'],
                    "commission_rate": rec['commission_rate']
                },
                "recommendation_type": self._determine_recommendation_type(score),
                "reason": "; ".join(reasons[:2]),  # Top 2 reasons
                "confidence_score": min(score, 1.0)
            }
            
            formatted_recommendations.append(formatted_rec)
        
        # Sort by confidence score
        formatted_recommendations.sort(key=lambda x: x['confidence_score'], reverse=True)
        
        return formatted_recommendations
    
    def _determine_recommendation_type(self, score: float) -> str:
        """Determine recommendation type based on score"""
        if score >= 0.8:
            return "essential"
        elif score >= 0.6:
            return "recommended"
        else:
            return "accessory"
    
    def _generate_tracking_url(self, original_url: str, product_id: str) -> str:
        """Generate tracked affiliate URL for analytics"""
        # Add tracking parameters
        separator = '&' if '?' in original_url else '?'
        tracking_params = f"utm_source=styleai&utm_medium=affiliate&utm_campaign=recommendations&product_id={product_id}"
        
        return f"{original_url}{separator}{tracking_params}"
    
    # Real API integration methods (for production)
    
    async def search_amazon_real(self, query: str, category: str) -> List[Dict]:
        """Real Amazon Product Advertising API integration"""
        # Implementation would require:
        # 1. AWS credentials setup
        # 2. Proper request signing
        # 3. API request to Amazon Product Advertising API 5.0
        pass
    
    async def search_shareasale_real(self, query: str, category: str) -> List[Dict]:
        """Real ShareASale API integration"""
        # Implementation would require:
        # 1. ShareASale affiliate account
        # 2. API token
        # 3. Product search API calls
        pass
    
    async def search_asos_real(self, query: str, category: str) -> List[Dict]:
        """Real ASOS API integration"""
        # Implementation would require:
        # 1. ASOS affiliate partnership
        # 2. API access credentials
        # 3. Product search API calls
        pass

    def _create_amazon_headers(self, payload: Dict) -> Dict:
        """Create signed headers for Amazon Product Advertising API"""
        # This is a simplified version - full implementation requires AWS Signature V4
        timestamp = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        
        headers = {
            'Content-Type': 'application/json; charset=utf-8',
            'X-Amz-Target': 'com.amazon.paapi5.v1.ProductAdvertisingAPIv1.SearchItems',
            'X-Amz-Date': timestamp,
            'Authorization': f'AWS4-HMAC-SHA256 Credential={self.amazon_access_key}',
            'Host': self.amazon_host
        }
        
        return headers
    
    def _parse_amazon_results(self, data: Dict) -> List[ProductRecommendation]:
        """Parse Amazon API response into ProductRecommendation objects"""
        recommendations = []
        
        items = data.get('SearchResult', {}).get('Items', [])
        
        for item in items:
            try:
                # Extract item details
                asin = item.get('ASIN', '')
                title = item.get('ItemInfo', {}).get('Title', {}).get('DisplayValue', '')
                
                # Price information
                offers = item.get('Offers', {}).get('Listings', [])
                price = 0
                if offers:
                    price_info = offers[0].get('Price', {})
                    price = float(price_info.get('Amount', 0)) / 100  # Amazon returns price in cents
                
                # Image
                images = item.get('Images', {}).get('Primary', {})
                image_url = images.get('Large', {}).get('URL', '') if images else ''
                
                # Reviews
                reviews = item.get('CustomerReviews', {})
                rating = float(reviews.get('StarRating', {}).get('Value', 0))
                review_count = int(reviews.get('Count', 0))
                
                # Generate affiliate link
                affiliate_url = f"https://www.amazon.com/dp/{asin}?tag={self.amazon_associate_tag}"
                
                recommendation = ProductRecommendation(
                    id=f"amazon_{asin}",
                    name=title,
                    brand="Amazon",
                    price=price,
                    original_price=None,
                    image_url=image_url,
                    affiliate_url=affiliate_url,
                    description=title,
                    category="fashion",
                    color="",
                    rating=rating,
                    review_count=review_count,
                    availability="in_stock",
                    affiliate_network="Amazon Associates",
                    commission_rate=0.05  # 5% average for fashion
                )
                
                recommendations.append(recommendation)
                
            except Exception as e:
                print(f"Error parsing Amazon item: {e}")
                continue
        
        return recommendations
    
    def _score_recommendations(self, recommendations: List[ProductRecommendation], 
                             selected_items: List[Dict], style_context: Dict) -> List[ProductRecommendation]:
        """Score and rank recommendations based on relevance"""
        for rec in recommendations:
            score = 0
            
            # Price compatibility (30%)
            avg_price = style_context['price_range']['avg']
            price_diff = abs(rec.price - avg_price) / avg_price if avg_price > 0 else 0
            price_score = max(0, 1 - price_diff)
            score += price_score * 0.3
            
            # Rating score (25%)
            rating_score = (rec.rating / 5.0) if rec.rating else 0.5
            score += rating_score * 0.25
            
            # Availability (20%)
            availability_score = 1.0 if rec.availability == "in_stock" else 0.3
            score += availability_score * 0.2
            
            # Commission rate (15%)
            commission_score = min(rec.commission_rate / 0.1, 1.0)  # Normalize to 10% max
            score += commission_score * 0.15
            
            # Review count popularity (10%)
            review_score = min(rec.review_count / 1000, 1.0)  # Normalize to 1000 reviews max
            score += review_score * 0.1
            
            # Store score in recommendation
            rec.relevance_score = score
        
        # Sort by score
        recommendations.sort(key=lambda x: getattr(x, 'relevance_score', 0), reverse=True)
        return recommendations
    
    def _deduplicate_products(self, recommendations: List[ProductRecommendation]) -> List[ProductRecommendation]:
        """Remove duplicate products based on name similarity"""
        unique_recs = []
        seen_names = set()
        
        for rec in recommendations:
            # Create a normalized name for comparison
            normalized_name = re.sub(r'[^\w\s]', '', rec.name.lower()).strip()
            normalized_name = ' '.join(normalized_name.split())
            
            # Check for similarity with existing items
            is_duplicate = False
            for seen_name in seen_names:
                similarity = self._calculate_similarity(normalized_name, seen_name)
                if similarity > 0.8:  # 80% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_names.add(normalized_name)
                unique_recs.append(rec)
        
        return unique_recs
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Calculate string similarity using Jaccard similarity"""
        set1 = set(str1.split())
        set2 = set(str2.split())
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0
    
    def _map_to_shareasale_category(self, category: str) -> str:
        """Map our categories to ShareASale categories"""
        mapping = {
            'shoes': 'Shoes',
            'jacket': 'Clothing',
            'accessories': 'Accessories',
            'dress': 'Dresses',
            'pants': 'Pants',
            'shirt': 'Tops'
        }
        return mapping.get(category, 'Fashion')
    
    def _map_to_target_category(self, category: str) -> str:
        """Map our categories to Target categories"""
        mapping = {
            'shoes': '5xtg6',  # Target's shoes category ID
            'jacket': '5xtg5', # Target's clothing category ID
            'accessories': 'c4sr0',
            'dress': '5xtg5',
            'pants': '5xtg5',
            'shirt': '5xtg5'
        }
        return mapping.get(category, '5xtg5')
    
    # Additional parsing methods for other APIs...
    def _parse_shareasale_results(self, data: str, query: str) -> List[ProductRecommendation]:
        """Parse ShareASale XML/CSV response"""
        # Implementation depends on ShareASale's response format
        return []
    
    def _parse_asos_results(self, data: Dict) -> List[ProductRecommendation]:
        """Parse ASOS API response"""
        # Implementation for ASOS specific response format
        return []
    
    def _parse_target_results(self, data: Dict) -> List[ProductRecommendation]:
        """Parse Target API response"""
        # Implementation for Target specific response format
        return [] 