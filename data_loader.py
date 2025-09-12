import json
import os
from pathlib import Path
from typing import List, Dict, Optional
import random

class FashionDataLoader:
    """Load and manage processed fashion data for the application"""
    
    def __init__(self, data_path: str = "data"):
        self.data_path = Path(data_path)
        self.fashion_items = []
        self.items_by_category = {}
        self.items_by_color = {}
        self.items_by_brand = {}
        self.loaded = False
        
    def load_processed_data(self):
        """Load processed fashion data from JSON files"""
        try:
            # Try to load new H&M articles data first
            hm_articles_file = self.data_path / "hm_fashion_articles.json"
            
            if hm_articles_file.exists():
                print(f"📥 Loading H&M articles data from: {hm_articles_file}")
                with open(hm_articles_file, 'r') as f:
                    self.fashion_items = json.load(f)
                print(f"✅ Loaded {len(self.fashion_items)} H&M fashion articles with images")
            else:
                # Fallback to other processed data
                other_files = [
                    "hm_processed_fashion_data.json",
                    "processed_fashion_data.json", 
                    "fashion_sample.json"
                ]
                
                for filename in other_files:
                    file_path = self.data_path / filename
                    if file_path.exists():
                        print(f"📥 Loading fashion data from: {file_path}")
                        with open(file_path, 'r') as f:
                            self.fashion_items = json.load(f)
                        print(f"✅ Loaded {len(self.fashion_items)} fashion items")
                        break
                else:
                    print("❌ No processed fashion data found")
                    return False
            
            # Index the data for fast lookups
            self._index_data()
            self.loaded = True
            return True
            
        except Exception as e:
            print(f"❌ Error loading fashion data: {e}")
            return False
    
    def _index_data(self):
        """Create indexes for fast data retrieval"""
        self.items_by_category = {}
        self.items_by_color = {}
        self.items_by_brand = {}
        
        for item in self.fashion_items:
            # Index by category
            category = item.get('category', 'other')
            if category not in self.items_by_category:
                self.items_by_category[category] = []
            self.items_by_category[category].append(item)
            
            # Index by color
            color = item.get('color', 'Unknown')
            if color not in self.items_by_color:
                self.items_by_color[color] = []
            self.items_by_color[color].append(item)
            
            # Index by brand
            brand = item.get('brand', 'Unknown')
            if brand not in self.items_by_brand:
                self.items_by_brand[brand] = []
            self.items_by_brand[brand].append(item)
    
    def get_all_items(self) -> List[Dict]:
        """Get all fashion items"""
        return self.fashion_items
    
    def get_items_by_category(self, category: str) -> List[Dict]:
        """Get items by category"""
        return self.items_by_category.get(category, [])
    
    def get_items_by_color(self, color: str) -> List[Dict]:
        """Get items by color"""
        return self.items_by_color.get(color, [])
    
    def get_items_by_brand(self, brand: str) -> List[Dict]:
        """Get items by brand"""
        return self.items_by_brand.get(brand, [])
    
    def get_random_wardrobe(self, size: int = 50) -> List[Dict]:
        """Get a random selection of items for user's wardrobe"""
        if not self.fashion_items:
            return []
        
        # For larger sizes, just return a shuffled selection
        if size >= len(self.fashion_items):
            shuffled_items = self.fashion_items.copy()
            random.shuffle(shuffled_items)
            return shuffled_items
        
        # Ensure we get a good mix of categories
        wardrobe_items = []
        categories = list(self.items_by_category.keys())
        
        # Calculate items per category, with a minimum per category
        min_items_per_category = max(1, size // (len(categories) * 3))  # Ensure variety
        items_per_category = max(min_items_per_category, size // len(categories))
        
        for category in categories:
            category_items = self.items_by_category[category]
            if category_items:
                selected_count = min(items_per_category, len(category_items), size - len(wardrobe_items))
                selected = random.sample(category_items, selected_count)
                wardrobe_items.extend(selected)
                
                if len(wardrobe_items) >= size:
                    break
        
        # Fill remaining slots randomly from all items
        while len(wardrobe_items) < size and len(wardrobe_items) < len(self.fashion_items):
            remaining_items = [item for item in self.fashion_items if item not in wardrobe_items]
            if remaining_items:
                wardrobe_items.append(random.choice(remaining_items))
            else:
                break
        
        # Shuffle the final list for better variety
        random.shuffle(wardrobe_items)
        return wardrobe_items[:size]
    
    def search_items(self, query: str, filters: Dict = None) -> List[Dict]:
        """Search items with optional filters"""
        if not self.fashion_items:
            return []
        
        query = query.lower() if query else ""
        results = []
        
        for item in self.fashion_items:
            # Text search
            if query:
                searchable_text = f"{item.get('name', '')} {item.get('category', '')} {item.get('color', '')} {' '.join(item.get('ai_tags', []))}"
                if query not in searchable_text.lower():
                    continue
            
            # Apply filters
            if filters:
                if 'category' in filters and item.get('category') != filters['category']:
                    continue
                if 'color' in filters and item.get('color') != filters['color']:
                    continue
                if 'brand' in filters and item.get('brand') != filters['brand']:
                    continue
                if 'price_max' in filters and item.get('price', 0) > filters['price_max']:
                    continue
                if 'price_min' in filters and item.get('price', 0) < filters['price_min']:
                    continue
            
            results.append(item)
        
        return results
    
    def get_stats(self) -> Dict:
        """Get statistics about the loaded data"""
        if not self.fashion_items:
            return {}
        
        return {
            'total_items': len(self.fashion_items),
            'categories': list(self.items_by_category.keys()),
            'category_counts': {cat: len(items) for cat, items in self.items_by_category.items()},
            'colors': list(self.items_by_color.keys()),
            'brands': list(self.items_by_brand.keys()),
            'price_range': {
                'min': min(item.get('price', 0) for item in self.fashion_items),
                'max': max(item.get('price', 0) for item in self.fashion_items),
                'avg': sum(item.get('price', 0) for item in self.fashion_items) / len(self.fashion_items)
            }
        }

# Global instance
fashion_data = FashionDataLoader()

def initialize_fashion_data():
    """Initialize the fashion data loader"""
    return fashion_data.load_processed_data()

def get_fashion_data():
    """Get the global fashion data instance"""
    return fashion_data 