import os
import sys
import json
import pandas as pd
import subprocess
from pathlib import Path
from decouple import Config, RepositoryEnv
import kagglehub

def setup_kaggle_from_env():
    """
    Setup Kaggle API credentials from .env file
    """
    env_file = Path(".env")
    
    if not env_file.exists():
        print("🔑 KAGGLE API SETUP REQUIRED")
        print("=" * 50)
        print("Please create a .env file with your Kaggle credentials:")
        print()
        print("1. Go to https://www.kaggle.com/account")
        print("2. Click 'Create New API Token'")
        print("3. Download the kaggle.json file")
        print("4. Open the kaggle.json file and copy the username and key")
        print("5. Create a .env file in this directory with:")
        print("   KAGGLE_USERNAME=your_username")
        print("   KAGGLE_KEY=your_key")
        print("=" * 50)
        
        # Create sample .env file
        sample_env = """# Kaggle API Credentials
# Get these from https://www.kaggle.com/account -> Create New API Token
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key_here

# Optional: Other API keys for affiliate services
# AMAZON_API_KEY=your_amazon_key
# SHAREASALE_API_KEY=your_shareasale_key
"""
        
        with open(".env.example", "w") as f:
            f.write(sample_env)
        
        print(f"📝 Created .env.example file as a template")
        print("   Copy it to .env and add your actual credentials")
        return False
    
    try:
        # Load environment variables
        config = Config(RepositoryEnv('.env'))
        
        kaggle_username = config.get('KAGGLE_USERNAME', default=None)
        kaggle_key = config.get('KAGGLE_KEY', default=None)
        
        if not kaggle_username or not kaggle_key:
            print("❌ KAGGLE_USERNAME or KAGGLE_KEY missing from .env file")
            return False
        
        if kaggle_username == 'your_kaggle_username' or kaggle_key == 'your_kaggle_key_here':
            print("❌ Please update the .env file with your actual Kaggle credentials")
            return False
        
        # Set environment variables for kaggle API
        os.environ['KAGGLE_USERNAME'] = kaggle_username
        os.environ['KAGGLE_KEY'] = kaggle_key
        
        print("✅ Kaggle API credentials loaded from .env file!")
        return True
        
    except Exception as e:
        print(f"❌ Error loading .env file: {e}")
        return False

