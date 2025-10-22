import pandas as pd
import json
import os
import random
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import uuid

class FashionDataProcessor:
    """Process Kaggle fashion dataset for our wardrobe styling application"""
    
    def __init__(self, data_path: str = "data"):
        self.data_path = Path(data_path)
        self.styles_df = None
        self.processed_items = []
        
    def load_dataset(self):
        """Load the fashion dataset"""
        try:
            # Look for styles.csv or any CSV file in the data directory
            styles_file = None
            
            # Try common filenames
            for filename in ['styles.csv', 'fashion_sample.csv', 'dataset.csv']:
                potential_file = self.data_path / filename
                if potential_file.exists():
                    styles_file = potential_file
                    break
            
            # If not found, look for any CSV file
            if not styles_file:
                csv_files = list(self.data_path.glob("*.csv"))
                if csv_files:
                    styles_file = csv_files[0]
            
            if not styles_file:
                print("❌ No CSV file found in data directory")
                return False
                
            print(f"📊 Loading dataset from: {styles_file}")
            self.styles_df = pd.read_csv(styles_file)
            print(f"✅ Loaded {len(self.styles_df)} items from dataset")
            return True
            
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            return False
    
    def map_categories(self, article_type: str, sub_category: str = "", master_category: str = "") -> str:
        """Map fashion dataset categories to our wardrobe categories"""
        article_type = str(article_type).lower()
        sub_category = str(sub_category).lower()
        master_category = str(master_category).lower()
        
        # Mapping dictionary
        category_map = {
            # Tops
            'tshirts': 'shirt',
            't-shirts': 'shirt', 
            'shirts': 'shirt',
            'casual shirts': 'shirt',
            'formal shirts': 'shirt',
            'tops': 'top',
            'tank tops': 'top',
            'crop tops': 'top',
            'blouses': 'top',
            'sweaters': 'sweater',
            'sweatshirts': 'sweater',
            'hoodies': 'hoodie',
            'jackets': 'jacket',
            'blazers': 'blazer',
            'coats': 'coat',
            'cardigans': 'cardigan',
            
            # Bottoms
            'jeans': 'pants',
            'trousers': 'pants',
            'pants': 'pants',
            'shorts': 'shorts',
            'skirts': 'skirt',
            'leggings': 'leggings',
            'track pants': 'pants',
            
            # Dresses
            'dresses': 'dress',
            'casual dresses': 'dress',
            'formal dresses': 'dress',
            'maxi dresses': 'dress',
            'mini dresses': 'dress',
            
            # Footwear
            'shoes': 'shoes',
            'sneakers': 'sneakers',
            'sandals': 'sandals',
            'boots': 'boots',
            'formal shoes': 'dress_shoes',
            'casual shoes': 'casual_shoes',
            'sports shoes': 'sneakers',
            'flip flops': 'sandals',
            
            # Accessories
            'watches': 'watch',
            'sunglasses': 'sunglasses',
            'bags': 'bag',
            'handbags': 'bag',
            'backpacks': 'backpack',
            'belts': 'belt',
            'caps': 'hat',
            'hats': 'hat',
            'scarves': 'scarf',
            'ties': 'tie',
            'jewellery': 'jewelry',
            'earrings': 'jewelry',
            'necklaces': 'jewelry',
            'bracelets': 'jewelry',
            'rings': 'jewelry'
        }
        
        # Try to match article type first
        if article_type in category_map:
            return category_map[article_type]
        
        # Try sub category
        if sub_category in category_map:
            return category_map[sub_category]
        
        # Try master category
        if master_category in category_map:
            return category_map[master_category]
        
        # Default fallback based on master category
        if 'apparel' in master_category:
            if 'topwear' in sub_category:
                return 'shirt'
            elif 'bottomwear' in sub_category:
                return 'pants'
            else:
                return 'clothing'
        elif 'footwear' in master_category:
            return 'shoes'
        elif 'accessories' in master_category:
            return 'accessory'
        
        return 'other'
    
    def extract_colors(self, row) -> List[str]:
        """Extract colors from the dataset row"""
        colors = []
        
        # Check for color columns in the dataset
        color_columns = ['colour', 'color', 'baseColour', 'dominantColor']
        
        for col in color_columns:
            if col in row and pd.notna(row[col]):
                color_value = str(row[col]).lower()
                # Clean up color names
                if color_value not in ['nan', 'unknown', '']:
                    colors.append(color_value.replace('_', ' ').title())
        
        # If no colors found, assign based on common patterns
        if not colors:
            article_type = str(row.get('articleType', '')).lower()
            if 'black' in article_type:
                colors.append('Black')
            elif 'white' in article_type:
                colors.append('White')
            elif 'blue' in article_type:
                colors.append('Blue')
            else:
                colors.append('Multi')
        
        return colors[:3]  # Limit to 3 colors max
    
    def generate_ai_tags(self, row) -> List[str]:
        """Generate AI-style tags based on article properties"""
        tags = []
        
        article_type = str(row.get('articleType', '')).lower()
        sub_category = str(row.get('subCategory', '')).lower()
        master_category = str(row.get('masterCategory', '')).lower()
        usage = str(row.get('usage', '')).lower() if 'usage' in row else ''
        
        # Style tags based on article type
        if 'formal' in article_type or 'formal' in sub_category:
            tags.extend(['formal', 'professional', 'business'])
        elif 'casual' in article_type or 'casual' in sub_category:
            tags.extend(['casual', 'everyday', 'comfortable'])
        elif 'party' in article_type or 'ethnic' in article_type:
            tags.extend(['party', 'festive', 'special occasion'])
        elif 'sports' in article_type or 'gym' in article_type:
            tags.extend(['athletic', 'sporty', 'active'])
        
        # Usage-based tags
        if 'office' in usage:
            tags.extend(['office', 'work'])
        elif 'party' in usage:
            tags.extend(['party', 'evening'])
        elif 'travel' in usage:
            tags.extend(['travel', 'vacation'])
        
        # Category-based tags
        if 'topwear' in sub_category:
            tags.append('top')
        elif 'bottomwear' in sub_category:
            tags.append('bottom')
        elif 'footwear' in master_category:
            tags.extend(['footwear', 'shoes'])
        
        # Generic style tags
        style_options = ['trendy', 'classic', 'modern', 'stylish', 'versatile', 'comfortable']
        tags.extend(random.sample(style_options, min(2, len(style_options))))
        
        return list(set(tags))[:5]  # Remove duplicates and limit to 5 tags
    
    def determine_seasons(self, row) -> List[str]:
        """Determine suitable seasons for the item"""
        article_type = str(row.get('articleType', '')).lower()
        sub_category = str(row.get('subCategory', '')).lower()
        
        # Season mapping based on clothing type
        if any(word in article_type for word in ['jacket', 'coat', 'sweater', 'hoodie', 'cardigan']):
            return ['fall', 'winter']
        elif any(word in article_type for word in ['shorts', 'tank', 'sleeveless', 'sandals', 'flip']):
            return ['spring', 'summer']
        elif any(word in article_type for word in ['dress', 'shirt', 'jeans', 'pants']):
            return ['spring', 'summer', 'fall']
        else:
            return ['spring', 'summer', 'fall', 'winter']  # All seasons
    
    def determine_occasions(self, row) -> List[str]:
        """Determine suitable occasions for the item"""
        article_type = str(row.get('articleType', '')).lower()
        sub_category = str(row.get('subCategory', '')).lower()
        usage = str(row.get('usage', '')).lower() if 'usage' in row else ''
        
        occasions = []
        
        if 'formal' in article_type or 'formal' in sub_category:
            occasions.extend(['formal', 'business', 'work'])
        elif 'casual' in article_type or 'casual' in sub_category:
            occasions.extend(['casual', 'everyday'])
        elif 'party' in article_type or 'ethnic' in article_type:
            occasions.extend(['party', 'special occasion'])
        elif 'sports' in article_type or 'gym' in article_type:
            occasions.extend(['gym', 'sports', 'athletic'])
        
        # Add based on usage
        if 'office' in usage:
            occasions.append('work')
        elif 'party' in usage:
            occasions.append('party')
        
        # Default occasions if none found
        if not occasions:
            occasions = ['casual', 'everyday']
        
        return list(set(occasions))
    
    def process_dataset(self, limit: int = None) -> List[Dict]:
        """Process the dataset and convert to our format"""
        if self.styles_df is None:
            print("❌ Dataset not loaded. Call load_dataset() first.")
            return []
        
        processed_items = []
        df_to_process = self.styles_df.head(limit) if limit else self.styles_df
        
        print(f"🔄 Processing {len(df_to_process)} items...")
        
        for idx, row in df_to_process.iterrows():
            try:
                # Generate unique ID
                item_id = idx + 1
                
                # Extract basic information
                name = str(row.get('productDisplayName', f'Item {item_id}'))
                article_type = str(row.get('articleType', 'Unknown'))
                brand = str(row.get('brand', 'Unknown'))
                
                # Process data
                category = self.map_categories(
                    article_type, 
                    row.get('subCategory', ''), 
                    row.get('masterCategory', '')
                )
                colors = self.extract_colors(row)
                ai_tags = self.generate_ai_tags(row)
                seasons = self.determine_seasons(row)
                occasions = self.determine_occasions(row)
                
                # Create processed item
                processed_item = {
                    "id": item_id,
                    "name": name[:50],  # Limit name length
                    "category": category,
                    "color": colors[0] if colors else "Unknown",
                    "additional_colors": colors[1:] if len(colors) > 1 else [],
                    "brand": brand,
                    "size": "M",  # Default size since not in dataset
                    "ai_tags": ai_tags,
                    "season": seasons,
                    "occasion": occasions,
                    "created_at": datetime.now().isoformat(),
                    "kaggle_data": {
                        "original_id": str(row.get('id', item_id)),
                        "article_type": article_type,
                        "master_category": str(row.get('masterCategory', '')),
                        "sub_category": str(row.get('subCategory', '')),
                        "usage": str(row.get('usage', '')) if 'usage' in row else '',
                        "year": str(row.get('year', '')) if 'year' in row else ''
                    }
                }
                
                processed_items.append(processed_item)
                
            except Exception as e:
                print(f"⚠️ Error processing item {idx}: {e}")
                continue
        
        self.processed_items = processed_items
        print(f"✅ Successfully processed {len(processed_items)} items")
        return processed_items
    
    def save_processed_data(self, filename: str = "processed_fashion_data.json"):
        """Save processed data to JSON file"""
        if not self.processed_items:
            print("❌ No processed items to save")
            return False
        
        try:
            output_file = self.data_path / filename
            with open(output_file, 'w') as f:
                json.dump(self.processed_items, f, indent=2)
            
            print(f"✅ Processed data saved to: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving processed data: {e}")
            return False
    
    def get_category_stats(self) -> Dict:
        """Get statistics about categories in processed data"""
        if not self.processed_items:
            return {}
        
        from collections import Counter
        
        categories = [item['category'] for item in self.processed_items]
        colors = [item['color'] for item in self.processed_items]
        brands = [item['brand'] for item in self.processed_items]
        
        stats = {
            'total_items': len(self.processed_items),
            'categories': dict(Counter(categories)),
            'top_colors': dict(Counter(colors).most_common(10)),
            'top_brands': dict(Counter(brands).most_common(10)),
            'unique_categories': len(set(categories)),
            'unique_colors': len(set(colors)),
            'unique_brands': len(set(brands))
        }
        
        return stats

def main():
    """Test the data processor"""
    processor = FashionDataProcessor()
    
    if processor.load_dataset():
        items = processor.process_dataset(limit=100)  # Process first 100 items for testing
        processor.save_processed_data()
        
        stats = processor.get_category_stats()
        print("\n📊 PROCESSING STATISTICS")
        print("=" * 50)
        print(f"Total items processed: {stats['total_items']}")
        print(f"Unique categories: {stats['unique_categories']}")
        print(f"Unique colors: {stats['unique_colors']}")
        print(f"Unique brands: {stats['unique_brands']}")
        
        print("\n🏷️ TOP CATEGORIES")
        for cat, count in stats['categories'].items():
            print(f"{cat}: {count}")
        
        print("\n🎨 TOP COLORS") 
        for color, count in stats['top_colors'].items():
            print(f"{color}: {count}")

if __name__ == "__main__":
    main() 