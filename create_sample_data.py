import json
import random
from datetime import datetime
from pathlib import Path

def create_sample_fashion_data():
    """Create sample fashion data for development"""
    
    # Sample data structure based on real fashion datasets
    sample_items = []
    
    # Categories and their variations
    categories_data = {
        'shirt': {
            'names': ['Cotton Dress Shirt', 'Casual Button-Down', 'Oxford Shirt', 'Flannel Shirt', 'Linen Shirt'],
            'colors': ['White', 'Blue', 'Light Blue', 'Navy', 'Gray', 'Black', 'Pink', 'Green'],
            'brands': ['J.Crew', 'Brooks Brothers', 'Uniqlo', 'H&M', 'Zara', 'Ralph Lauren'],
            'tags': ['formal', 'business', 'casual', 'classic', 'versatile'],
            'seasons': [['spring', 'summer', 'fall'], ['all']],
            'occasions': [['work', 'formal', 'business'], ['casual', 'everyday']]
        },
        'pants': {
            'names': ['Slim Fit Chinos', 'Dark Wash Jeans', 'Dress Trousers', 'Khaki Pants', 'Straight Jeans'],
            'colors': ['Navy', 'Khaki', 'Black', 'Gray', 'Blue', 'Brown', 'Olive'],
            'brands': ['Levi\'s', 'Dockers', 'Bonobos', 'J.Crew', 'Gap', 'Banana Republic'],
            'tags': ['casual', 'formal', 'versatile', 'comfortable', 'classic'],
            'seasons': [['spring', 'fall', 'winter'], ['all']],
            'occasions': [['work', 'casual'], ['formal', 'business']]
        },
        'dress': {
            'names': ['Midi Wrap Dress', 'Little Black Dress', 'Floral Summer Dress', 'Maxi Dress', 'Shift Dress'],
            'colors': ['Black', 'Navy', 'Red', 'Floral', 'Blue', 'Pink', 'Green', 'White'],
            'brands': ['Zara', 'H&M', 'Mango', 'COS', 'ASOS', 'Reformation'],
            'tags': ['elegant', 'feminine', 'versatile', 'party', 'formal'],
            'seasons': [['spring', 'summer'], ['fall', 'winter']],
            'occasions': [['party', 'date', 'formal'], ['casual', 'work']]
        },
        'shoes': {
            'names': ['Leather Oxford Shoes', 'Canvas Sneakers', 'Running Shoes', 'Ankle Boots', 'Loafers'],
            'colors': ['Black', 'Brown', 'White', 'Navy', 'Gray', 'Tan', 'Red'],
            'brands': ['Nike', 'Adidas', 'Cole Haan', 'Allbirds', 'Vans', 'Converse'],
            'tags': ['comfortable', 'athletic', 'formal', 'casual', 'stylish'],
            'seasons': [['all'], ['spring', 'summer'], ['fall', 'winter']],
            'occasions': [['casual', 'athletic'], ['work', 'formal'], ['everyday']]
        },
        'jacket': {
            'names': ['Denim Jacket', 'Leather Jacket', 'Blazer', 'Bomber Jacket', 'Trench Coat'],
            'colors': ['Black', 'Navy', 'Brown', 'Gray', 'Blue', 'Tan', 'Olive'],
            'brands': ['Levi\'s', 'AllSaints', 'Zara', 'Uniqlo', 'J.Crew', 'Hugo Boss'],
            'tags': ['stylish', 'layering', 'formal', 'casual', 'trendy'],
            'seasons': [['fall', 'winter'], ['spring', 'fall']],
            'occasions': [['casual', 'date'], ['work', 'formal'], ['party']]
        },
        'sweater': {
            'names': ['Wool Pullover', 'Cashmere Sweater', 'Cable Knit Sweater', 'Cardigan', 'Hoodie'],
            'colors': ['Gray', 'Navy', 'Black', 'Cream', 'Brown', 'Green', 'Red'],
            'brands': ['Uniqlo', 'COS', 'Everlane', 'J.Crew', 'H&M', 'Zara'],
            'tags': ['warm', 'comfortable', 'cozy', 'layering', 'casual'],
            'seasons': [['fall', 'winter'], ['spring']],
            'occasions': [['casual', 'everyday'], ['work', 'date']]
        },
        'top': {
            'names': ['Basic T-Shirt', 'Tank Top', 'Blouse', 'Crop Top', 'Camisole'],
            'colors': ['White', 'Black', 'Gray', 'Navy', 'Pink', 'Blue', 'Red'],
            'brands': ['Uniqlo', 'H&M', 'Zara', 'Gap', 'American Apparel', 'COS'],
            'tags': ['basic', 'casual', 'versatile', 'comfortable', 'everyday'],
            'seasons': [['spring', 'summer'], ['all']],
            'occasions': [['casual', 'everyday'], ['gym', 'athletic']]
        },
        'accessories': {
            'names': ['Leather Watch', 'Sunglasses', 'Canvas Tote Bag', 'Silk Scarf', 'Baseball Cap'],
            'colors': ['Black', 'Brown', 'Silver', 'Gold', 'Navy', 'Red', 'Multi'],
            'brands': ['Ray-Ban', 'Fossil', 'Kate Spade', 'Coach', 'Nike', 'Adidas'],
            'tags': ['accessory', 'stylish', 'functional', 'trendy', 'classic'],
            'seasons': [['all'], ['summer'], ['fall', 'winter']],
            'occasions': [['casual', 'everyday'], ['formal', 'work'], ['athletic']]
        }
    }
    
    item_id = 1
    
    # Generate items for each category
    for category, data in categories_data.items():
        # Generate 15-20 items per category
        num_items = random.randint(15, 20)
        
        for i in range(num_items):
            name = random.choice(data['names'])
            color = random.choice(data['colors'])
            brand = random.choice(data['brands'])
            tags = random.sample(data['tags'], k=random.randint(2, 4))
            seasons = random.choice(data['seasons'])
            occasions = random.choice(data['occasions'])
            
            # Add some variety to names
            if random.random() < 0.3:  # 30% chance to add color to name
                name = f"{color} {name}"
            
            item = {
                "id": item_id,
                "name": name,
                "category": category,
                "color": color,
                "brand": brand,
                "size": random.choice(['XS', 'S', 'M', 'L', 'XL']),
                "ai_tags": tags,
                "season": seasons,
                "occasion": occasions,
                "created_at": datetime.now().isoformat(),
                "price_range": random.choice(['$', '$$', '$$$']),
                "style_score": round(random.uniform(7.0, 9.5), 1),
                "versatility_score": round(random.uniform(6.0, 9.0), 1)
            }
            
            sample_items.append(item)
            item_id += 1
    
    return sample_items

