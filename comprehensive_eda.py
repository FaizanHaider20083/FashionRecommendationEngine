import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

class HMFashionEDA:
    """Comprehensive EDA for H&M Fashion Dataset"""
    
    def __init__(self, data_path="data"):
        self.data_path = Path(data_path)
        self.articles_df = None
        self.customers_df = None
        self.transactions_df = None
        self.image_path = self.data_path / "images_512_512"
        
    def load_data(self):
        """Load all CSV files"""
        print("🔄 Loading H&M Fashion Dataset...")
        
        # Load articles (products)
        print("📦 Loading articles data...")
        self.articles_df = pd.read_csv(self.data_path / "articles.csv")
        print(f"   ✅ Articles: {len(self.articles_df):,} products")
        
        # Load customers (sample for memory efficiency)
        print("👥 Loading customers data...")
        self.customers_df = pd.read_csv(self.data_path / "customers.csv", nrows=100000)
        print(f"   ✅ Customers: {len(self.customers_df):,} customers (sampled)")
        
        # Load transactions (sample for memory efficiency)
        print("🛒 Loading transactions data...")
        self.transactions_df = pd.read_csv(self.data_path / "transactions_train.csv", nrows=1000000)
        print(f"   ✅ Transactions: {len(self.transactions_df):,} transactions (sampled)")
        
    def analyze_articles(self):
        """Analyze articles/products data"""
        print("\n" + "="*60)
        print("📦 ARTICLES/PRODUCTS ANALYSIS")
        print("="*60)
        
        # Basic info
        print(f"\n📊 Dataset Shape: {self.articles_df.shape}")
        print(f"📝 Columns: {list(self.articles_df.columns)}")
        
        # Missing values
        print("\n🔍 Missing Values:")
        missing = self.articles_df.isnull().sum()
        missing_pct = (missing / len(self.articles_df)) * 100
        missing_df = pd.DataFrame({
            'Column': missing.index,
            'Missing Count': missing.values,
            'Missing %': missing_pct.values
        }).sort_values('Missing %', ascending=False)
        print(missing_df.head(10))
        
        # Product categories
        print("\n👕 Product Categories:")
        product_categories = self.articles_df['product_type_name'].value_counts().head(15)
        print(product_categories)
        
        # Garment groups
        print("\n🏷️ Garment Groups:")
        garment_groups = self.articles_df['garment_group_name'].value_counts().head(10)
        print(garment_groups)
        
        # Colors
        print("\n🎨 Color Analysis:")
        colors = self.articles_df['colour_group_name'].value_counts().head(10)
        print(colors)
        
        # Departments
        print("\n🏢 Departments:")
        departments = self.articles_df['department_name'].value_counts()
        print(departments)
        
        return {
            'total_products': len(self.articles_df),
            'product_categories': len(self.articles_df['product_type_name'].unique()),
            'colors': len(self.articles_df['colour_group_name'].unique()),
            'departments': len(self.articles_df['department_name'].unique()),
            'top_categories': product_categories.head(5).to_dict(),
            'top_colors': colors.head(5).to_dict()
        }
    
    def analyze_customers(self):
        """Analyze customer data"""
        print("\n" + "="*60)
        print("👥 CUSTOMERS ANALYSIS")
        print("="*60)
        
        # Basic info
        print(f"\n📊 Dataset Shape: {self.customers_df.shape}")
        print(f"📝 Columns: {list(self.customers_df.columns)}")
        
        # Age distribution
        print("\n🎂 Age Distribution:")
        age_stats = self.customers_df['age'].describe()
        print(age_stats)
        
        # Club membership
        print("\n🎪 Club Membership Status:")
        club_status = self.customers_df['club_member_status'].value_counts()
        print(club_status)
        
        # Fashion news frequency
        print("\n📰 Fashion News Frequency:")
        news_freq = self.customers_df['fashion_news_frequency'].value_counts()
        print(news_freq)
        
        return {
            'total_customers': len(self.customers_df),
            'avg_age': self.customers_df['age'].mean(),
            'age_range': f"{self.customers_df['age'].min()}-{self.customers_df['age'].max()}",
            'club_members': club_status.to_dict()
        }
    
    def analyze_transactions(self):
        """Analyze transaction data"""
        print("\n" + "="*60)
        print("🛒 TRANSACTIONS ANALYSIS")
        print("="*60)
        
        # Basic info
        print(f"\n📊 Dataset Shape: {self.transactions_df.shape}")
        print(f"📝 Columns: {list(self.transactions_df.columns)}")
        
        # Date range
        self.transactions_df['t_dat'] = pd.to_datetime(self.transactions_df['t_dat'])
        print(f"\n📅 Date Range: {self.transactions_df['t_dat'].min()} to {self.transactions_df['t_dat'].max()}")
        
        # Price analysis
        print("\n💰 Price Analysis:")
        price_stats = self.transactions_df['price'].describe()
        print(price_stats)
        
        # Sales channels
        print("\n🛍️ Sales Channels:")
        channels = self.transactions_df['sales_channel_id'].value_counts()
        print(channels)
        
        # Popular items
        print("\n🏆 Most Popular Items:")
        popular_items = self.transactions_df['article_id'].value_counts().head(10)
        print(popular_items)
        
        return {
            'total_transactions': len(self.transactions_df),
            'date_range': f"{self.transactions_df['t_dat'].min()} to {self.transactions_df['t_dat'].max()}",
            'avg_price': self.transactions_df['price'].mean(),
            'price_range': f"{self.transactions_df['price'].min():.2f}-{self.transactions_df['price'].max():.2f}",
            'sales_channels': channels.to_dict()
        }
    
    def analyze_images(self):
        """Analyze image data"""
        print("\n" + "="*60)
        print("🖼️ IMAGES ANALYSIS")
        print("="*60)
        
        # Count images
        image_dirs = list(self.image_path.glob("*"))
        total_images = 0
        
        print(f"\n📁 Image Directories: {len(image_dirs)}")
        
        # Sample a few directories to count images
        sample_dirs = image_dirs[:10]  # Sample first 10 directories
        images_per_dir = []
        
        for img_dir in sample_dirs:
            if img_dir.is_dir():
                images = list(img_dir.glob("*.jpg"))
                images_per_dir.append(len(images))
                total_images += len(images)
        
        print(f"📸 Sample Analysis (first 10 dirs): {sum(images_per_dir)} images")
        print(f"📊 Average images per directory: {np.mean(images_per_dir):.1f}")
        
        # Check image format and size
        sample_images = []
        for img_dir in sample_dirs[:3]:
            if img_dir.is_dir():
                images = list(img_dir.glob("*.jpg"))[:2]  # 2 images per dir
                sample_images.extend(images)
        
        if sample_images:
            print(f"\n🔍 Image Analysis (sample of {len(sample_images)} images):")
            sizes = []
            for img_path in sample_images:
                try:
                    with Image.open(img_path) as img:
                        sizes.append(img.size)
                except Exception as e:
                    print(f"Error reading {img_path}: {e}")
            
            if sizes:
                print(f"📐 Image sizes: {set(sizes)}")
                print(f"📏 Standard size: 512x512 pixels")
        
        # Estimate total images
        total_dirs = len(image_dirs)
        estimated_total = int(np.mean(images_per_dir) * total_dirs) if images_per_dir else 0
        
        return {
            'image_directories': len(image_dirs),
            'estimated_total_images': estimated_total,
            'sample_images_analyzed': len(sample_images),
            'standard_size': '512x512',
            'format': 'JPG'
        }
    
    def create_visualizations(self):
        """Create visualizations"""
        print("\n" + "="*60)
        print("📊 CREATING VISUALIZATIONS")
        print("="*60)
        
        # Set up the plotting style
        plt.style.use('default')
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('H&M Fashion Dataset Analysis', fontsize=16, fontweight='bold')
        
        # 1. Product Categories
        top_categories = self.articles_df['product_type_name'].value_counts().head(10)
        axes[0, 0].barh(range(len(top_categories)), top_categories.values)
        axes[0, 0].set_yticks(range(len(top_categories)))
        axes[0, 0].set_yticklabels(top_categories.index, fontsize=8)
        axes[0, 0].set_title('Top Product Categories')
        axes[0, 0].set_xlabel('Count')
        
        # 2. Colors
        top_colors = self.articles_df['colour_group_name'].value_counts().head(10)
        axes[0, 1].bar(range(len(top_colors)), top_colors.values)
        axes[0, 1].set_xticks(range(len(top_colors)))
        axes[0, 1].set_xticklabels(top_colors.index, rotation=45, ha='right', fontsize=8)
        axes[0, 1].set_title('Top Colors')
        axes[0, 1].set_ylabel('Count')
        
        # 3. Departments
        dept_counts = self.articles_df['department_name'].value_counts()
        axes[0, 2].pie(dept_counts.values, labels=dept_counts.index, autopct='%1.1f%%')
        axes[0, 2].set_title('Department Distribution')
        
        # 4. Age Distribution
        axes[1, 0].hist(self.customers_df['age'].dropna(), bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        axes[1, 0].set_title('Customer Age Distribution')
        axes[1, 0].set_xlabel('Age')
        axes[1, 0].set_ylabel('Frequency')
        
        # 5. Price Distribution
        axes[1, 1].hist(self.transactions_df['price'], bins=50, alpha=0.7, color='lightgreen', edgecolor='black')
        axes[1, 1].set_title('Price Distribution')
        axes[1, 1].set_xlabel('Price')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].set_xlim(0, self.transactions_df['price'].quantile(0.95))  # Remove outliers for clarity
        
        # 6. Sales by Channel
        channel_counts = self.transactions_df['sales_channel_id'].value_counts()
        axes[1, 2].bar(['Online', 'Store'], channel_counts.values)
        axes[1, 2].set_title('Sales by Channel')
        axes[1, 2].set_ylabel('Transactions')
        
        plt.tight_layout()
        plt.savefig('hm_dataset_analysis.png', dpi=300, bbox_inches='tight')
        print("📊 Visualizations saved as 'hm_dataset_analysis.png'")
        plt.show()
    
    def generate_summary_report(self):
        """Generate comprehensive summary report"""
        articles_stats = self.analyze_articles()
        customers_stats = self.analyze_customers()
        transactions_stats = self.analyze_transactions()
        images_stats = self.analyze_images()
        
        print("\n" + "="*80)
        print("📋 H&M FASHION DATASET SUMMARY REPORT")
        print("="*80)
        
        print(f"""
🏪 DATASET OVERVIEW:
   • Total Products: {articles_stats['total_products']:,}
   • Total Customers: {customers_stats['total_customers']:,} (sampled)
   • Total Transactions: {transactions_stats['total_transactions']:,} (sampled)
   • Estimated Images: {images_stats['estimated_total_images']:,}

📦 PRODUCTS:
   • Categories: {articles_stats['product_categories']}
   • Colors: {articles_stats['colors']}
   • Departments: {articles_stats['departments']}
   • Top Category: {max(articles_stats['top_categories'], key=articles_stats['top_categories'].get)}

👥 CUSTOMERS:
   • Average Age: {customers_stats['avg_age']:.1f} years
   • Age Range: {customers_stats['age_range']} years
   • Active Members: {customers_stats['club_members'].get('ACTIVE', 'N/A')}

🛒 TRANSACTIONS:
   • Date Range: {transactions_stats['date_range']}
   • Average Price: ${transactions_stats['avg_price']:.2f}
   • Price Range: ${transactions_stats['price_range']}

🖼️ IMAGES:
   • Image Directories: {images_stats['image_directories']}
   • Estimated Total Images: {images_stats['estimated_total_images']:,}
   • Format: {images_stats['format']} ({images_stats['standard_size']})
        """)
        
        # Save summary to file
        summary = {
            'articles': articles_stats,
            'customers': customers_stats,
            'transactions': transactions_stats,
            'images': images_stats
        }
        
        return summary
    
    def run_complete_analysis(self):
        """Run the complete EDA analysis"""
        print("🚀 Starting Comprehensive H&M Fashion Dataset Analysis...")
        print("⏱️  This may take a few minutes due to large dataset size...")
        
        # Load data
        self.load_data()
        
        # Generate full report
        summary = self.generate_summary_report()
        
        # Create visualizations
        self.create_visualizations()
        
        print("\n✅ Analysis Complete!")
        print("📊 Check 'hm_dataset_analysis.png' for visualizations")
        
        return summary

if __name__ == "__main__":
    # Run the analysis
    eda = HMFashionEDA()
    results = eda.run_complete_analysis() 