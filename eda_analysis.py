import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

class FashionDatasetEDA:
    """Comprehensive EDA for Fashion Datasets"""
    
    def __init__(self, data_path="data"):
        self.data_path = Path(data_path)
        self.dataframes = {}
        self.analysis_results = {}
        
    def find_and_load_data_files(self):
        """Find and load all data files in the dataset"""
        print("🔍 DISCOVERING DATASET FILES")
        print("=" * 50)
        
        # Find all CSV files
        csv_files = list(self.data_path.rglob("*.csv"))
        json_files = list(self.data_path.rglob("*.json"))
        image_folders = [d for d in self.data_path.rglob("*") if d.is_dir() and any(img_ext in d.name.lower() for img_ext in ['image', 'img', 'photo'])]
        
        print(f"📊 Found {len(csv_files)} CSV files:")
        for csv_file in csv_files:
            print(f"   - {csv_file.name} ({csv_file.stat().st_size / 1024 / 1024:.1f} MB)")
            
        print(f"\n📄 Found {len(json_files)} JSON files:")
        for json_file in json_files:
            print(f"   - {json_file.name} ({json_file.stat().st_size / 1024 / 1024:.1f} MB)")
            
        print(f"\n🖼️ Found {len(image_folders)} image folders:")
        for img_folder in image_folders:
            img_count = len(list(img_folder.glob("*")))
            print(f"   - {img_folder.name} ({img_count} files)")
        
        # Load CSV files
        for csv_file in csv_files:
            try:
                df_name = csv_file.stem.lower()
                print(f"\n📥 Loading {csv_file.name}...")
                
                # Try different encodings
                for encoding in ['utf-8', 'latin-1', 'cp1252']:
                    try:
                        df = pd.read_csv(csv_file, encoding=encoding)
                        self.dataframes[df_name] = df
                        print(f"✅ Loaded {df_name}: {df.shape[0]} rows, {df.shape[1]} columns")
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    print(f"❌ Could not load {csv_file.name} - encoding issues")
                    
            except Exception as e:
                print(f"❌ Error loading {csv_file.name}: {str(e)}")
        
        return self.dataframes
    
    def basic_data_overview(self):
        """Comprehensive overview of all datasets"""
        print("\n📈 COMPREHENSIVE DATA OVERVIEW")
        print("=" * 60)
        
        for name, df in self.dataframes.items():
            print(f"\n🗂️ DATASET: {name.upper()}")
            print("-" * 40)
            print(f"Shape: {df.shape}")
            print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB")
            print(f"Columns: {list(df.columns)}")
            
            # Data types
            print(f"\n📊 Data Types:")
            dtype_counts = df.dtypes.value_counts()
            for dtype, count in dtype_counts.items():
                print(f"   {dtype}: {count} columns")
            
            # Missing values
            missing = df.isnull().sum()
            missing_pct = (missing / len(df)) * 100
            if missing.sum() > 0:
                print(f"\n❌ Missing Values:")
                for col, miss_count in missing[missing > 0].items():
                    print(f"   {col}: {miss_count} ({missing_pct[col]:.1f}%)")
            else:
                print(f"\n✅ No missing values found")
            
            # Duplicates
            duplicates = df.duplicated().sum()
            print(f"\n🔄 Duplicates: {duplicates} rows ({duplicates/len(df)*100:.1f}%)")
            
            # Sample data
            print(f"\n📋 Sample Data:")
            print(df.head(3).to_string())
            
            print("\n" + "="*60)
    
    def analyze_fashion_specific_columns(self):
        """Analyze fashion-specific columns and patterns"""
        print("\n👗 FASHION-SPECIFIC ANALYSIS")
        print("=" * 50)
        
        # Common fashion column patterns
        fashion_patterns = {
            'product': ['product', 'item', 'article'],
            'category': ['category', 'type', 'class', 'department'],
            'color': ['color', 'colour', 'hue'],
            'brand': ['brand', 'manufacturer', 'label'],
            'price': ['price', 'cost', 'amount'],
            'size': ['size', 'dimension'],
            'description': ['description', 'name', 'title'],
            'season': ['season', 'weather'],
            'gender': ['gender', 'sex', 'men', 'women'],
            'material': ['material', 'fabric', 'textile']
        }
        
        for name, df in self.dataframes.items():
            print(f"\n🗂️ ANALYZING: {name.upper()}")
            print("-" * 30)
            
            # Find fashion-related columns
            fashion_cols = {}
            for pattern_name, patterns in fashion_patterns.items():
                matching_cols = []
                for col in df.columns:
                    if any(pattern in col.lower() for pattern in patterns):
                        matching_cols.append(col)
                if matching_cols:
                    fashion_cols[pattern_name] = matching_cols
            
            print("🏷️ Fashion-related columns found:")
            for pattern_name, cols in fashion_cols.items():
                print(f"   {pattern_name}: {cols}")
            
            # Analyze each type of fashion column
            for pattern_name, cols in fashion_cols.items():
                for col in cols:
                    self.analyze_categorical_column(df, col, name)
    
    def analyze_categorical_column(self, df, col, dataset_name):
        """Deep analysis of categorical columns"""
        if col not in df.columns:
            return
            
        print(f"\n🔍 DEEP DIVE: {col} (from {dataset_name})")
        print("-" * 40)
        
        # Basic stats
        unique_count = df[col].nunique()
        total_count = len(df)
        null_count = df[col].isnull().sum()
        
        print(f"Unique values: {unique_count}")
        print(f"Null values: {null_count} ({null_count/total_count*100:.1f}%)")
        
        if unique_count > 0:
            # Value counts
            value_counts = df[col].value_counts()
            print(f"\nTop 10 values:")
            for i, (value, count) in enumerate(value_counts.head(10).items()):
                pct = count / total_count * 100
                print(f"   {i+1}. {value}: {count} ({pct:.1f}%)")
            
            # Check for data quality issues
            if unique_count > total_count * 0.8:
                print(f"⚠️  HIGH CARDINALITY: {unique_count} unique values in {total_count} rows")
            
            # Check for inconsistent formatting
            sample_values = df[col].dropna().astype(str).head(20).tolist()
            formats = set()
            for val in sample_values:
                if val.isupper():
                    formats.add('UPPER')
                elif val.islower():
                    formats.add('lower')
                elif val.istitle():
                    formats.add('Title')
                else:
                    formats.add('Mixed')
            
            if len(formats) > 1:
                print(f"⚠️  INCONSISTENT FORMATTING: {formats}")
            
            # Check for potential encoding issues
            encoding_issues = []
            for val in sample_values:
                if any(char in val for char in ['Ã', 'â€', 'Ã¡', 'Ã©']):
                    encoding_issues.append(val)
            
            if encoding_issues:
                print(f"⚠️  POTENTIAL ENCODING ISSUES: {encoding_issues[:3]}")
    
    def data_quality_assessment(self):
        """Comprehensive data quality assessment"""
        print("\n🔍 DATA QUALITY ASSESSMENT")
        print("=" * 50)
        
        quality_report = {}
        
        for name, df in self.dataframes.items():
            print(f"\n📊 QUALITY REPORT: {name.upper()}")
            print("-" * 30)
            
            report = {
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'missing_data_pct': (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
                'duplicate_rows': df.duplicated().sum(),
                'empty_strings': 0,
                'data_type_issues': [],
                'outliers': {},
                'consistency_issues': []
            }
            
            # Check for empty strings
            for col in df.select_dtypes(include=['object']).columns:
                empty_strings = (df[col] == '').sum() + (df[col] == ' ').sum()
                report['empty_strings'] += empty_strings
            
            # Check data type consistency
            for col in df.columns:
                if df[col].dtype == 'object':
                    # Check if numeric data is stored as string
                    sample_non_null = df[col].dropna().head(100)
                    numeric_count = 0
                    for val in sample_non_null:
                        try:
                            float(str(val).replace(',', '').replace('$', ''))
                            numeric_count += 1
                        except:
                            pass
                    
                    if numeric_count > len(sample_non_null) * 0.8:
                        report['data_type_issues'].append(f"{col}: likely numeric data stored as text")
            
            # Check for outliers in numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                outliers = df[(df[col] < Q1 - 1.5*IQR) | (df[col] > Q3 + 1.5*IQR)][col].count()
                if outliers > 0:
                    report['outliers'][col] = outliers
            
            quality_report[name] = report
            
            # Print quality summary
            print(f"✅ Total rows: {report['total_rows']:,}")
            print(f"✅ Total columns: {report['total_columns']}")
            print(f"📊 Missing data: {report['missing_data_pct']:.1f}%")
            print(f"🔄 Duplicate rows: {report['duplicate_rows']:,}")
            print(f"📝 Empty strings: {report['empty_strings']:,}")
            
            if report['data_type_issues']:
                print(f"⚠️  Data type issues:")
                for issue in report['data_type_issues']:
                    print(f"   - {issue}")
            
            if report['outliers']:
                print(f"📈 Outliers detected:")
                for col, count in report['outliers'].items():
                    print(f"   - {col}: {count} outliers")
        
        self.analysis_results['quality_report'] = quality_report
        return quality_report
    
    def identify_key_columns_for_wardrobe_app(self):
        """Identify which columns are most relevant for our wardrobe application"""
        print("\n🎯 COLUMNS RELEVANT FOR WARDROBE APPLICATION")
        print("=" * 60)
        
        # Required fields for our application
        required_fields = {
            'product_id': ['id', 'product_id', 'item_id', 'article_id'],
            'product_name': ['name', 'product_name', 'title', 'description', 'prod_name'],
            'category': ['category', 'product_type', 'article_type', 'department', 'section'],
            'color': ['color', 'colour', 'main_color', 'perceived_colour_master_name'],
            'brand': ['brand', 'brand_name', 'manufacturer'],
            'price': ['price', 'cost', 'amount', 'retail_price'],
            'description': ['description', 'detail_desc', 'product_description'],
            'image': ['image', 'image_url', 'photo', 'img_url']
        }
        
        mapping_results = {}
        
        for name, df in self.dataframes.items():
            print(f"\n🗂️ MAPPING FOR: {name.upper()}")
            print("-" * 30)
            
            mappings = {}
            available_columns = [col.lower() for col in df.columns]
            
            for required_field, possible_names in required_fields.items():
                matches = []
                for possible_name in possible_names:
                    for col in df.columns:
                        if possible_name in col.lower():
                            matches.append(col)
                
                if matches:
                    mappings[required_field] = matches[0]  # Take first match
                    print(f"✅ {required_field}: {matches[0]}")
                    if len(matches) > 1:
                        print(f"   📝 Other options: {matches[1:]}")
                else:
                    mappings[required_field] = None
                    print(f"❌ {required_field}: NOT FOUND")
            
            mapping_results[name] = mappings
            
            # Check data completeness for mapped columns
            print(f"\n📊 Data Completeness:")
            for field, col in mappings.items():
                if col:
                    null_pct = df[col].isnull().sum() / len(df) * 100
                    unique_vals = df[col].nunique()
                    print(f"   {field} ({col}): {null_pct:.1f}% missing, {unique_vals} unique values")
        
        self.analysis_results['column_mappings'] = mapping_results
        return mapping_results
    
    def generate_data_processing_recommendations(self):
        """Generate specific recommendations for data processing"""
        print("\n💡 DATA PROCESSING RECOMMENDATIONS")
        print("=" * 60)
        
        recommendations = []
        
        for name, df in self.dataframes.items():
            print(f"\n🗂️ RECOMMENDATIONS FOR: {name.upper()}")
            print("-" * 30)
            
            # Check missing data
            missing_pct = df.isnull().sum() / len(df) * 100
            high_missing = missing_pct[missing_pct > 50]
            
            if len(high_missing) > 0:
                print("❗ HIGH MISSING DATA:")
                for col, pct in high_missing.items():
                    print(f"   - Consider dropping {col} ({pct:.1f}% missing)")
                    recommendations.append(f"Drop column '{col}' from {name} (too much missing data)")
            
            # Check for columns with too many unique values
            for col in df.select_dtypes(include=['object']).columns:
                unique_pct = df[col].nunique() / len(df) * 100
                if unique_pct > 80:
                    print(f"⚠️  {col}: {unique_pct:.1f}% unique values - possibly an ID field")
                    recommendations.append(f"Investigate '{col}' in {name} - might be ID field or need normalization")
            
            # Check for potential category columns
            for col in df.select_dtypes(include=['object']).columns:
                unique_count = df[col].nunique()
                if 2 <= unique_count <= 50:
                    print(f"✅ {col}: Good categorical variable ({unique_count} categories)")
                elif unique_count > 50:
                    top_categories = df[col].value_counts().head(20)
                    if top_categories.sum() / len(df) > 0.8:
                        print(f"💡 {col}: Consider keeping top 20 categories (cover 80%+ of data)")
                        recommendations.append(f"For '{col}' in {name}, consider keeping only top categories")
            
            # Check numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if df[col].min() < 0 and 'price' in col.lower():
                    print(f"❗ {col}: Has negative values - check for data errors")
                    recommendations.append(f"Investigate negative values in '{col}' from {name}")
        
        self.analysis_results['recommendations'] = recommendations
        return recommendations
    
    def create_sample_processed_data(self):
        """Create a sample of properly processed data"""
        print("\n🔧 CREATING SAMPLE PROCESSED DATA")
        print("=" * 50)
        
        # Find the best dataset for our wardrobe application
        best_dataset = None
        best_score = 0
        
        for name, mappings in self.analysis_results.get('column_mappings', {}).items():
            score = sum(1 for mapping in mappings.values() if mapping is not None)
            print(f"{name}: {score}/8 required fields found")
            if score > best_score:
                best_score = score
                best_dataset = name
        
        if not best_dataset:
            print("❌ No suitable dataset found for processing")
            return None
        
        print(f"\n✅ Using {best_dataset} as primary dataset")
        df = self.dataframes[best_dataset]
        mappings = self.analysis_results['column_mappings'][best_dataset]
        
        # Create processed sample
        processed_items = []
        sample_size = min(100, len(df))
        sample_df = df.sample(n=sample_size, random_state=42)
        
        for idx, row in sample_df.iterrows():
            item = {
                'id': idx,
                'original_data': dict(row),
                'processed_data': {}
            }
            
            # Map fields
            for our_field, their_field in mappings.items():
                if their_field and their_field in row:
                    value = row[their_field]
                    if pd.notna(value):
                        item['processed_data'][our_field] = str(value)
                    else:
                        item['processed_data'][our_field] = None
                else:
                    item['processed_data'][our_field] = None
            
            processed_items.append(item)
        
        # Save sample
        output_file = self.data_path / "sample_processed_data.json"
        with open(output_file, 'w') as f:
            json.dump(processed_items, f, indent=2)
        
        print(f"💾 Sample processed data saved to: {output_file}")
        return processed_items
    
    def run_complete_analysis(self):
        """Run the complete EDA analysis"""
        print("🚀 STARTING COMPREHENSIVE FASHION DATASET EDA")
        print("=" * 70)
        
        # Step 1: Discover and load data
        self.find_and_load_data_files()
        
        if not self.dataframes:
            print("❌ No data files found or loaded successfully")
            return
        
        # Step 2: Basic overview
        self.basic_data_overview()
        
        # Step 3: Fashion-specific analysis
        self.analyze_fashion_specific_columns()
        
        # Step 4: Data quality assessment
        self.data_quality_assessment()
        
        # Step 5: Identify relevant columns
        self.identify_key_columns_for_wardrobe_app()
        
        # Step 6: Generate recommendations
        self.generate_data_processing_recommendations()
        
        # Step 7: Create sample processed data
        self.create_sample_processed_data()
        
        print("\n🎉 EDA ANALYSIS COMPLETE!")
        print("=" * 50)
        print("Check the generated files and recommendations above.")
        print("Next steps:")
        print("1. Review the column mappings")
        print("2. Check data quality issues")
        print("3. Update data_processor.py based on findings")

def main():
    """Run the EDA analysis"""
    eda = FashionDatasetEDA()
    eda.run_complete_analysis()

if __name__ == "__main__":
    main() 