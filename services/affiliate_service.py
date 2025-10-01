import httpx
from typing import Dict, List, Optional
import json
from datetime import datetime, timedelta
import asyncio
from urllib.parse import urlencode

from .affiliate_marketplace_service import AffiliateMarketplaceService

class AffiliateService:
    def __init__(self):
        self.affiliate_networks = {
            'amazon': {
                'api_endpoint': 'https://webservices.amazon.com/paapi5/searchitems',
                'partner_tag': 'your-partner-tag-20',  # Replace with your Amazon affiliate tag
                'access_key': 'your-access-key',        # Replace with your credentials
                'secret_key': 'your-secret-key'
            },
            'shareasale': {
                'api_endpoint': 'https://api.shareasale.com/w.cfm',
                'affiliate_id': 'your-affiliate-id',    # Replace with your ShareASale ID
                'api_token': 'your-api-token'
            },
            'commission_junction': {
                'api_endpoint': 'https://product-search.api.cj.com/v2/product-search',
                'website_id': 'your-website-id',        # Replace with your CJ website ID
                'api_key': 'your-api-key'
            }
        }
        
        # Cache for product data
        self.product_cache = {}
        self.cache_expiry = timedelta(hours=24)
        
        # Initialize the marketplace service for real affiliate integrations
        self.marketplace = AffiliateMarketplaceService()

    async def search_affiliate_products(self, query: str, category: str, 
                                      price_range: Optional[tuple] = None,
                                      color: Optional[str] = None,
                                      size: Optional[str] = None) -> List[Dict]:
        """
        Search for affiliate products across multiple networks
        """
        all_products = []
        
        # Search across different affiliate networks
        networks_to_search = ['amazon', 'shareasale']  # Start with these
        
        search_tasks = []
        for network in networks_to_search:
            if network == 'amazon':
                task = self._search_amazon_products(query, category, price_range, color, size)
            elif network == 'shareasale':
                task = self._search_shareasale_products(query, category, price_range, color, size)
            
            search_tasks.append(task)
        
        # Execute searches in parallel
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Combine results
        for result in results:
            if isinstance(result, list):
                all_products.extend(result)
        
        # Remove duplicates and sort by relevance
        unique_products = self._deduplicate_products(all_products)
        scored_products = self._score_product_relevance(unique_products, query, category)
        
        return sorted(scored_products, key=lambda x: x['relevance_score'], reverse=True)[:20]

    async def _search_amazon_products(self, query: str, category: str,
                                    price_range: Optional[tuple] = None,
                                    color: Optional[str] = None,
                                    size: Optional[str] = None) -> List[Dict]:
        """
        Search Amazon products using their Product Advertising API
        Note: This is a simplified version. You'll need to implement proper authentication.
        """
        try:
            # For demo purposes, return mock data
            # In production, implement actual Amazon PA API calls
            mock_products = [
                {
                    'id': f'amazon_{query}_{i}',
                    'name': f'{query.title()} - Style {i}',
                    'brand': 'Amazon Brand',
                    'category': category,
                    'price': 25.99 + (i * 5),
                    'original_price': 35.99 + (i * 5),
                    'color': color or 'Black',
                    'sizes_available': ['S', 'M', 'L', 'XL'],
                    'image_urls': [f'https://via.placeholder.com/400x400?text=Product+{i}'],
                    'thumbnail_url': f'https://via.placeholder.com/200x200?text=Product+{i}',
                    'affiliate_network': 'amazon',
                    'affiliate_url': f'https://amazon.com/dp/EXAMPLE{i}?tag=your-tag-20',
                    'commission_rate': 0.04,
                    'description': f'High-quality {query} perfect for any occasion.',
                    'ai_tags': ['casual', 'comfortable', 'versatile'],
                    'season': ['spring', 'summer', 'fall'],
                    'is_available': True
                }
                for i in range(1, 6)
            ]
            
            return mock_products
            
        except Exception as e:
            print(f"Error searching Amazon products: {e}")
            return []

    async def _search_shareasale_products(self, query: str, category: str,
                                        price_range: Optional[tuple] = None,
                                        color: Optional[str] = None,
                                        size: Optional[str] = None) -> List[Dict]:
        """
        Search ShareASale products
        """
        try:
            # Mock data for ShareASale
            mock_products = [
                {
                    'id': f'shareasale_{query}_{i}',
                    'name': f'Premium {query.title()} - Edition {i}',
                    'brand': 'Brand Partner',
                    'category': category,
                    'price': 45.99 + (i * 8),
                    'original_price': 65.99 + (i * 8),
                    'color': color or 'Navy',
                    'sizes_available': ['XS', 'S', 'M', 'L', 'XL', '2XL'],
                    'image_urls': [f'https://via.placeholder.com/400x400?text=ShareASale+{i}'],
                    'thumbnail_url': f'https://via.placeholder.com/200x200?text=ShareASale+{i}',
                    'affiliate_network': 'shareasale',
                    'affiliate_url': f'https://www.shareasale.com/r.cfm?b=123456&u=YOUR_ID&m=12345&urllink=example.com%2Fproduct{i}',
                    'commission_rate': 0.08,
                    'description': f'Premium quality {query} from our trusted partners.',
                    'ai_tags': ['premium', 'stylish', 'durable'],
                    'season': ['fall', 'winter'],
                    'is_available': True
                }
                for i in range(1, 4)
            ]
            
            return mock_products
            
        except Exception as e:
            print(f"Error searching ShareASale products: {e}")
            return []

    def _deduplicate_products(self, products: List[Dict]) -> List[Dict]:
        """
        Remove duplicate products based on name and brand similarity
        """
        unique_products = []
        seen_combinations = set()
        
        for product in products:
            # Create a key based on name and brand for deduplication
            key = f"{product['name'].lower()}_{product['brand'].lower()}"
            
            if key not in seen_combinations:
                seen_combinations.add(key)
                unique_products.append(product)
        
        return unique_products

    def _score_product_relevance(self, products: List[Dict], query: str, category: str) -> List[Dict]:
        """
        Score products based on relevance to the search query
        """
        for product in products:
            score = 0.0
            
            # Category match
            if product['category'].lower() == category.lower():
                score += 0.4
            
            # Name relevance
            query_words = query.lower().split()
            name_words = product['name'].lower().split()
            
            matching_words = sum(1 for word in query_words if word in name_words)
            score += (matching_words / len(query_words)) * 0.3
            
            # Brand reputation (simplified)
            premium_brands = ['nike', 'adidas', 'gucci', 'prada', 'zara', 'h&m']
            if any(brand in product['brand'].lower() for brand in premium_brands):
                score += 0.1
            
            # Price reasonableness
            if 20 <= product['price'] <= 200:
                score += 0.1
            
            # Availability
            if product['is_available']:
                score += 0.1
            
            product['relevance_score'] = min(score, 1.0)
        
        return products

    async def find_complementary_affiliate_products(self, missing_categories: List[str], 
                                                   selected_items: List[Dict]) -> List[Dict]:
        """
        NEW METHOD: Find affiliate products for missing outfit categories
        This is the key monetization feature!
        """
        try:
            # Use the new marketplace service to find complementary products
            recommendations = await self.marketplace.find_complementary_products(
                missing_categories=missing_categories,
                selected_items=selected_items,
                max_results=12
            )
            
            return recommendations
            
        except Exception as e:
            print(f"Error finding complementary affiliate products: {e}")
            return []

    async def get_product_recommendations_for_outfit(self, outfit_items: List[Dict],
                                                   user_preferences: Dict) -> List[Dict]:
        """
        Get product recommendations to complete or enhance an outfit
        """
        recommendations = []
        
        # Analyze the outfit
        categories_present = set(item['category'] for item in outfit_items)
        dominant_colors = [item.get('color', 'black') for item in outfit_items]
        style_tags = []
        for item in outfit_items:
            if 'ai_tags' in item:
                style_tags.extend(item['ai_tags'])
        
        # Define what's missing for a complete outfit
        essential_categories = ['shirt', 'pants', 'shoes']
        accessory_categories = ['jacket', 'belt', 'bag', 'hat', 'watch']
        
        missing_essentials = set(essential_categories) - categories_present
        potential_accessories = set(accessory_categories) - categories_present
        
        # Search for missing essential pieces
        for category in missing_essentials:
            search_query = f"{category} {' '.join(style_tags[:2])}"
            
            products = await self.search_affiliate_products(
                query=search_query,
                category=category,
                color=dominant_colors[0] if dominant_colors else None
            )
            
            for product in products[:3]:  # Top 3 per category
                recommendation = {
                    'product': product,
                    'recommendation_type': 'essential',
                    'reason': f"Complete your outfit with a matching {category}",
                    'confidence_score': 0.85,
                    'priority': 'high'
                }
                recommendations.append(recommendation)
        
        # Search for accessories
        for category in list(potential_accessories)[:2]:  # Limit to 2 accessory types
            search_query = f"{category} {' '.join(style_tags[:2])}"
            
            products = await self.search_affiliate_products(
                query=search_query,
                category=category,
                color=dominant_colors[0] if dominant_colors else None
            )
            
            if products:
                recommendation = {
                    'product': products[0],  # Top product only
                    'recommendation_type': 'accessory',
                    'reason': f"Elevate your style with this {category}",
                    'confidence_score': 0.7,
                    'priority': 'medium'
                }
                recommendations.append(recommendation)
        
        return sorted(recommendations, key=lambda x: (x['confidence_score'], x['priority'] == 'high'), reverse=True)

    async def track_affiliate_click(self, product_id: str, user_id: int) -> bool:
        """
        Track when a user clicks on an affiliate link
        """
        try:
            # In a real app, you'd save this to the database
            click_data = {
                'product_id': product_id,
                'user_id': user_id,
                'clicked_at': datetime.utcnow(),
                'ip_address': 'user_ip',  # Get from request
                'user_agent': 'user_agent'
            }
            
            # Log the click for analytics
            print(f"Affiliate click tracked: {click_data}")
            
            # You might also want to:
            # 1. Update click count in database
            # 2. Send data to analytics service
            # 3. Calculate potential earnings
            
            return True
            
        except Exception as e:
            print(f"Error tracking affiliate click: {e}")
            return False

    def generate_affiliate_url(self, product: Dict, user_id: int) -> str:
        """
        Generate a tracked affiliate URL
        """
        base_url = product['affiliate_url']
        
        # Add tracking parameters
        tracking_params = {
            'utm_source': 'wardrobe_app',
            'utm_medium': 'affiliate',
            'utm_campaign': 'outfit_recommendation',
            'utm_content': product['id'],
            'user_ref': user_id
        }
        
        # For Amazon, you might want to add additional parameters
        if product['affiliate_network'] == 'amazon':
            # Amazon-specific tracking
            pass
        
        # Append tracking parameters
        separator = '&' if '?' in base_url else '?'
        tracked_url = f"{base_url}{separator}{urlencode(tracking_params)}"
        
        return tracked_url

    async def update_product_data(self) -> None:
        """
        Background task to update product data and prices
        """
        try:
            # This would run periodically to:
            # 1. Update product prices
            # 2. Check availability
            # 3. Add new products
            # 4. Remove discontinued products
            
            print("Updating affiliate product data...")
            
            # Example: Update prices for existing products
            # In production, you'd query your database and update prices
            
        except Exception as e:
            print(f"Error updating product data: {e}")

    def calculate_potential_earnings(self, product: Dict, conversion_rate: float = 0.02) -> Dict:
        """
        Calculate potential earnings from a product recommendation
        """
        commission = product['price'] * product['commission_rate']
        expected_earnings = commission * conversion_rate
        
        return {
            'commission_per_sale': commission,
            'expected_monthly_earnings': expected_earnings * 30,  # Assuming daily recommendations
            'commission_rate': product['commission_rate'],
            'product_price': product['price']
        }

# Utility function
def get_affiliate_service() -> AffiliateService:
    return AffiliateService() 