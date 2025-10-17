import pandas as pd
import json
import os
import random
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from collections import Counter

class HMFashionDataProcessor:
    """Optimized processor for H&M fashion dataset"""
    
    def __init__(self, data_path: str = "data"):
        self.data_path = Path(data_path)
        self.styles_df = None
        self.processed_items = []
        
        # H&M specific category mappings
        self.category_mappings = {
            # Men's categories
            'men_shoes': 'shoes',
            'men_shoes_dressed': 'dress_shoes',
            'men_shoes_slippers': 'slippers',
            'men_shoes_sneakers': 'sneakers',
            'men_tshirtstanks': 'shirt',
            'men_shirtsblouses': 'shirt',
            'men_cardigansjumpers': 'sweater',
            'men_hoodiessweatshirts': 'hoodie',
            'men_jacketscoats': 'jacket',
            'men_trousers': 'pants',
            'men_jeans': 'jeans',
            'men_shorts': 'shorts',
            'men_underwear': 'underwear',
            'men_accessories': 'accessories',
            'men_swimwear': 'swimwear',
            
            # Women's categories  
            'ladies_shoes': 'shoes',
            'ladies_dresses': 'dress',
            'ladies_tops': 'top',
            'ladies_tshirtstanks': 'shirt',
            'ladies_blousestunic': 'blouse',
            'ladies_cardigansjumpers': 'sweater',
            'ladies_hoodiessweatshirts': 'hoodie',
            'ladies_jacketscoats': 'jacket',
            'ladies_trousers': 'pants',
            'ladies_jeans': 'jeans',
            'ladies_shorts': 'shorts',
            'ladies_skirts': 'skirt',
            'ladies_lingerie': 'lingerie',
            'ladies_nightwear': 'sleepwear',
            'ladies_accessories': 'accessories',
            'ladies_swimwear': 'swimwear',
            
            # Kids categories
            'kids_shoes': 'shoes',
            'kids_tops': 'top',
            'kids_bottoms': 'pants',
            'kids_dresses': 'dress',
            'kids_outerwear': 'jacket',
            
            # Beauty
            'beauty_makeup': 'makeup',
            'beauty_nails': 'nail_care',
            'beauty_skincare': 'skincare',
            
            # Home & accessories
            'home': 'home_decor',
            'sport': 'athletic_wear'
        }
        
        # Color hex to name mappings (common H&M colors)
        self.color_hex_mappings = {
            '272628': 'Black',
            'FFFFFF': 'White', 
            'F0F1F0': 'Light Gray',
            'EEEDE1': 'Cream',
            'ECE9E2': 'Light Beige',
            '1A2840': 'Navy Blue',
            'F0EEED': 'Off White',
            '79829D': 'Blue Gray',
            'ECEDEC': 'Light Gray',
            'EEEDE4': 'Beige'
        }
        
    def load_dataset(self):
        """Load the H&M dataset"""
        try:
            hm_file = self.data_path / "handm.csv"
            if not hm_file.exists():
                print("❌ handm.csv not found in data directory")
                return False
                
            print(f"📊 Loading H&M dataset from: {hm_file}")
            self.styles_df = pd.read_csv(hm_file)
            print(f"✅ Loaded {len(self.styles_df)} items from H&M dataset")
            return True
            
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            return False
    
    def extract_category_from_mainCatCode(self, main_cat_code: str) -> str:
        """Extract category from mainCatCode field"""
        if pd.isna(main_cat_code):
            return 'other'
            
        main_cat_code = str(main_cat_code).lower().strip()
        
        # Direct mapping
        if main_cat_code in self.category_mappings:
            return self.category_mappings[main_cat_code]
        
        # Fuzzy matching for partial matches
        for key, value in self.category_mappings.items():
            if key in main_cat_code or main_cat_code in key:
                return value
        
        # Extract from product name if mainCatCode doesn't help
        return 'other'
    
    def extract_category_from_product_name(self, product_name: str) -> str:
        """Extract category from product name as fallback"""
        if pd.isna(product_name):
            return 'other'
            
        product_name = str(product_name).lower()
        
        # Keyword-based category detection
        category_keywords = {
            'dress': ['dress', 'gown'],
            'shirt': ['shirt', 'blouse', 'top', 'tank', 'tee', 't-shirt'],
            'pants': ['trouser', 'pant', 'jean', 'chino'],
            'shoes': ['shoe', 'sneaker', 'boot', 'sandal', 'heel', 'loafer'],
            'jacket': ['jacket', 'coat', 'blazer', 'cardigan'],
            'sweater': ['sweater', 'jumper', 'pullover', 'hoodie', 'sweatshirt'],
            'shorts': ['short'],
            'skirt': ['skirt'],
            'accessories': ['bag', 'watch', 'belt', 'hat', 'cap', 'scarf', 'glove'],
            'makeup': ['makeup', 'lipstick', 'foundation', 'mascara', 'eyeshadow', 'nail polish'],
            'underwear': ['underwear', 'bra', 'brief', 'boxer']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in product_name for keyword in keywords):
                return category
        
        return 'other'
    
    def process_color_information(self, row) -> tuple:
        """Process color information from multiple sources"""
        # Primary color from colorName
        primary_color = "Unknown"
        if 'colorName' in row and pd.notna(row['colorName']):
            primary_color = str(row['colorName']).title()
        
        # Additional colors from hex codes
        additional_colors = []
        if 'colors' in row and pd.notna(row['colors']):
            hex_color = str(row['colors'])
            if hex_color in self.color_hex_mappings:
                mapped_color = self.color_hex_mappings[hex_color]
                if mapped_color != primary_color:
                    additional_colors.append(mapped_color)
        
        # Extract from colorShades
        if 'colorShades' in row and pd.notna(row['colorShades']):
            shades = str(row['colorShades']).split('|')
            for shade in shades:
                shade = shade.strip().title()
                if shade and shade not in [primary_color] + additional_colors:
                    additional_colors.append(shade)
                    if len(additional_colors) >= 3:  # Limit to 3 additional colors
                        break
        
        return primary_color, additional_colors
    
    def generate_smart_tags(self, row) -> List[str]:
        """Generate intelligent style tags based on H&M data"""
        tags = []
        
        product_name = str(row.get('productName', '')).lower()
        main_cat = str(row.get('mainCatCode', '')).lower()
        color_name = str(row.get('colorName', '')).lower()
        materials = str(row.get('materials', '')).lower()
        details = str(row.get('details', '')).lower()
        
        # Style tags based on product name
        style_keywords = {
            'casual': ['casual', 'relaxed', 'loose', 'comfort'],
            'formal': ['formal', 'dress', 'business', 'office'],
            'sporty': ['sport', 'athletic', 'gym', 'active', 'running'],
            'trendy': ['trend', 'fashion', 'modern', 'contemporary'],
            'classic': ['classic', 'traditional', 'timeless', 'basic'],
            'elegant': ['elegant', 'sophisticated', 'chic'],
            'cozy': ['cozy', 'warm', 'soft', 'comfort'],
            'party': ['party', 'evening', 'cocktail', 'celebration'],
            'vintage': ['vintage', 'retro', 'classic'],
            'minimalist': ['minimal', 'simple', 'clean', 'basic']
        }
        
        # Check product name and details for style indicators
        text_to_check = f"{product_name} {details}"
        for style, keywords in style_keywords.items():
            if any(keyword in text_to_check for keyword in keywords):
                tags.append(style)
        
        # Material-based tags
        if 'cotton' in materials:
            tags.append('breathable')
        if 'wool' in materials:
            tags.append('warm')
        if 'polyester' in materials:
            tags.append('durable')
        if 'spandex' in materials or 'elastane' in materials:
            tags.append('stretchy')
        
        # Category-specific tags
        if 'men' in main_cat:
            tags.append('menswear')
        elif 'ladies' in main_cat or 'women' in main_cat:
            tags.append('womenswear')
        elif 'kids' in main_cat:
            tags.append('kidswear')
        
        # Color-based styling
        if 'black' in color_name:
            tags.append('versatile')
        elif 'white' in color_name:
            tags.append('fresh')
        elif 'bright' in color_name or 'neon' in color_name:
            tags.append('bold')
        
        # Remove duplicates and limit
        tags = list(set(tags))
        return tags[:6]  # Limit to 6 tags
    
    def determine_seasons(self, row) -> List[str]:
        """Determine suitable seasons based on product type and materials"""
        product_name = str(row.get('productName', '')).lower()
        materials = str(row.get('materials', '')).lower()
        main_cat = str(row.get('mainCatCode', '')).lower()
        
        # Default to all seasons
        seasons = ['spring', 'summer', 'fall', 'winter']
        
        # Heavy items for cold weather
        if any(word in product_name for word in ['coat', 'jacket', 'sweater', 'hoodie', 'wool']):
            seasons = ['fall', 'winter']
        elif any(word in materials for word in ['wool', 'cashmere', 'fleece']):
            seasons = ['fall', 'winter']
        
        # Light items for warm weather
        elif any(word in product_name for word in ['tank', 'shorts', 'bikini', 'sandal', 'flip']):
            seasons = ['spring', 'summer']
        elif 'swimwear' in main_cat:
            seasons = ['summer']
        
        # Three-season items
        elif any(word in product_name for word in ['shirt', 'blouse', 'jeans', 'pants', 'dress']):
            seasons = ['spring', 'summer', 'fall']
        
        return seasons
    
    def determine_occasions(self, row) -> List[str]:
        """Determine suitable occasions"""
        product_name = str(row.get('productName', '')).lower()
        main_cat = str(row.get('mainCatCode', '')).lower()
        details = str(row.get('details', '')).lower()
        
        occasions = []
        
        # Formal occasions
        if any(word in product_name for word in ['dress', 'suit', 'formal', 'business']):
            occasions.extend(['formal', 'work', 'business'])
        elif 'dress' in main_cat and 'shoes' in main_cat:
            occasions.extend(['formal', 'work'])
        
        # Casual occasions
        if any(word in product_name for word in ['casual', 'loose', 'comfort', 't-shirt', 'jeans']):
            occasions.extend(['casual', 'everyday'])
        
        # Athletic occasions
        if any(word in product_name for word in ['sport', 'athletic', 'gym', 'running', 'sneaker']):
            occasions.extend(['gym', 'sports', 'athletic'])
        
        # Party/evening occasions
        if any(word in product_name for word in ['party', 'evening', 'cocktail', 'elegant']):
            occasions.extend(['party', 'date', 'evening'])
        
        # Work occasions
        if any(word in product_name for word in ['office', 'professional', 'blazer']):
            occasions.extend(['work', 'business'])
        
        # Default if none found
        if not occasions:
            occasions = ['casual', 'everyday']
        
        return list(set(occasions))  # Remove duplicates
    
    def extract_price_info(self, price) -> Dict:
        """Extract and categorize price information"""
        try:
            price_val = float(price)
            
            # Price categories for H&M
            if price_val < 20:
                price_category = '$'
                price_range = 'budget'
            elif price_val < 50:
                price_category = '$$'
                price_range = 'mid-range'
            else:
                price_category = '$$$'
                price_range = 'premium'
            
            return {
                'price': price_val,
                'price_category': price_category,
                'price_range': price_range
            }
        except:
            return {
                'price': 0.0,
                'price_category': '$',
                'price_range': 'unknown'
            }
    
    def process_dataset(self, limit: int = None) -> List[Dict]:
        """Process the H&M dataset with optimized field mapping"""
        if self.styles_df is None:
            print("❌ Dataset not loaded. Call load_dataset() first.")
            return []
        
        processed_items = []
        df_to_process = self.styles_df.head(limit) if limit else self.styles_df
        
        print(f"🔄 Processing {len(df_to_process)} H&M items...")
        
        for idx, row in df_to_process.iterrows():
            try:
                # Basic information extraction
                item_id = idx + 1
                product_id = str(row.get('productId', item_id))
                name = str(row.get('productName', f'H&M Item {item_id}'))
                brand = 'H&M'  # All items are H&M
                
                # Category processing (main improvement)
                category = self.extract_category_from_mainCatCode(row.get('mainCatCode', ''))
                if category == 'other':
                    category = self.extract_category_from_product_name(name)
                
                # Color processing (major improvement)
                primary_color, additional_colors = self.process_color_information(row)
                
                # Advanced attribute extraction
                ai_tags = self.generate_smart_tags(row)
                seasons = self.determine_seasons(row)
                occasions = self.determine_occasions(row)
                price_info = self.extract_price_info(row.get('price', 0))
                
                # Create processed item
                processed_item = {
                    "id": item_id,
                    "product_id": product_id,
                    "name": name[:100],  # Limit length
                    "category": category,
                    "color": primary_color,
                    "additional_colors": additional_colors,
                    "brand": brand,
                    "size": "One Size",  # H&M dataset doesn't have size info
                    "ai_tags": ai_tags,
                    "season": seasons,
                    "occasion": occasions,
                    "price": price_info['price'],
                    "price_range": price_info['price_range'],
                    "url": str(row.get('url', '')),
                    "stock_status": str(row.get('stockState', 'Unknown')),
                    "is_new_arrival": bool(row.get('newArrival', False)),
                    "is_online": bool(row.get('isOnline', True)),
                    "created_at": datetime.now().isoformat(),
                    "data_source": "h&m_kaggle",
                    "original_data": {
                        "main_cat_code": str(row.get('mainCatCode', '')),
                        "details": str(row.get('details', ''))[:500],  # Truncate long details
                        "materials": str(row.get('materials', ''))[:300]  # Truncate long materials
                    }
                }
                
                processed_items.append(processed_item)
                
            except Exception as e:
                print(f"⚠️ Error processing item {idx}: {e}")
                continue
        
        self.processed_items = processed_items
        print(f"✅ Successfully processed {len(processed_items)} items")
        return processed_items
    
    def save_processed_data(self, filename: str = "hm_processed_fashion_data.json"):
        """Save processed data to JSON file"""
        if not self.processed_items:
            print("❌ No processed items to save")
            return False
        
        try:
            output_file = self.data_path / filename
            with open(output_file, 'w') as f:
                json.dump(self.processed_items, f, indent=2)
            
            print(f"✅ Processed H&M data saved to: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving processed data: {e}")
            return False
    
    def get_detailed_stats(self) -> Dict:
        """Get comprehensive statistics about processed data"""
        if not self.processed_items:
            return {}
        
        categories = [item['category'] for item in self.processed_items]
        colors = [item['color'] for item in self.processed_items]
        prices = [item['price'] for item in self.processed_items if item['price'] > 0]
        
        # Tag analysis
        all_tags = []
        for item in self.processed_items:
            all_tags.extend(item['ai_tags'])
        
        # Season analysis
        all_seasons = []
        for item in self.processed_items:
            all_seasons.extend(item['season'])
        
        # Occasion analysis
        all_occasions = []
        for item in self.processed_items:
            all_occasions.extend(item['occasion'])
        
        stats = {
            'total_items': len(self.processed_items),
            'categories': dict(Counter(categories)),
            'top_colors': dict(Counter(colors).most_common(10)),
            'price_stats': {
                'min': min(prices) if prices else 0,
                'max': max(prices) if prices else 0,
                'avg': sum(prices) / len(prices) if prices else 0
            },
            'top_tags': dict(Counter(all_tags).most_common(10)),
            'season_distribution': dict(Counter(all_seasons)),
            'occasion_distribution': dict(Counter(all_occasions)),
            'unique_categories': len(set(categories)),
            'items_with_multiple_colors': len([item for item in self.processed_items if item['additional_colors']]),
            'new_arrivals': len([item for item in self.processed_items if item['is_new_arrival']])
        }
        
        return stats

