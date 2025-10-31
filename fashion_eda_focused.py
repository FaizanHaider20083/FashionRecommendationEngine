import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from PIL import Image
import os
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

class FashionArticlesEDA:
    """Focused EDA for H&M Articles with Image Mapping"""
    
    def __init__(self, data_path="data"):
        self.data_path = Path(data_path)
        self.articles_df = None
        self.image_path = self.data_path / "images_512_512"
        self.image_mapping = {}
        
    def load_articles_data(self):
        """Load articles CSV data"""
        print("🔄 Loading H&M Articles Dataset...")
        
        try:
            self.articles_df = pd.read_csv(self.data_path / "articles.csv")
            print(f"✅ Articles loaded: {len(self.articles_df):,} products")
            print(f"📝 Columns: {len(self.articles_df.columns)} columns")
            return True
        except Exception as e:
            print(f"❌ Error loading articles.csv: {e}")
            return False
    
    def map_images_to_articles(self):
        """Map article IDs to their corresponding images"""
        print("\n🖼️ Mapping Articles to Images...")
        
        # Get all image directories
        image_dirs = [d for d in self.image_path.iterdir() if d.is_dir()]
        print(f"📁 Found {len(image_dirs)} image directories")
        
        # Map images to article IDs
        self.image_mapping = {}
        total_images = 0
        
        for img_dir in image_dirs:
            images = list(img_dir.glob("*.jpg"))
            for img_path in images:
                article_id = img_path.stem  # filename without extension
                self.image_mapping[article_id] = str(img_path)
                total_images += 1
        
        print(f"📸 Total images mapped: {total_images:,}")
        
        # Check how many articles have corresponding images
        articles_with_images = self.articles_df['article_id'].astype(str).isin(self.image_mapping.keys())
        articles_with_images_count = articles_with_images.sum()
        
        print(f"🎯 Articles with images: {articles_with_images_count:,} / {len(self.articles_df):,} ({articles_with_images_count/len(self.articles_df)*100:.1f}%)")
        
        # Add image path column to articles dataframe
        self.articles_df['image_path'] = self.articles_df['article_id'].astype(str).map(self.image_mapping)
        self.articles_df['has_image'] = ~self.articles_df['image_path'].isna()
        
        return articles_with_images_count, total_images
    
    def analyze_articles_structure(self):
        """Analyze the structure of articles data"""
        print("\n" + "="*70)
        print("📦 ARTICLES DATA STRUCTURE ANALYSIS")
        print("="*70)
        
        # Basic info
        print(f"\n📊 Dataset Shape: {self.articles_df.shape}")
        print(f"📋 Memory Usage: {self.articles_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # Column information
        print(f"\n📝 Columns ({len(self.articles_df.columns)}):")
        for i, col in enumerate(self.articles_df.columns, 1):
            dtype = self.articles_df[col].dtype
            unique_count = self.articles_df[col].nunique()
            print(f"   {i:2d}. {col:<25} | {str(dtype):<10} | {unique_count:>6,} unique values")
        
        # Missing values analysis
        print(f"\n🔍 Missing Values Analysis:")
        missing_data = []
        for col in self.articles_df.columns:
            missing_count = self.articles_df[col].isnull().sum()
            missing_pct = (missing_count / len(self.articles_df)) * 100
            if missing_count > 0:
                missing_data.append({
                    'Column': col,
                    'Missing Count': f"{missing_count:,}",
                    'Missing %': f"{missing_pct:.2f}%"
                })
        
        if missing_data:
            missing_df = pd.DataFrame(missing_data)
            print(missing_df.to_string(index=False))
        else:
            print("   ✅ No missing values found!")
        
        return {
            'total_products': len(self.articles_df),
            'total_columns': len(self.articles_df.columns),
            'missing_columns': len(missing_data)
        }
    
    def analyze_fashion_categories(self):
        """Analyze fashion categories and product types"""
        print("\n" + "="*70)
        print("👗 FASHION CATEGORIES ANALYSIS")
        print("="*70)
        
        # Product types
        print(f"\n🏷️ Product Types (Top 15):")
        product_types = self.articles_df['product_type_name'].value_counts().head(15)
        for i, (product, count) in enumerate(product_types.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {product:<25} | {count:>6,} ({pct:>5.1f}%)")
        
        # Garment groups
        print(f"\n👕 Garment Groups:")
        garment_groups = self.articles_df['garment_group_name'].value_counts()
        for i, (garment, count) in enumerate(garment_groups.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {garment:<25} | {count:>6,} ({pct:>5.1f}%)")
        
        # Product groups
        print(f"\n📦 Product Groups:")
        product_groups = self.articles_df['product_group_name'].value_counts()
        for i, (group, count) in enumerate(product_groups.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {group:<25} | {count:>6,} ({pct:>5.1f}%)")
        
        return {
            'product_types': len(self.articles_df['product_type_name'].unique()),
            'garment_groups': len(self.articles_df['garment_group_name'].unique()),
            'product_groups': len(self.articles_df['product_group_name'].unique()),
            'top_product_type': product_types.index[0],
            'top_garment_group': garment_groups.index[0]
        }
    
    def analyze_colors_and_appearance(self):
        """Analyze colors and visual appearance"""
        print("\n" + "="*70)
        print("🎨 COLORS & APPEARANCE ANALYSIS")
        print("="*70)
        
        # Color groups
        print(f"\n🌈 Color Groups (Top 15):")
        colors = self.articles_df['colour_group_name'].value_counts().head(15)
        for i, (color, count) in enumerate(colors.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {color:<20} | {count:>6,} ({pct:>5.1f}%)")
        
        # Perceived colors
        print(f"\n👁️ Perceived Color Values:")
        perceived_colors = self.articles_df['perceived_colour_value_name'].value_counts()
        for i, (color, count) in enumerate(perceived_colors.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {color:<15} | {count:>6,} ({pct:>5.1f}%)")
        
        # Graphical appearance
        print(f"\n✨ Graphical Appearance:")
        appearances = self.articles_df['graphical_appearance_name'].value_counts()
        for i, (appearance, count) in enumerate(appearances.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {appearance:<20} | {count:>6,} ({pct:>5.1f}%)")
        
        return {
            'total_colors': len(self.articles_df['colour_group_name'].unique()),
            'total_appearances': len(self.articles_df['graphical_appearance_name'].unique()),
            'top_color': colors.index[0],
            'top_appearance': appearances.index[0]
        }
    
    def analyze_departments_and_sections(self):
        """Analyze department and section distribution"""
        print("\n" + "="*70)
        print("🏢 DEPARTMENTS & SECTIONS ANALYSIS")
        print("="*70)
        
        # Departments
        print(f"\n🏢 Departments:")
        departments = self.articles_df['department_name'].value_counts()
        for i, (dept, count) in enumerate(departments.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {dept:<30} | {count:>6,} ({pct:>5.1f}%)")
        
        # Index groups (main categories)
        print(f"\n📂 Index Groups:")
        index_groups = self.articles_df['index_group_name'].value_counts()
        for i, (group, count) in enumerate(index_groups.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {group:<20} | {count:>6,} ({pct:>5.1f}%)")
        
        # Sections
        print(f"\n📋 Sections (Top 10):")
        sections = self.articles_df['section_name'].value_counts().head(10)
        for i, (section, count) in enumerate(sections.items(), 1):
            pct = (count / len(self.articles_df)) * 100
            print(f"   {i:2d}. {section:<35} | {count:>6,} ({pct:>5.1f}%)")
        
        return {
            'total_departments': len(self.articles_df['department_name'].unique()),
            'total_sections': len(self.articles_df['section_name'].unique()),
            'top_department': departments.index[0],
            'top_section': sections.index[0]
        }
    
    def analyze_image_coverage(self):
        """Analyze image coverage across different categories"""
        print("\n" + "="*70)
        print("📸 IMAGE COVERAGE ANALYSIS")
        print("="*70)
        
        # Overall coverage
        total_articles = len(self.articles_df)
        articles_with_images = self.articles_df['has_image'].sum()
        coverage_pct = (articles_with_images / total_articles) * 100
        
        print(f"\n📊 Overall Image Coverage:")
        print(f"   • Total Articles: {total_articles:,}")
        print(f"   • Articles with Images: {articles_with_images:,}")
        print(f"   • Coverage: {coverage_pct:.1f}%")
        
        # Coverage by product type
        print(f"\n🏷️ Image Coverage by Product Type (Top 10):")
        coverage_by_type = self.articles_df.groupby('product_type_name')['has_image'].agg(['count', 'sum']).reset_index()
        coverage_by_type['coverage_pct'] = (coverage_by_type['sum'] / coverage_by_type['count']) * 100
        coverage_by_type = coverage_by_type.sort_values('count', ascending=False).head(10)
        
        for _, row in coverage_by_type.iterrows():
            print(f"   • {row['product_type_name']:<25} | {row['sum']:>4,}/{row['count']:>4,} ({row['coverage_pct']:>5.1f}%)")
        
        # Coverage by color
        print(f"\n🎨 Image Coverage by Color (Top 10):")
        coverage_by_color = self.articles_df.groupby('colour_group_name')['has_image'].agg(['count', 'sum']).reset_index()
        coverage_by_color['coverage_pct'] = (coverage_by_color['sum'] / coverage_by_color['count']) * 100
        coverage_by_color = coverage_by_color.sort_values('count', ascending=False).head(10)
        
        for _, row in coverage_by_color.iterrows():
            print(f"   • {row['colour_group_name']:<15} | {row['sum']:>4,}/{row['count']:>4,} ({row['coverage_pct']:>5.1f}%)")
        
        return {
            'total_articles': total_articles,
            'articles_with_images': articles_with_images,
            'coverage_percentage': coverage_pct
        }
    
    def sample_images_analysis(self):
        """Analyze a sample of images"""
        print("\n" + "="*70)
        print("🖼️ SAMPLE IMAGES ANALYSIS")
        print("="*70)
        
        # Get sample of articles with images
        articles_with_images = self.articles_df[self.articles_df['has_image']].sample(min(20, len(self.articles_df[self.articles_df['has_image']])))
        
        print(f"\n📸 Analyzing {len(articles_with_images)} sample images...")
        
        image_sizes = []
        file_sizes = []
        
        for _, article in articles_with_images.iterrows():
            try:
                img_path = Path(article['image_path'])
                
                # File size
                file_size = img_path.stat().st_size / 1024  # KB
                file_sizes.append(file_size)
                
                # Image dimensions
                with Image.open(img_path) as img:
                    image_sizes.append(img.size)
                    
            except Exception as e:
                print(f"   ⚠️ Error processing {article['article_id']}: {e}")
        
        if image_sizes:
            unique_sizes = set(image_sizes)
            print(f"   📐 Image dimensions found: {unique_sizes}")
            print(f"   📏 Standard size: {list(unique_sizes)[0] if len(unique_sizes) == 1 else 'Multiple sizes'}")
            
        if file_sizes:
            print(f"   💾 File sizes: {min(file_sizes):.1f}KB - {max(file_sizes):.1f}KB")
            print(f"   💾 Average file size: {np.mean(file_sizes):.1f}KB")
        
        return {
            'sample_size': len(articles_with_images),
            'image_dimensions': list(unique_sizes) if image_sizes else [],
            'avg_file_size_kb': np.mean(file_sizes) if file_sizes else 0
        }
    
    def create_visualizations(self):
        """Create comprehensive visualizations"""
        print("\n" + "="*70)
        print("📊 CREATING VISUALIZATIONS")
        print("="*70)
        
        plt.style.use('default')
        fig, axes = plt.subplots(3, 2, figsize=(16, 18))
        fig.suptitle('H&M Fashion Articles - Complete Analysis', fontsize=16, fontweight='bold')
        
        # 1. Top Product Types
        top_products = self.articles_df['product_type_name'].value_counts().head(12)
        axes[0, 0].barh(range(len(top_products)), top_products.values, color='steelblue')
        axes[0, 0].set_yticks(range(len(top_products)))
        axes[0, 0].set_yticklabels(top_products.index, fontsize=9)
        axes[0, 0].set_title('Top 12 Product Types')
        axes[0, 0].set_xlabel('Count')
        
        # 2. Top Colors
        top_colors = self.articles_df['colour_group_name'].value_counts().head(10)
        bars = axes[0, 1].bar(range(len(top_colors)), top_colors.values, color='coral')
        axes[0, 1].set_xticks(range(len(top_colors)))
        axes[0, 1].set_xticklabels(top_colors.index, rotation=45, ha='right', fontsize=9)
        axes[0, 1].set_title('Top 10 Colors')
        axes[0, 1].set_ylabel('Count')
        
        # 3. Department Distribution
        dept_counts = self.articles_df['department_name'].value_counts()
        axes[1, 0].pie(dept_counts.values, labels=dept_counts.index, autopct='%1.1f%%', startangle=90)
        axes[1, 0].set_title('Department Distribution')
        
        # 4. Garment Groups
        garment_counts = self.articles_df['garment_group_name'].value_counts()
        axes[1, 1].pie(garment_counts.values, labels=garment_counts.index, autopct='%1.1f%%', startangle=90)
        axes[1, 1].set_title('Garment Groups Distribution')
        
        # 5. Image Coverage by Product Type
        coverage_by_type = self.articles_df.groupby('product_type_name')['has_image'].agg(['count', 'sum']).reset_index()
        coverage_by_type['coverage_pct'] = (coverage_by_type['sum'] / coverage_by_type['count']) * 100
        top_coverage = coverage_by_type.nlargest(12, 'count')
        
        bars = axes[2, 0].bar(range(len(top_coverage)), top_coverage['coverage_pct'], color='lightgreen')
        axes[2, 0].set_xticks(range(len(top_coverage)))
        axes[2, 0].set_xticklabels(top_coverage['product_type_name'], rotation=45, ha='right', fontsize=8)
        axes[2, 0].set_title('Image Coverage % by Product Type')
        axes[2, 0].set_ylabel('Coverage %')
        axes[2, 0].set_ylim(0, 100)
        
        # 6. Graphical Appearance
        appearance_counts = self.articles_df['graphical_appearance_name'].value_counts()
        axes[2, 1].bar(range(len(appearance_counts)), appearance_counts.values, color='mediumpurple')
        axes[2, 1].set_xticks(range(len(appearance_counts)))
        axes[2, 1].set_xticklabels(appearance_counts.index, rotation=45, ha='right', fontsize=9)
        axes[2, 1].set_title('Graphical Appearance Distribution')
        axes[2, 1].set_ylabel('Count')
        
        plt.tight_layout()
        plt.savefig('fashion_articles_analysis.png', dpi=300, bbox_inches='tight')
        print("📊 Visualizations saved as 'fashion_articles_analysis.png'")
        
    def generate_summary_report(self):
        """Generate comprehensive summary report"""
        print("\n🚀 Running Complete Analysis...")
        
        # Run all analyses
        structure_stats = self.analyze_articles_structure()
        category_stats = self.analyze_fashion_categories()
        color_stats = self.analyze_colors_and_appearance()
        dept_stats = self.analyze_departments_and_sections()
        image_stats = self.analyze_image_coverage()
        sample_stats = self.sample_images_analysis()
        
        # Create visualizations
        self.create_visualizations()
        
        # Final summary
        print("\n" + "="*80)
        print("📋 H&M FASHION ARTICLES - FINAL SUMMARY REPORT")
        print("="*80)
        
        print(f"""
🏪 DATASET OVERVIEW:
   • Total Articles: {structure_stats['total_products']:,}
   • Data Columns: {structure_stats['total_columns']}
   • Articles with Images: {image_stats['articles_with_images']:,} ({image_stats['coverage_percentage']:.1f}%)
   • Missing Data Columns: {structure_stats['missing_columns']}

📦 PRODUCT DIVERSITY:
   • Product Types: {category_stats['product_types']}
   • Garment Groups: {category_stats['garment_groups']}
   • Product Groups: {category_stats['product_groups']}
   • Top Product Type: {category_stats['top_product_type']}
   • Top Garment Group: {category_stats['top_garment_group']}

🎨 VISUAL ATTRIBUTES:
   • Colors Available: {color_stats['total_colors']}
   • Appearance Styles: {color_stats['total_appearances']}
   • Most Common Color: {color_stats['top_color']}
   • Most Common Appearance: {color_stats['top_appearance']}

🏢 ORGANIZATION:
   • Departments: {dept_stats['total_departments']}
   • Sections: {dept_stats['total_sections']}
   • Main Department: {dept_stats['top_department']}
   • Main Section: {dept_stats['top_section']}

🖼️ IMAGE DATA:
   • Image Coverage: {image_stats['coverage_percentage']:.1f}%
   • Sample Size Analyzed: {sample_stats['sample_size']}
   • Average File Size: {sample_stats['avg_file_size_kb']:.1f}KB
   • Image Dimensions: {sample_stats['image_dimensions']}
        """)
        
        return {
            'structure': structure_stats,
            'categories': category_stats,
            'colors': color_stats,
            'departments': dept_stats,
            'images': image_stats,
            'sample': sample_stats
        }
    
    def run_complete_analysis(self):
        """Run the complete focused EDA analysis"""
        print("🚀 Starting Focused H&M Fashion Articles Analysis...")
        print("📊 This analysis focuses on articles.csv + image mapping")
        print("-" * 70)
        
        # Load data
        if not self.load_articles_data():
            return None
        
        # Map images
        self.map_images_to_articles()
        
        # Generate comprehensive report
        results = self.generate_summary_report()
        
        print("\n✅ Analysis Complete!")
        print("📊 Check 'fashion_articles_analysis.png' for visualizations")
        print("🎯 Dataset is ready for fashion recommendation system!")
        
        return results

if __name__ == "__main__":
    # Run the focused analysis
    eda = FashionArticlesEDA()
    results = eda.run_complete_analysis() 