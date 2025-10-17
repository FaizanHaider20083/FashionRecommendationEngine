import pandas as pd
import numpy as np
import json
from pathlib import Path
import os
from collections import defaultdict
import random

class HMArticlesProcessor:
    """Process H&M Articles data with proper image mapping for fashion recommendations"""
    
    def __init__(self, data_path="data", output_path="data"):
        self.data_path = Path(data_path)
        self.output_path = Path(output_path)
        self.image_path = self.data_path / "images_512_512"
        self.articles_df = None
        self.processed_articles = []
        
    def load_articles(self):
        """Load the H&M articles dataset"""
        print("🔄 Loading H&M Articles Dataset...")
        
        try:
            self.articles_df = pd.read_csv(self.data_path / "articles.csv")
            print(f"✅ Loaded {len(self.articles_df):,} articles")
            return True
        except Exception as e:
            print(f"❌ Error loading articles: {e}")
            return False
    
    def build_image_mapping(self):
        """Build mapping between article IDs and image paths"""
        print("🖼️ Building image mapping...")
        
        # Get all image files from all subdirectories
        image_mapping = {}
        total_images = 0
        
        for img_dir in self.image_path.iterdir():
            if img_dir.is_dir():
                for img_file in img_dir.glob("*.jpg"):
                    article_id = int(img_file.stem)  # Remove .jpg extension
                    # Store relative path from data directory
                    relative_path = f"images_512_512/{img_dir.name}/{img_file.name}"
                    image_mapping[article_id] = relative_path
                    total_images += 1
        
        print(f"📸 Found {total_images:,} images")
        
        # Filter articles to only those with images
        articles_with_images = self.articles_df[self.articles_df['article_id'].isin(image_mapping.keys())].copy()
        print(f"🎯 Articles with images: {len(articles_with_images):,} / {len(self.articles_df):,} ({len(articles_with_images)/len(self.articles_df)*100:.1f}%)")
        
        # Add image paths to the dataframe
        articles_with_images['image_path'] = articles_with_images['article_id'].map(image_mapping)
        
        return articles_with_images
    
    def categorize_products(self, df):
        """Standardize product categories for better organization"""
        print("🏷️ Categorizing products...")
        
        # Create a category mapping for better UX
        category_mapping = {
            # Tops
            'T-shirt': 'tshirt',
            'Top': 'top',
            'Vest top': 'tank_top',
            'Blouse': 'blouse',
            'Shirt': 'shirt',
            'Sweater': 'sweater',
            'Hoodie': 'hoodie',
            'Cardigan': 'cardigan',
            'Polo shirt': 'polo',
            
            # Bottoms
            'Trousers': 'pants',
            'Shorts': 'shorts',
            'Skirt': 'skirt',
            'Leggings/Tights': 'leggings',
            'Jeans': 'jeans',
            
            # Dresses & Full body
            'Dress': 'dress',
            'Jumpsuit/Playsuit': 'jumpsuit',
            
            # Outerwear
            'Jacket': 'jacket',
            'Coat': 'coat',
            'Blazer': 'blazer',
            'Waistcoat': 'vest',
            
            # Shoes
            'Sneakers': 'sneakers',
            'Sandals': 'sandals',
            'Shoes': 'shoes',
            'Boots': 'boots',
            'Flip flop': 'flip_flops',
            
            # Underwear & Swimwear
            'Bra': 'bra',
            'Underwear bottom': 'underwear',
            'Socks': 'socks',
            'Swimwear': 'swimwear',
            'Bikini top': 'bikini_top',
            'Bikini bottom': 'bikini_bottom',
            
            # Accessories
            'Bag': 'bag',
            'Belt': 'belt',
            'Scarf': 'scarf',
            'Hat/beret': 'hat',
            'Gloves': 'gloves',
            'Hair accessories': 'hair_accessory',
            'Sunglasses': 'sunglasses',
            'Earring': 'earrings',
            'Necklace': 'necklace',
            'Bracelet': 'bracelet',
            'Ring': 'ring',
        }
        
        # Map categories
        df['category'] = df['product_type_name'].map(category_mapping).fillna('other')
        
        # Create simplified color names
        color_mapping = {
            'Black': 'Black',
            'White': 'White', 
            'Dark Blue': 'Blue',
            'Blue': 'Blue',
            'Light Blue': 'Light Blue',
            'Dark Grey': 'Gray',
            'Grey': 'Gray',
            'Light Pink': 'Pink',
            'Red': 'Red',
            'Dark Red': 'Red',
            'Light Beige': 'Beige',
            'Beige': 'Beige',
            'Off White': 'Off White',
            'Greenish Khaki': 'Green',
            'Dark Green': 'Green',
            'Green': 'Green',
            'Yellow': 'Yellow',
            'Orange': 'Orange',
            'Purple': 'Purple',
            'Brown': 'Brown',
        }
        
        df['color'] = df['colour_group_name'].map(color_mapping).fillna(df['colour_group_name'])
        
        return df
    
    def generate_ai_tags(self, df):
        """Generate AI-style tags based on product attributes"""
        print("🤖 Generating AI tags...")
        
        def create_tags(row):
            tags = []
            
            # Style tags based on graphical appearance
            if 'Solid' in str(row['graphical_appearance_name']):
                tags.extend(['classic', 'versatile', 'timeless'])
            elif 'Stripe' in str(row['graphical_appearance_name']):
                tags.extend(['striped', 'nautical', 'casual'])
            elif 'Denim' in str(row['graphical_appearance_name']):
                tags.extend(['denim', 'casual', 'rugged'])
            elif 'Pattern' in str(row['graphical_appearance_name']):
                tags.extend(['patterned', 'artistic', 'statement'])
            elif 'Print' in str(row['graphical_appearance_name']):
                tags.extend(['printed', 'trendy', 'graphic'])
            
            # Color-based tags
            if row['color'] == 'Black':
                tags.extend(['elegant', 'sophisticated', 'formal'])
            elif row['color'] == 'White':
                tags.extend(['clean', 'fresh', 'minimalist'])
            elif 'Blue' in row['color']:
                tags.extend(['calm', 'professional', 'reliable'])
            elif row['color'] == 'Red':
                tags.extend(['bold', 'confident', 'striking'])
            elif row['color'] == 'Pink':
                tags.extend(['feminine', 'soft', 'romantic'])
            
            # Department-based style tags
            if 'Sport' in str(row['department_name']):
                tags.extend(['athletic', 'performance', 'active'])
            elif 'Premium' in str(row['department_name']):
                tags.extend(['luxury', 'high-quality', 'premium'])
            elif 'Basic' in str(row['department_name']):
                tags.extend(['essential', 'everyday', 'wardrobe-staple'])
            elif 'Fancy' in str(row['department_name']):
                tags.extend(['dressy', 'elevated', 'special-occasion'])
            
            # Category-specific tags
            category = row['category']
            if category in ['tshirt', 'tank_top']:
                tags.extend(['comfortable', 'casual', 'easy-wear'])
            elif category in ['dress']:
                tags.extend(['feminine', 'elegant', 'versatile'])
            elif category in ['jeans', 'pants']:
                tags.extend(['durable', 'practical', 'everyday'])
            elif category in ['jacket', 'coat']:
                tags.extend(['protective', 'layering', 'outerwear'])
            elif category in ['sneakers', 'shoes']:
                tags.extend(['comfortable', 'practical', 'footwear'])
            
            # Index group tags
            if row['index_group_name'] == 'Sport':
                tags.extend(['fitness', 'gym', 'workout'])
            elif row['index_group_name'] == 'Divided':
                tags.extend(['young', 'trendy', 'fashion-forward'])
            elif row['index_group_name'] == 'Ladieswear':
                tags.extend(['feminine', 'stylish', 'womens'])
            elif row['index_group_name'] == 'Menswear':
                tags.extend(['masculine', 'classic', 'mens'])
            
            # Remove duplicates and limit to 8 tags
            unique_tags = list(dict.fromkeys(tags))[:8]
            return unique_tags
        
        df['ai_tags'] = df.apply(create_tags, axis=1)
        return df
    
    def assign_seasons_occasions(self, df):
        """Assign seasons and occasions based on product attributes"""
        print("📅 Assigning seasons and occasions...")
        
        def get_seasons(row):
            seasons = []
            category = row['category']
            garment_group = str(row['garment_group_name']).lower()
            
            # Seasonal assignment
            if category in ['coat', 'jacket', 'sweater', 'hoodie']:
                seasons.extend(['fall', 'winter'])
            elif category in ['shorts', 'tank_top', 'swimwear', 'bikini_top', 'bikini_bottom']:
                seasons.extend(['spring', 'summer'])
            elif category in ['tshirt', 'dress', 'skirt', 'sandals']:
                seasons.extend(['spring', 'summer', 'fall'])
            else:
                seasons.extend(['spring', 'summer', 'fall', 'winter'])
            
            # Swimwear is summer only
            if 'swimwear' in garment_group or category in ['swimwear', 'bikini_top', 'bikini_bottom']:
                seasons = ['summer']
            
            return list(set(seasons))
        
        def get_occasions(row):
            occasions = []
            category = row['category']
            dept_name = str(row['department_name']).lower()
            garment_group = str(row['garment_group_name']).lower()
            
            # Occasion assignment
            if 'sport' in dept_name or 'sport' in garment_group:
                occasions.extend(['gym', 'workout', 'casual'])
            elif 'premium' in dept_name or 'fancy' in dept_name:
                occasions.extend(['formal', 'work', 'date', 'party'])
            elif 'basic' in dept_name:
                occasions.extend(['casual', 'everyday', 'work'])
            elif category in ['dress', 'blazer', 'shirt']:
                occasions.extend(['work', 'formal', 'date'])
            elif category in ['tshirt', 'jeans', 'sneakers', 'shorts']:
                occasions.extend(['casual', 'everyday'])
            elif category in ['swimwear', 'bikini_top', 'bikini_bottom']:
                occasions.extend(['beach', 'vacation', 'summer'])
            else:
                occasions.extend(['casual', 'everyday'])
            
            return list(set(occasions))
        
        df['seasons'] = df.apply(get_seasons, axis=1)
        df['occasions'] = df.apply(get_occasions, axis=1)
        return df
    
    def process_articles(self, sample_size=1000):
        """Process the articles with proper formatting"""
        print(f"⚙️ Processing articles (sample size: {sample_size})...")
        
        # Get articles with images
        articles_with_images = self.build_image_mapping()
        
        # Sample for processing (to manage size)
        if sample_size and len(articles_with_images) > sample_size:
            # Stratified sampling to get diverse products
            sampled_articles = articles_with_images.groupby('product_type_name').apply(
                lambda x: x.sample(min(len(x), max(1, sample_size // articles_with_images['product_type_name'].nunique())))
            ).reset_index(drop=True)
            print(f"📊 Sampled {len(sampled_articles)} articles for processing")
        else:
            sampled_articles = articles_with_images
        
        # Process the data
        processed_df = self.categorize_products(sampled_articles)
        processed_df = self.generate_ai_tags(processed_df)
        processed_df = self.assign_seasons_occasions(processed_df)
        
        # Convert to the format expected by the frontend
        processed_articles = []
        
        for _, row in processed_df.iterrows():
            article = {
                'id': str(row['article_id']),
                'name': str(row['prod_name']),
                'category': row['category'],
                'color': row['color'],
                'brand': 'H&M',
                'price': random.uniform(9.99, 79.99),  # Random pricing for demo
                'image_path': row['image_path'],
                'ai_tags': row['ai_tags'],
                'seasons': row['seasons'],
                'occasions': row['occasions'],
                'department': str(row['department_name']),
                'garment_group': str(row['garment_group_name']),
                'product_type': str(row['product_type_name']),
                'graphical_appearance': str(row['graphical_appearance_name']),
                'perceived_color': str(row['perceived_colour_value_name']),
                'description': str(row['detail_desc']) if pd.notna(row['detail_desc']) else '',
                'index_group': str(row['index_group_name']),
                'section': str(row['section_name'])
            }
            processed_articles.append(article)
        
        self.processed_articles = processed_articles
        print(f"✅ Processed {len(processed_articles)} articles successfully")
        
        return processed_articles
    
    def save_processed_data(self):
        """Save processed articles to JSON file"""
        output_file = self.output_path / "hm_fashion_articles.json"
        
        with open(output_file, 'w') as f:
            json.dump(self.processed_articles, f, indent=2)
        
        print(f"💾 Saved processed data to {output_file}")
        print(f"📊 Total articles: {len(self.processed_articles)}")
        
        # Print summary statistics
        categories = {}
        colors = {}
        for article in self.processed_articles:
            cat = article['category']
            color = article['color']
            categories[cat] = categories.get(cat, 0) + 1
            colors[color] = colors.get(color, 0) + 1
        
        print(f"\n📈 Summary:")
        print(f"   • Categories: {len(categories)} ({', '.join(list(categories.keys())[:5])}...)")
        print(f"   • Colors: {len(colors)} ({', '.join(list(colors.keys())[:5])}...)")
        print(f"   • Top Category: {max(categories, key=categories.get)} ({categories[max(categories, key=categories.get)]} items)")
        print(f"   • Top Color: {max(colors, key=colors.get)} ({colors[max(colors, key=colors.get)]} items)")
        
        return output_file
    
    def run_processing(self, sample_size=1000):
        """Run the complete processing pipeline"""
        print("🚀 Starting H&M Articles Processing for Fashion Recommendations...")
        print("-" * 70)
        
        # Load articles
        if not self.load_articles():
            return None
        
        # Process articles
        processed_articles = self.process_articles(sample_size=sample_size)
        
        # Save processed data
        output_file = self.save_processed_data()
        
        print(f"\n✅ Processing Complete!")
        print(f"📁 Data saved to: {output_file}")
        print(f"🎯 Ready for fashion recommendation system!")
        
        return processed_articles

if __name__ == "__main__":
    # Run the processing
    processor = HMArticlesProcessor()
    results = processor.run_processing(sample_size=1000)  # Process 1000 items for demo 