def main():
    """Test the H&M data processor"""
    processor = HMFashionDataProcessor()
    
    if processor.load_dataset():
        # Process a larger sample to see variety
        items = processor.process_dataset(limit=500)
        processor.save_processed_data()
        
        stats = processor.get_detailed_stats()
        print("\n📊 H&M PROCESSING STATISTICS")
        print("=" * 60)
        print(f"Total items processed: {stats['total_items']}")
        print(f"Unique categories: {stats['unique_categories']}")
        print(f"Items with multiple colors: {stats['items_with_multiple_colors']}")
        print(f"New arrivals: {stats['new_arrivals']}")
        
        print(f"\n💰 PRICE STATISTICS")
        print(f"Price range: ${stats['price_stats']['min']:.2f} - ${stats['price_stats']['max']:.2f}")
        print(f"Average price: ${stats['price_stats']['avg']:.2f}")
        
        print(f"\n🏷️ TOP CATEGORIES")
        for cat, count in stats['categories'].items():
            percentage = (count / stats['total_items']) * 100
            print(f"{cat}: {count} ({percentage:.1f}%)")
        
        print(f"\n🎨 TOP COLORS")
        for color, count in stats['top_colors'].items():
            percentage = (count / stats['total_items']) * 100
            print(f"{color}: {count} ({percentage:.1f}%)")
        
        print(f"\n🏷️ TOP STYLE TAGS")
        for tag, count in stats['top_tags'].items():
            print(f"{tag}: {count}")
        
        print(f"\n🌱 SEASON DISTRIBUTION")
        for season, count in stats['season_distribution'].items():
            print(f"{season}: {count}")
        
        print(f"\n🎯 OCCASION DISTRIBUTION")
        for occasion, count in stats['occasion_distribution'].items():
            print(f"{occasion}: {count}")

if __name__ == "__main__":
    main() 