def save_sample_data():
    """Save sample data to JSON file"""
    # Create data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Generate sample data
    sample_items = create_sample_fashion_data()
    
    # Save to JSON
    output_file = data_dir / "fashion_sample.json"
    with open(output_file, 'w') as f:
        json.dump(sample_items, f, indent=2)
    
    print(f"✅ Created sample fashion dataset with {len(sample_items)} items")
    print(f"💾 Saved to: {output_file}")
    
    # Print statistics
    from collections import Counter
    categories = [item['category'] for item in sample_items]
    colors = [item['color'] for item in sample_items]
    brands = [item['brand'] for item in sample_items]
    
    print(f"\n📊 DATASET STATISTICS")
    print("=" * 40)
    print(f"Total items: {len(sample_items)}")
    print(f"Categories: {len(set(categories))}")
    print(f"Colors: {len(set(colors))}")
    print(f"Brands: {len(set(brands))}")
    
    print(f"\n🏷️ CATEGORY BREAKDOWN")
    category_counts = Counter(categories)
    for cat, count in category_counts.items():
        print(f"{cat}: {count} items")
    
    print(f"\n🎨 TOP COLORS")
    color_counts = Counter(colors)
    for color, count in color_counts.most_common(5):
        print(f"{color}: {count} items")
    
    return sample_items

if __name__ == "__main__":
    save_sample_data() 