def test_kaggle_connection():
    """Test if Kaggle API connection works"""
    try:
        print("🔧 Testing Kaggle API connection...")
        result = subprocess.run([
            "kaggle", "datasets", "list", "--max-size", "1"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Kaggle API connection successful!")
            return True
        else:
            print(f"❌ Kaggle API test failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Kaggle API connection timeout")
        return False
    except Exception as e:
        print(f"❌ Error testing Kaggle API: {e}")
        return False

def download_fashion_dataset():
    """Download the Fashion Product Images Dataset from Kaggle"""
    try:
        print("📥 Downloading Fashion Product Images Dataset...")
        print("   This may take a few minutes...")
        
        # Create data directory
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        # Download the dataset
        path = kagglehub.dataset_download("odins0n/hm512x512")

        print("Path to dataset files:", path)
        
        if path:
            print("✅ Dataset downloaded successfully!")
            return True
        else:
            print(f"❌ Error downloading dataset: {result.stderr}")
            # Try alternative dataset if first one fails
            print("🔄 Trying alternative fashion dataset...")
            
            result2 = subprocess.run([
                "kaggle", "datasets", "download", "-d", "shivamb/fashion-clothing-products-catalog", 
                "-p", "data", "--unzip"
            ], capture_output=True, text=True)
            
            if result2.returncode == 0:
                print("✅ Alternative dataset downloaded successfully!")
                return True
            else:
                print(f"❌ Alternative dataset also failed: {result2.stderr}")
                return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def explore_dataset():
    """Explore the downloaded dataset"""
    try:
        data_dir = Path("data")
        
        # Look for CSV files
        csv_files = list(data_dir.rglob("*.csv"))
        
        if not csv_files:
            print("❌ No CSV files found in dataset")
            return None
        
        print(f"📊 Found {len(csv_files)} CSV files:")
        for csv_file in csv_files:
            print(f"   - {csv_file}")
        
        # Use the first CSV file or look for styles.csv
        styles_file = None
        for csv_file in csv_files:
            if "styles" in csv_file.name.lower():
                styles_file = csv_file
                break
        
        if not styles_file:
            styles_file = csv_files[0]
        
        print(f"📊 Loading dataset from: {styles_file}")
        df = pd.read_csv(styles_file)
        
        print("\n📈 DATASET OVERVIEW")
        print("=" * 50)
        print(f"Total items: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        print(f"Shape: {df.shape}")
        
        # Show sample data
        print("\n📋 SAMPLE DATA")
        print("=" * 50)
        print(df.head())
        
        # Show unique categories
        if 'articleType' in df.columns:
            print(f"\n🏷️ UNIQUE ARTICLE TYPES ({df['articleType'].nunique()})")
            print("=" * 50)
            article_counts = df['articleType'].value_counts().head(10)
            for article, count in article_counts.items():
                print(f"{article}: {count}")
        
        if 'masterCategory' in df.columns:
            print(f"\n📦 MASTER CATEGORIES ({df['masterCategory'].nunique()})")
            print("=" * 50)
            master_counts = df['masterCategory'].value_counts()
            for category, count in master_counts.items():
                print(f"{category}: {count}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error exploring dataset: {e}")
        return None

def create_sample_dataset(df, sample_size=500):
    """Create a sample dataset for testing"""
    try:
        if df is None:
            print("❌ No dataset to sample from")
            return None
            
        print(f"\n📊 Creating sample dataset with {sample_size} items...")
        
        # Sample the dataset, ensuring we get a good mix of categories
        if 'articleType' in df.columns:
            # Stratified sampling to get diverse categories
            sample_df = df.groupby('articleType').apply(
                lambda x: x.sample(min(len(x), max(1, sample_size // df['articleType'].nunique())))
            ).reset_index(drop=True)
            
            # If we don't have enough items, add more randomly
            if len(sample_df) < sample_size:
                remaining = sample_size - len(sample_df)
                additional = df.drop(sample_df.index).sample(min(remaining, len(df) - len(sample_df)))
                sample_df = pd.concat([sample_df, additional]).reset_index(drop=True)
        else:
            sample_df = df.sample(n=min(sample_size, len(df)), random_state=42)
        
        # Save sample dataset
        sample_file = "data/fashion_sample.csv"
        sample_df.to_csv(sample_file, index=False)
        print(f"✅ Sample dataset saved to: {sample_file}")
        
        # Show sample statistics
        if 'articleType' in sample_df.columns:
            print(f"\n📊 Sample dataset categories:")
            sample_counts = sample_df['articleType'].value_counts().head(10)
            for article, count in sample_counts.items():
                print(f"   {article}: {count}")
        
        return sample_df
        
    except Exception as e:
        print(f"❌ Error creating sample dataset: {e}")
        return None

def main():
    print("🚀 FASHION DATASET SETUP WITH ENV CREDENTIALS")
    print("=" * 60)
    
    # Step 1: Setup Kaggle credentials from .env
    if not setup_kaggle_from_env():
        sys.exit(1)
    
    # Step 2: Test Kaggle connection
    if not test_kaggle_connection():
        print("❌ Failed to connect to Kaggle API. Please check your credentials.")
        sys.exit(1)
    
    # Step 3: Download dataset
    if not download_fashion_dataset():
        print("❌ Failed to download dataset. You can continue with sample data.")
        print("   Run: python create_sample_data.py")
        sys.exit(1)
    
    # Step 4: Explore dataset
    df = explore_dataset()
    
    # Step 5: Create sample dataset
    sample_df = create_sample_dataset(df)
    
    print("\n🎉 SETUP COMPLETE!")
    print("=" * 50)
    print("✅ Kaggle API configured from .env")
    print("✅ Fashion dataset downloaded")
    print("✅ Dataset explored and analyzed")
    print("✅ Sample dataset created")
    print("\nNext steps:")
    print("1. Run the data processor: python data_processor.py")
    print("2. Start the main application: python main.py")
    print("3. Check the data directory for downloaded files")

if __name__ == "__main__":
    main() 