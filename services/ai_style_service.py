import os
import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime

# For now, we'll use a simple rule-based approach
# Later, you can integrate with TensorFlow/PyTorch models or cloud AI services

class AIStyleService:
    def __init__(self):
        self.color_ranges = {
            'red': [(0, 50, 50), (10, 255, 255), (160, 50, 50), (180, 255, 255)],
            'blue': [(100, 50, 50), (130, 255, 255)],
            'green': [(40, 50, 50), (80, 255, 255)],
            'yellow': [(20, 50, 50), (40, 255, 255)],
            'purple': [(130, 50, 50), (160, 255, 255)],
            'orange': [(10, 50, 50), (25, 255, 255)],
            'black': [(0, 0, 0), (180, 255, 30)],
            'white': [(0, 0, 200), (180, 20, 255)],
            'gray': [(0, 0, 50), (180, 20, 200)],
            'brown': [(8, 50, 20), (20, 255, 200)]
        }
        
        self.category_keywords = {
            'shirt': ['shirt', 'blouse', 'top', 'tee', 't-shirt'],
            'pants': ['pants', 'trousers', 'jeans', 'slacks'],
            'dress': ['dress', 'gown', 'frock'],
            'jacket': ['jacket', 'blazer', 'coat', 'cardigan'],
            'shoes': ['shoes', 'sneakers', 'boots', 'sandals', 'heels'],
            'shorts': ['shorts', 'bermuda'],
            'skirt': ['skirt', 'mini', 'maxi'],
            'hoodie': ['hoodie', 'sweatshirt', 'pullover']
        }
        
        self.style_attributes = {
            'casual': ['relaxed', 'comfortable', 'everyday', 'laid-back'],
            'formal': ['business', 'professional', 'elegant', 'sophisticated'],
            'trendy': ['fashionable', 'modern', 'stylish', 'contemporary'],
            'classic': ['timeless', 'traditional', 'conservative', 'standard'],
            'bohemian': ['boho', 'artistic', 'free-spirited', 'eclectic'],
            'sporty': ['athletic', 'active', 'performance', 'gym']
        }

    async def analyze_clothing_image(self, image_path: str) -> Dict:
        """
        Analyze an uploaded clothing image and extract attributes
        """
        try:
            # Load and process image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Could not load image")
            
            # Convert to RGB for PIL
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
            
            # Analyze colors
            dominant_colors = self._extract_dominant_colors(image)
            
            # Detect patterns (simple approach)
            patterns = self._detect_patterns(image)
            
            # For now, we'll use simple heuristics
            # In production, you'd use a trained CNN model
            analysis_result = {
                'dominant_colors': dominant_colors,
                'detected_patterns': patterns,
                'style_attributes': self._infer_style_attributes(dominant_colors, patterns),
                'season_suitability': self._infer_season(dominant_colors),
                'occasion_tags': self._infer_occasions(dominant_colors, patterns),
                'confidence_score': 0.75,  # Placeholder
                'processing_time': 1.2,    # Placeholder
                'model_version': 'basic_v1.0'
            }
            
            return analysis_result
            
        except Exception as e:
            return {
                'error': str(e),
                'confidence_score': 0.0,
                'processing_time': 0.0
            }

    def _extract_dominant_colors(self, image: np.ndarray) -> List[str]:
        """Extract dominant colors from image"""
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        detected_colors = []
        
        for color_name, ranges in self.color_ranges.items():
            mask = None
            for color_range in ranges if isinstance(ranges[0], tuple) else [ranges]:
                if len(ranges) == 4:  # Handle red color (wraps around hue)
                    mask1 = cv2.inRange(hsv, ranges[0], ranges[1])
                    mask2 = cv2.inRange(hsv, ranges[2], ranges[3])
                    current_mask = cv2.bitwise_or(mask1, mask2)
                else:
                    current_mask = cv2.inRange(hsv, ranges[0], ranges[1])
                
                if mask is None:
                    mask = current_mask
                else:
                    mask = cv2.bitwise_or(mask, current_mask)
            
            # Calculate percentage of image that is this color
            color_percentage = np.sum(mask > 0) / (image.shape[0] * image.shape[1])
            
            if color_percentage > 0.05:  # If color covers more than 5% of image
                detected_colors.append((color_name, color_percentage))
        
        # Sort by percentage and return top colors
        detected_colors.sort(key=lambda x: x[1], reverse=True)
        return [color[0] for color in detected_colors[:3]]

    def _detect_patterns(self, image: np.ndarray) -> List[str]:
        """Detect patterns in clothing"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        patterns = []
        
        # Detect stripes using line detection
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, 
                               minLineLength=50, maxLineGap=10)
        
        if lines is not None and len(lines) > 10:
            # Check if lines are mostly horizontal or vertical
            horizontal_lines = sum(1 for line in lines 
                                 if abs(line[0][1] - line[0][3]) < 20)
            vertical_lines = sum(1 for line in lines 
                               if abs(line[0][0] - line[0][2]) < 20)
            
            if horizontal_lines > len(lines) * 0.6:
                patterns.append('horizontal_stripes')
            elif vertical_lines > len(lines) * 0.6:
                patterns.append('vertical_stripes')
            elif len(lines) > 20:
                patterns.append('striped')
        
        # Detect dots/circles using contour detection
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        circular_contours = [c for c in contours 
                           if cv2.contourArea(c) > 100 and self._is_circular(c)]
        
        if len(circular_contours) > 5:
            patterns.append('polka_dots')
        
        # If no specific pattern detected, assume solid
        if not patterns:
            patterns.append('solid')
        
        return patterns

    def _is_circular(self, contour) -> bool:
        """Check if a contour is approximately circular"""
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            return False
        circularity = 4 * np.pi * area / (perimeter ** 2)
        return 0.7 < circularity < 1.3

    def _infer_style_attributes(self, colors: List[str], patterns: List[str]) -> List[str]:
        """Infer style attributes based on colors and patterns"""
        attributes = []
        
        # Color-based style inference
        if any(color in ['black', 'white', 'gray'] for color in colors):
            attributes.extend(['classic', 'formal'])
        
        if any(color in ['red', 'orange', 'yellow'] for color in colors):
            attributes.append('trendy')
        
        if 'brown' in colors:
            attributes.append('bohemian')
        
        # Pattern-based style inference
        if 'solid' in patterns:
            attributes.extend(['classic', 'formal'])
        
        if any(pattern in ['polka_dots', 'striped'] for pattern in patterns):
            attributes.append('trendy')
        
        return list(set(attributes))  # Remove duplicates

    def _infer_season(self, colors: List[str]) -> List[str]:
        """Infer suitable seasons based on colors"""
        seasons = []
        
        # Light colors for spring/summer
        if any(color in ['white', 'yellow', 'light_blue'] for color in colors):
            seasons.extend(['spring', 'summer'])
        
        # Dark colors for fall/winter
        if any(color in ['black', 'brown', 'gray'] for color in colors):
            seasons.extend(['fall', 'winter'])
        
        # Bright colors for summer
        if any(color in ['red', 'orange', 'green'] for color in colors):
            seasons.append('summer')
        
        return seasons if seasons else ['all_seasons']

    def _infer_occasions(self, colors: List[str], patterns: List[str]) -> List[str]:
        """Infer suitable occasions based on colors and patterns"""
        occasions = ['casual']  # Default
        
        # Formal occasions
        if any(color in ['black', 'white', 'gray'] for color in colors) and 'solid' in patterns:
            occasions.extend(['formal', 'business'])
        
        # Party/social occasions
        if any(color in ['red', 'purple', 'gold'] for color in colors):
            occasions.append('party')
        
        return list(set(occasions))

    async def generate_outfit_recommendations(self, user_items: List[Dict], 
                                            user_preferences: Dict) -> List[Dict]:
        """
        Generate sophisticated outfit combinations from user's wardrobe
        """
        outfits = []
        
        # Group items by category with better categorization
        items_by_category = self._categorize_items_advanced(user_items)
        
        # Enhanced outfit generation strategies
        outfit_strategies = [
            self._create_casual_outfits,
            self._create_business_outfits,
            self._create_date_outfits,
            self._create_party_outfits,
            self._create_layered_outfits,
            self._create_seasonal_outfits
        ]
        
        # Generate outfits for each strategy
        for strategy in outfit_strategies:
            try:
                strategy_outfits = await strategy(items_by_category, user_preferences)
                outfits.extend(strategy_outfits)
            except Exception as e:
                print(f"Error in outfit strategy: {e}")
                continue
        
        # Remove duplicates and enhance outfits
        unique_outfits = self._remove_duplicate_outfits(outfits)
        enhanced_outfits = self._enhance_outfits_with_scoring(unique_outfits)
        
        # Sort by style score and return top outfits
        enhanced_outfits.sort(key=lambda x: x['style_score'], reverse=True)
        
        # Ensure variety in occasions and styles
        final_outfits = self._ensure_outfit_variety(enhanced_outfits)
        
        return final_outfits[:15]  # Return top 15 diverse outfits

    def _categorize_items_advanced(self, user_items: List[Dict]) -> Dict:
        """Advanced categorization with better category mapping"""
        categories = {
            'tops': [],
            'bottoms': [],
            'dresses': [],
            'outerwear': [],
            'shoes': [],
            'accessories': [],
            'undergarments': []
        }
        
        # Category mapping with more comprehensive coverage
        category_mapping = {
            'tops': ['shirt', 'blouse', 'top', 'tee', 't-shirt', 'tank', 'camisole', 'sweater', 'pullover', 'hoodie', 'cardigan', 'vest', 'polo'],
            'bottoms': ['pants', 'trousers', 'jeans', 'shorts', 'skirt', 'leggings', 'joggers', 'chinos', 'slacks'],
            'dresses': ['dress', 'gown', 'jumpsuit', 'romper', 'overall'],
            'outerwear': ['jacket', 'blazer', 'coat', 'bomber', 'denim jacket', 'leather jacket', 'windbreaker', 'parka'],
            'shoes': ['shoes', 'sneakers', 'boots', 'sandals', 'heels', 'flats', 'loafers', 'oxfords', 'pumps', 'ankle boots'],
            'accessories': ['belt', 'hat', 'cap', 'scarf', 'bag', 'purse', 'necklace', 'bracelet', 'watch', 'sunglasses'],
            'undergarments': ['bra', 'underwear', 'socks', 'tights', 'stockings']
        }
        
        for item in user_items:
            item_category = item.get('category', '').lower()
            item_name = item.get('name', '').lower()
            
            categorized = False
            for main_category, sub_categories in category_mapping.items():
                if any(sub_cat in item_category or sub_cat in item_name for sub_cat in sub_categories):
                    categories[main_category].append(item)
                    categorized = True
                    break
            
            # If not categorized, try to infer from name or put in accessories
            if not categorized:
                categories['accessories'].append(item)
        
        return categories
    
    async def _create_casual_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create casual outfit combinations"""
        casual_outfits = []
        
        tops = items_by_category.get('tops', [])
        bottoms = items_by_category.get('bottoms', [])
        shoes = items_by_category.get('shoes', [])
        outerwear = items_by_category.get('outerwear', [])
        
        # Casual outfit combinations
        for top in tops:
            for bottom in bottoms:
                if self._is_casual_combination(top, bottom) and self._colors_match_advanced(top['color'], bottom['color']):
                    outfit_items = [top, bottom]
                    
                    # Add appropriate shoes
                    casual_shoes = [shoe for shoe in shoes if self._is_casual_shoe(shoe)]
                    if casual_shoes:
                        best_shoe = self._find_best_matching_item(outfit_items, casual_shoes)
                        if best_shoe:
                            outfit_items.append(best_shoe)
                    
                    # Add casual outerwear if weather appropriate
                    if outerwear and preferences.get('season') in ['fall', 'winter', 'spring']:
                        casual_outerwear = [outer for outer in outerwear if self._is_casual_outerwear(outer)]
                        if casual_outerwear:
                            best_outer = self._find_best_matching_item(outfit_items, casual_outerwear)
                            if best_outer:
                                outfit_items.append(best_outer)
                    
                    casual_outfits.append({
                        'items': outfit_items,
                        'occasion': 'casual',
                        'style_tags': ['relaxed', 'comfortable', 'everyday'],
                        'confidence': 0.8
                    })
        
        return casual_outfits
    
    async def _create_business_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create business/professional outfit combinations"""
        business_outfits = []
        
        tops = items_by_category.get('tops', [])
        bottoms = items_by_category.get('bottoms', [])
        shoes = items_by_category.get('shoes', [])
        outerwear = items_by_category.get('outerwear', [])
        dresses = items_by_category.get('dresses', [])
        
        # Business dress combinations
        for dress in dresses:
            if self._is_business_appropriate(dress):
                outfit_items = [dress]
                
                # Add business shoes
                business_shoes = [shoe for shoe in shoes if self._is_business_shoe(shoe)]
                if business_shoes:
                    best_shoe = self._find_best_matching_item(outfit_items, business_shoes)
                    if best_shoe:
                        outfit_items.append(best_shoe)
                
                # Add blazer or jacket
                business_outerwear = [outer for outer in outerwear if self._is_business_outerwear(outer)]
                if business_outerwear:
                    best_outer = self._find_best_matching_item(outfit_items, business_outerwear)
                    if best_outer:
                        outfit_items.append(best_outer)
                
                business_outfits.append({
                    'items': outfit_items,
                    'occasion': 'business',
                    'style_tags': ['professional', 'elegant', 'sophisticated'],
                    'confidence': 0.9
                })
        
        # Business separates combinations
        for top in tops:
            if self._is_business_appropriate(top):
                for bottom in bottoms:
                    if self._is_business_appropriate(bottom) and self._colors_match_advanced(top['color'], bottom['color']):
                        outfit_items = [top, bottom]
                        
                        # Add business shoes
                        business_shoes = [shoe for shoe in shoes if self._is_business_shoe(shoe)]
                        if business_shoes:
                            best_shoe = self._find_best_matching_item(outfit_items, business_shoes)
                            if best_shoe:
                                outfit_items.append(best_shoe)
                        
                        business_outfits.append({
                            'items': outfit_items,
                            'occasion': 'business',
                            'style_tags': ['professional', 'polished', 'work-appropriate'],
                            'confidence': 0.85
                        })
        
        return business_outfits
    
    async def _create_date_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create date/romantic outfit combinations"""
        date_outfits = []
        
        tops = items_by_category.get('tops', [])
        bottoms = items_by_category.get('bottoms', [])
        dresses = items_by_category.get('dresses', [])
        shoes = items_by_category.get('shoes', [])
        
        # Date dresses
        for dress in dresses:
            if self._is_date_appropriate(dress):
                outfit_items = [dress]
                
                # Add dressy shoes
                dressy_shoes = [shoe for shoe in shoes if self._is_dressy_shoe(shoe)]
                if dressy_shoes:
                    best_shoe = self._find_best_matching_item(outfit_items, dressy_shoes)
                    if best_shoe:
                        outfit_items.append(best_shoe)
                
                date_outfits.append({
                    'items': outfit_items,
                    'occasion': 'date',
                    'style_tags': ['romantic', 'feminine', 'attractive'],
                    'confidence': 0.9
                })
        
        # Date separates
        for top in tops:
            if self._is_date_appropriate(top):
                for bottom in bottoms:
                    if self._is_date_appropriate(bottom) and self._creates_attractive_silhouette(top, bottom):
                        outfit_items = [top, bottom]
                        
                        # Add appropriate shoes
                        dressy_shoes = [shoe for shoe in shoes if self._is_dressy_shoe(shoe)]
                        if dressy_shoes:
                            best_shoe = self._find_best_matching_item(outfit_items, dressy_shoes)
                            if best_shoe:
                                outfit_items.append(best_shoe)
                        
                        date_outfits.append({
                            'items': outfit_items,
                            'occasion': 'date',
                            'style_tags': ['stylish', 'put-together', 'flirty'],
                            'confidence': 0.8
                        })
        
        return date_outfits
    
    async def _create_party_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create party/evening outfit combinations"""
        party_outfits = []
        
        tops = items_by_category.get('tops', [])
        bottoms = items_by_category.get('bottoms', [])
        dresses = items_by_category.get('dresses', [])
        shoes = items_by_category.get('shoes', [])
        outerwear = items_by_category.get('outerwear', [])
        
        # Party dresses
        for dress in dresses:
            if self._is_party_appropriate(dress):
                outfit_items = [dress]
                
                # Add party shoes
                party_shoes = [shoe for shoe in shoes if self._is_party_shoe(shoe)]
                if party_shoes:
                    best_shoe = self._find_best_matching_item(outfit_items, party_shoes)
                    if best_shoe:
                        outfit_items.append(best_shoe)
                
                # Add evening outerwear if needed
                if outerwear:
                    evening_outerwear = [outer for outer in outerwear if self._is_evening_outerwear(outer)]
                    if evening_outerwear:
                        best_outer = self._find_best_matching_item(outfit_items, evening_outerwear)
                        if best_outer:
                            outfit_items.append(best_outer)
                
                party_outfits.append({
                    'items': outfit_items,
                    'occasion': 'party',
                    'style_tags': ['glamorous', 'fun', 'statement'],
                    'confidence': 0.9
                })
        
        return party_outfits
    
    async def _create_layered_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create layered outfit combinations for cooler weather"""
        layered_outfits = []
        
        if preferences.get('season') not in ['fall', 'winter', 'spring']:
            return layered_outfits
        
        tops = items_by_category.get('tops', [])
        bottoms = items_by_category.get('bottoms', [])
        outerwear = items_by_category.get('outerwear', [])
        shoes = items_by_category.get('shoes', [])
        
        # Create layered combinations
        for base_top in tops:
            for outer in outerwear:
                if self._is_good_layering_combination(base_top, outer):
                    for bottom in bottoms:
                        if self._colors_work_for_layering([base_top['color'], outer['color'], bottom['color']]):
                            outfit_items = [base_top, outer, bottom]
                            
                            # Add appropriate shoes
                            weather_shoes = [shoe for shoe in shoes if self._is_weather_appropriate_shoe(shoe, preferences.get('season', 'fall'))]
                            if weather_shoes:
                                best_shoe = self._find_best_matching_item(outfit_items, weather_shoes)
                                if best_shoe:
                                    outfit_items.append(best_shoe)
                            
                            layered_outfits.append({
                                'items': outfit_items,
                                'occasion': 'casual',
                                'style_tags': ['layered', 'weather-appropriate', 'cozy'],
                                'confidence': 0.75,
                                'season': preferences.get('season', 'fall')
                            })
        
        return layered_outfits
    
    async def _create_seasonal_outfits(self, items_by_category: Dict, preferences: Dict) -> List[Dict]:
        """Create season-specific outfit combinations"""
        seasonal_outfits = []
        season = preferences.get('season', 'all_seasons')
        
        if season == 'all_seasons':
            return seasonal_outfits
        
        # Filter items by season appropriateness
        seasonal_items = {}
        for category, items in items_by_category.items():
            seasonal_items[category] = [item for item in items if self._is_season_appropriate(item, season)]
        
        # Create season-specific combinations
        if season == 'summer':
            seasonal_outfits.extend(await self._create_summer_outfits(seasonal_items))
        elif season == 'winter':
            seasonal_outfits.extend(await self._create_winter_outfits(seasonal_items))
        elif season == 'spring':
            seasonal_outfits.extend(await self._create_spring_outfits(seasonal_items))
        elif season == 'fall':
            seasonal_outfits.extend(await self._create_fall_outfits(seasonal_items))
        
        return seasonal_outfits
    
    async def _create_summer_outfits(self, seasonal_items: Dict) -> List[Dict]:
        """Create summer-specific outfits"""
        summer_outfits = []
        
        tops = seasonal_items.get('tops', [])
        bottoms = seasonal_items.get('bottoms', [])
        dresses = seasonal_items.get('dresses', [])
        shoes = seasonal_items.get('shoes', [])
        
        # Summer dresses
        for dress in dresses:
            outfit_items = [dress]
            
            # Add summer shoes
            summer_shoes = [shoe for shoe in shoes if self._is_summer_shoe(shoe)]
            if summer_shoes:
                best_shoe = self._find_best_matching_item(outfit_items, summer_shoes)
                if best_shoe:
                    outfit_items.append(best_shoe)
            
            summer_outfits.append({
                'items': outfit_items,
                'occasion': 'casual',
                'style_tags': ['breezy', 'light', 'summer-ready'],
                'confidence': 0.8,
                'season': 'summer'
            })
        
        # Summer separates
        for top in tops:
            for bottom in bottoms:
                if self._is_cool_combination(top, bottom):
                    outfit_items = [top, bottom]
                    
                    # Add summer shoes
                    summer_shoes = [shoe for shoe in shoes if self._is_summer_shoe(shoe)]
                    if summer_shoes:
                        best_shoe = self._find_best_matching_item(outfit_items, summer_shoes)
                        if best_shoe:
                            outfit_items.append(best_shoe)
                    
                    summer_outfits.append({
                        'items': outfit_items,
                        'occasion': 'casual',
                        'style_tags': ['cool', 'comfortable', 'sunny-day'],
                        'confidence': 0.75,
                        'season': 'summer'
                    })
        
        return summer_outfits
    
    async def _create_winter_outfits(self, seasonal_items: Dict) -> List[Dict]:
        """Create winter-specific outfits"""
        winter_outfits = []
        
        tops = seasonal_items.get('tops', [])
        bottoms = seasonal_items.get('bottoms', [])
        outerwear = seasonal_items.get('outerwear', [])
        shoes = seasonal_items.get('shoes', [])
        
        # Winter layered combinations
        for top in tops:
            for bottom in bottoms:
                for outer in outerwear:
                    if self._is_warm_combination(top, bottom, outer):
                        outfit_items = [top, bottom, outer]
                        
                        # Add winter shoes
                        winter_shoes = [shoe for shoe in shoes if self._is_winter_shoe(shoe)]
                        if winter_shoes:
                            best_shoe = self._find_best_matching_item(outfit_items, winter_shoes)
                            if best_shoe:
                                outfit_items.append(best_shoe)
                        
                        winter_outfits.append({
                            'items': outfit_items,
                            'occasion': 'casual',
                            'style_tags': ['warm', 'cozy', 'winter-ready'],
                            'confidence': 0.8,
                            'season': 'winter'
                        })
        
        return winter_outfits
    
    async def _create_spring_outfits(self, seasonal_items: Dict) -> List[Dict]:
        """Create spring-specific outfits"""
        spring_outfits = []
        
        tops = seasonal_items.get('tops', [])
        bottoms = seasonal_items.get('bottoms', [])
        outerwear = seasonal_items.get('outerwear', [])
        shoes = seasonal_items.get('shoes', [])
        
        # Spring combinations with light layers
        for top in tops:
            for bottom in bottoms:
                if self._has_spring_colors(top, bottom):
                    outfit_items = [top, bottom]
                    
                    # Add light spring outerwear
                    spring_outerwear = [outer for outer in outerwear if self._is_light_outerwear(outer)]
                    if spring_outerwear:
                        best_outer = self._find_best_matching_item(outfit_items, spring_outerwear)
                        if best_outer:
                            outfit_items.append(best_outer)
                    
                    # Add spring shoes
                    spring_shoes = [shoe for shoe in shoes if self._is_spring_shoe(shoe)]
                    if spring_shoes:
                        best_shoe = self._find_best_matching_item(outfit_items, spring_shoes)
                        if best_shoe:
                            outfit_items.append(best_shoe)
                    
                    spring_outfits.append({
                        'items': outfit_items,
                        'occasion': 'casual',
                        'style_tags': ['fresh', 'light', 'spring-ready'],
                        'confidence': 0.8,
                        'season': 'spring'
                    })
        
        return spring_outfits
    
    async def _create_fall_outfits(self, seasonal_items: Dict) -> List[Dict]:
        """Create fall-specific outfits"""
        fall_outfits = []
        
        tops = seasonal_items.get('tops', [])
        bottoms = seasonal_items.get('bottoms', [])
        outerwear = seasonal_items.get('outerwear', [])
        shoes = seasonal_items.get('shoes', [])
        
        # Fall layered combinations
        for top in tops:
            for bottom in bottoms:
                if self._has_fall_colors(top, bottom):
                    outfit_items = [top, bottom]
                    
                    # Add fall outerwear
                    fall_outerwear = [outer for outer in outerwear if self._is_fall_outerwear(outer)]
                    if fall_outerwear:
                        best_outer = self._find_best_matching_item(outfit_items, fall_outerwear)
                        if best_outer:
                            outfit_items.append(best_outer)
                    
                    # Add fall shoes
                    fall_shoes = [shoe for shoe in shoes if self._is_fall_shoe(shoe)]
                    if fall_shoes:
                        best_shoe = self._find_best_matching_item(outfit_items, fall_shoes)
                        if best_shoe:
                            outfit_items.append(best_shoe)
                    
                    fall_outfits.append({
                        'items': outfit_items,
                        'occasion': 'casual',
                        'style_tags': ['cozy', 'autumn', 'layered'],
                        'confidence': 0.8,
                        'season': 'fall'
                    })
        
        return fall_outfits

    def _remove_duplicate_outfits(self, outfits: List[Dict]) -> List[Dict]:
        """Remove duplicate outfits based on item combinations"""
        seen = set()
        unique_outfits = []
        for outfit in outfits:
            # Create a unique signature based on item IDs and colors
            item_signature = frozenset((item.get('id', ''), item.get('color', ''), item.get('category', '')) for item in outfit['items'])
            if item_signature not in seen:
                seen.add(item_signature)
                unique_outfits.append(outfit)
        return unique_outfits

    def _enhance_outfits_with_scoring(self, outfits: List[Dict]) -> List[Dict]:
        """Enhance outfits with style score"""
        for outfit in outfits:
            outfit['style_score'] = self._calculate_style_score(*outfit['items'])
            # Add season if not already present
            if 'season' not in outfit:
                outfit['season'] = self._determine_outfit_season(outfit['items'])
        return outfits

    def _ensure_outfit_variety(self, outfits: List[Dict]) -> List[Dict]:
        """Ensure variety in occasions and styles"""
        # Group outfits by occasion
        outfits_by_occasion = {}
        for outfit in outfits:
            occasion = outfit.get('occasion', 'casual')
            if occasion not in outfits_by_occasion:
                outfits_by_occasion[occasion] = []
            outfits_by_occasion[occasion].append(outfit)
        
        # Select top outfits from each occasion
        final_outfits = []
        max_per_occasion = max(2, 15 // len(outfits_by_occasion)) if outfits_by_occasion else 15
        
        for occasion, occasion_outfits in outfits_by_occasion.items():
            # Sort by style score and take top ones
            occasion_outfits.sort(key=lambda x: x.get('style_score', 0), reverse=True)
            final_outfits.extend(occasion_outfits[:max_per_occasion])
        
        return final_outfits

    def _calculate_style_score(self, *items) -> float:
        """Calculate how well items work together stylistically"""
        # Simple scoring based on color harmony and style consistency
        score = 0.5  # Base score
        
        # Color harmony bonus
        colors = [item['color'] for item in items]
        if self._check_color_harmony(colors):
            score += 0.3
        
        # Style consistency bonus
        styles = []
        for item in items:
            if 'ai_tags' in item:
                styles.extend(item['ai_tags'])
        
        if len(set(styles)) <= 2:  # Similar styles
            score += 0.2
        
        return min(score, 1.0)

    def _check_color_harmony(self, colors: List[str]) -> bool:
        """Check if colors work well together"""
        neutral_count = sum(1 for color in colors if color in ['black', 'white', 'gray'])
        
        # Mostly neutrals is always good
        if neutral_count >= len(colors) - 1:
            return True
        
        # All same color family
        if len(set(colors)) <= 2:
            return True
        
        return False

    def _find_best_matching_item(self, outfit_items: List[Dict], candidates: List[Dict]) -> Dict:
        """Find the best matching item from a list of candidates"""
        best_match = None
        best_score = -1
        for candidate in candidates:
            score = self._calculate_style_score(*[*outfit_items, candidate])
            if score > best_score:
                best_score = score
                best_match = candidate
        return best_match

    def _colors_match_advanced(self, color1: str, color2: str) -> bool:
        """Advanced color matching with better color harmony rules"""
        if not color1 or not color2:
            return True
        
        color1, color2 = color1.lower(), color2.lower()
        
        # Define color groups
        neutral_colors = ['black', 'white', 'gray', 'grey', 'beige', 'navy', 'brown', 'cream', 'ivory']
        warm_colors = ['red', 'orange', 'yellow', 'pink', 'coral', 'peach', 'burgundy', 'maroon']
        cool_colors = ['blue', 'green', 'purple', 'turquoise', 'teal', 'mint', 'lavender']
        earth_tones = ['brown', 'tan', 'beige', 'khaki', 'olive', 'rust', 'camel']
        
        # Neutrals go with everything
        if color1 in neutral_colors or color2 in neutral_colors:
            return True
        
        # Same color family
        if color1 == color2:
            return True
        
        # Warm colors work together
        if color1 in warm_colors and color2 in warm_colors:
            return True
        
        # Cool colors work together
        if color1 in cool_colors and color2 in cool_colors:
            return True
        
        # Earth tones work together
        if color1 in earth_tones and color2 in earth_tones:
            return True
        
        # Classic complementary combinations
        classic_combos = [
            ('navy', 'white'), ('black', 'white'), ('denim', 'white'),
            ('navy', 'camel'), ('black', 'camel'), ('gray', 'navy'),
            ('denim', 'black'), ('olive', 'cream'), ('burgundy', 'navy')
        ]
        
        for combo in classic_combos:
            if (color1 in combo and color2 in combo):
                return True
        
        return False
    
    def _colors_work_for_layering(self, colors: List[str]) -> bool:
        """Check if colors work well together for layering"""
        neutral_count = sum(1 for color in colors if color.lower() in ['black', 'white', 'gray', 'navy', 'beige'])
        
        # Mostly neutrals is safe for layering
        if neutral_count >= len(colors) - 1:
            return True
        
        # Maximum 2 non-neutral colors
        if len(colors) - neutral_count <= 2:
            return True
        
        return False
    
    def _is_casual_combination(self, top: Dict, bottom: Dict) -> bool:
        """Check if top and bottom create a casual combination"""
        casual_tops = ['t-shirt', 'tee', 'tank', 'hoodie', 'sweater', 'pullover', 'polo']
        casual_bottoms = ['jeans', 'shorts', 'leggings', 'joggers', 'chinos']
        
        top_category = top.get('category', '').lower()
        bottom_category = bottom.get('category', '').lower()
        top_name = top.get('name', '').lower()
        bottom_name = bottom.get('name', '').lower()
        
        top_is_casual = any(casual in top_category or casual in top_name for casual in casual_tops)
        bottom_is_casual = any(casual in bottom_category or casual in bottom_name for casual in casual_bottoms)
        
        return top_is_casual or bottom_is_casual
    
    def _is_business_appropriate(self, item: Dict) -> bool:
        """Check if item is appropriate for business settings"""
        business_keywords = ['blazer', 'dress shirt', 'blouse', 'slacks', 'trousers', 'dress', 'skirt', 'suit']
        business_colors = ['black', 'navy', 'gray', 'white', 'beige', 'burgundy']
        
        item_category = item.get('category', '').lower()
        item_name = item.get('name', '').lower()
        item_color = item.get('color', '').lower()
        
        has_business_keyword = any(keyword in item_category or keyword in item_name for keyword in business_keywords)
        has_conservative_color = item_color in business_colors
        
        # Check if it's NOT too casual
        casual_keywords = ['hoodie', 'tank', 'flip-flop', 'shorts', 'ripped', 'distressed']
        is_too_casual = any(casual in item_category or casual in item_name for casual in casual_keywords)
        
        return (has_business_keyword or has_conservative_color) and not is_too_casual
    
    def _is_date_appropriate(self, item: Dict) -> bool:
        """Check if item is appropriate for date occasions"""
        date_keywords = ['dress', 'blouse', 'skirt', 'heels', 'nice', 'elegant', 'feminine']
        flattering_colors = ['red', 'pink', 'black', 'navy', 'burgundy', 'emerald', 'royal blue']
        
        item_category = item.get('category', '').lower()
        item_name = item.get('name', '').lower()
        item_color = item.get('color', '').lower()
        
        has_date_keyword = any(keyword in item_category or keyword in item_name for keyword in date_keywords)
        has_flattering_color = item_color in flattering_colors
        
        # Avoid overly casual items
        avoid_keywords = ['hoodie', 'sweatpants', 'gym', 'athletic', 'flip-flop']
        is_too_casual = any(avoid in item_category or avoid in item_name for avoid in avoid_keywords)
        
        return (has_date_keyword or has_flattering_color) and not is_too_casual
    
    def _is_party_appropriate(self, item: Dict) -> bool:
        """Check if item is appropriate for party occasions"""
        party_keywords = ['dress', 'cocktail', 'evening', 'sequin', 'sparkle', 'satin', 'silk', 'lace']
        party_colors = ['black', 'red', 'gold', 'silver', 'emerald', 'royal blue', 'burgundy', 'pink']
        
        item_category = item.get('category', '').lower()
        item_name = item.get('name', '').lower()
        item_color = item.get('color', '').lower()
        
        has_party_keyword = any(keyword in item_category or keyword in item_name for keyword in party_keywords)
        has_party_color = item_color in party_colors
        
        return has_party_keyword or has_party_color
    
    def _creates_attractive_silhouette(self, top: Dict, bottom: Dict) -> bool:
        """Check if top and bottom combination creates an attractive silhouette"""
        # Simple rules for flattering combinations
        top_style = top.get('category', '').lower() + ' ' + top.get('name', '').lower()
        bottom_style = bottom.get('category', '').lower() + ' ' + bottom.get('name', '').lower()
        
        # Fitted top with flowy bottom or vice versa
        fitted_tops = ['fitted', 'tight', 'bodycon', 'slim']
        fitted_bottoms = ['skinny', 'tight', 'fitted', 'pencil']
        flowy_tops = ['loose', 'flowy', 'oversized', 'baggy']
        flowy_bottoms = ['wide', 'flare', 'flowy', 'loose']
        
        top_is_fitted = any(style in top_style for style in fitted_tops)
        bottom_is_fitted = any(style in bottom_style for style in fitted_bottoms)
        top_is_flowy = any(style in top_style for style in flowy_tops)
        bottom_is_flowy = any(style in bottom_style for style in flowy_bottoms)
        
        # Good balance: fitted + flowy or both moderate
        return (top_is_fitted and bottom_is_flowy) or (top_is_flowy and bottom_is_fitted) or (not top_is_flowy and not bottom_is_flowy)
    
    def _is_casual_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is casual"""
        casual_shoe_types = ['sneakers', 'canvas', 'slip-on', 'loafers', 'flats', 'sandals', 'flip-flop']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(casual_type in shoe_category or casual_type in shoe_name for casual_type in casual_shoe_types)
    
    def _is_business_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is business appropriate"""
        business_shoe_types = ['oxfords', 'pumps', 'loafers', 'heels', 'dress shoes', 'flats']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(business_type in shoe_category or business_type in shoe_name for business_type in business_shoe_types)
    
    def _is_dressy_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is dressy/formal"""
        dressy_shoe_types = ['heels', 'pumps', 'dress shoes', 'oxfords', 'stilettos', 'ankle boots']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(dressy_type in shoe_category or dressy_type in shoe_name for dressy_type in dressy_shoe_types)
    
    def _is_party_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is party appropriate"""
        party_shoe_types = ['heels', 'stilettos', 'platform', 'strappy', 'metallic', 'sparkle']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(party_type in shoe_category or party_type in shoe_name for party_type in party_shoe_types)
    
    def _is_casual_outerwear(self, outerwear: Dict) -> bool:
        """Check if outerwear is casual"""
        casual_outerwear_types = ['hoodie', 'cardigan', 'denim jacket', 'bomber', 'zip-up', 'sweatshirt']
        outerwear_category = outerwear.get('category', '').lower()
        outerwear_name = outerwear.get('name', '').lower()
        
        return any(casual_type in outerwear_category or casual_type in outerwear_name for casual_type in casual_outerwear_types)
    
    def _is_business_outerwear(self, outerwear: Dict) -> bool:
        """Check if outerwear is business appropriate"""
        business_outerwear_types = ['blazer', 'suit jacket', 'trench coat', 'wool coat', 'peacoat']
        outerwear_category = outerwear.get('category', '').lower()
        outerwear_name = outerwear.get('name', '').lower()
        
        return any(business_type in outerwear_category or business_type in outerwear_name for business_type in business_outerwear_types)
    
    def _is_evening_outerwear(self, outerwear: Dict) -> bool:
        """Check if outerwear is appropriate for evening/party"""
        evening_outerwear_types = ['blazer', 'leather jacket', 'fur coat', 'velvet', 'satin']
        outerwear_category = outerwear.get('category', '').lower()
        outerwear_name = outerwear.get('name', '').lower()
        
        return any(evening_type in outerwear_category or evening_type in outerwear_name for evening_type in evening_outerwear_types)
    
    def _is_good_layering_combination(self, base_top: Dict, outer: Dict) -> bool:
        """Check if base top and outerwear layer well together"""
        # Avoid layering similar items
        base_category = base_top.get('category', '').lower()
        outer_category = outer.get('category', '').lower()
        
        # Don't layer hoodie over hoodie, sweater over sweater, etc.
        if base_category == outer_category:
            return False
        
        # Good layering combinations
        good_combinations = [
            ('t-shirt', 'cardigan'), ('t-shirt', 'blazer'), ('t-shirt', 'denim jacket'),
            ('shirt', 'sweater'), ('shirt', 'cardigan'), ('blouse', 'blazer'),
            ('tank', 'cardigan'), ('tank', 'jacket')
        ]
        
        for base, outer_type in good_combinations:
            if base in base_category and outer_type in outer_category:
                return True
        
        return True  # Default to allowing layering
    
    def _is_weather_appropriate_shoe(self, shoe: Dict, season: str) -> bool:
        """Check if shoe is appropriate for the weather/season"""
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        if season == 'winter':
            winter_shoes = ['boots', 'ankle boots', 'closed-toe', 'sneakers']
            return any(winter_shoe in shoe_category or winter_shoe in shoe_name for winter_shoe in winter_shoes)
        elif season == 'summer':
            summer_shoes = ['sandals', 'flip-flops', 'canvas', 'breathable', 'open-toe']
            return any(summer_shoe in shoe_category or summer_shoe in shoe_name for summer_shoe in summer_shoes)
        elif season in ['spring', 'fall']:
            transitional_shoes = ['sneakers', 'flats', 'loafers', 'ankle boots', 'boots']
            return any(trans_shoe in shoe_category or trans_shoe in shoe_name for trans_shoe in transitional_shoes)
        
        return True  # Default to allowing any shoe
    
    def _is_season_appropriate(self, item: Dict, season: str) -> bool:
        """Check if item is appropriate for the season"""
        item_category = item.get('category', '').lower()
        item_name = item.get('name', '').lower()
        item_color = item.get('color', '').lower()
        
        if season == 'summer':
            summer_materials = ['cotton', 'linen', 'silk', 'chiffon', 'jersey']
            summer_styles = ['shorts', 'tank', 'sleeveless', 'sundress', 'light', 'breathable']
            light_colors = ['white', 'cream', 'light blue', 'yellow', 'pink', 'coral']
            
            has_summer_material = any(mat in item_name for mat in summer_materials)
            has_summer_style = any(style in item_category or style in item_name for style in summer_styles)
            has_light_color = item_color in light_colors
            
            return has_summer_material or has_summer_style or has_light_color
        
        elif season == 'winter':
            winter_materials = ['wool', 'cashmere', 'fleece', 'down', 'thermal']
            winter_styles = ['coat', 'sweater', 'boots', 'long sleeve', 'turtleneck', 'hoodie']
            dark_colors = ['black', 'navy', 'gray', 'brown', 'burgundy']
            
            has_winter_material = any(mat in item_name for mat in winter_materials)
            has_winter_style = any(style in item_category or style in item_name for style in winter_styles)
            has_dark_color = item_color in dark_colors
            
            return has_winter_material or has_winter_style or has_dark_color
        
        elif season in ['spring', 'fall']:
            # Transitional seasons - most items work
            return True
        
        return True  # Default to allowing item
    
    def _is_summer_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is appropriate for summer"""
        summer_shoe_types = ['sandals', 'flip-flops', 'canvas', 'espadrilles', 'open-toe', 'breathable']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(summer_type in shoe_category or summer_type in shoe_name for summer_type in summer_shoe_types)
    
    def _is_winter_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is appropriate for winter"""
        winter_shoe_types = ['boots', 'ankle boots', 'closed-toe', 'waterproof', 'insulated']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(winter_type in shoe_category or winter_type in shoe_name for winter_type in winter_shoe_types)
    
    def _is_spring_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is appropriate for spring"""
        spring_shoe_types = ['flats', 'sneakers', 'loafers', 'ankle boots', 'canvas']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(spring_type in shoe_category or spring_type in shoe_name for spring_type in spring_shoe_types)
    
    def _is_fall_shoe(self, shoe: Dict) -> bool:
        """Check if shoe is appropriate for fall"""
        fall_shoe_types = ['boots', 'ankle boots', 'loafers', 'oxford', 'closed-toe']
        shoe_category = shoe.get('category', '').lower()
        shoe_name = shoe.get('name', '').lower()
        
        return any(fall_type in shoe_category or fall_type in shoe_name for fall_type in fall_shoe_types)
    
    def _is_cool_combination(self, top: Dict, bottom: Dict) -> bool:
        """Check if combination is cool/breathable for summer"""
        breathable_materials = ['cotton', 'linen', 'silk', 'jersey', 'chiffon']
        light_styles = ['tank', 'sleeveless', 'shorts', 'skirt', 'light', 'airy']
        
        top_name = top.get('name', '').lower()
        bottom_name = bottom.get('name', '').lower()
        top_category = top.get('category', '').lower()
        bottom_category = bottom.get('category', '').lower()
        
        top_is_cool = any(mat in top_name for mat in breathable_materials) or any(style in top_category or style in top_name for style in light_styles)
        bottom_is_cool = any(mat in bottom_name for mat in breathable_materials) or any(style in bottom_category or style in bottom_name for style in light_styles)
        
        return top_is_cool or bottom_is_cool
    
    def _is_warm_combination(self, top: Dict, bottom: Dict, outer: Dict) -> bool:
        """Check if combination provides warmth for winter"""
        warm_materials = ['wool', 'cashmere', 'fleece', 'down', 'thermal', 'flannel']
        warm_styles = ['sweater', 'coat', 'jacket', 'long sleeve', 'turtleneck', 'hoodie', 'pants']
        
        items = [top, bottom, outer]
        warm_items = 0
        
        for item in items:
            item_name = item.get('name', '').lower()
            item_category = item.get('category', '').lower()
            
            has_warm_material = any(mat in item_name for mat in warm_materials)
            has_warm_style = any(style in item_category or style in item_name for style in warm_styles)
            
            if has_warm_material or has_warm_style:
                warm_items += 1
        
        return warm_items >= 2  # At least 2 items should provide warmth
    
    def _has_spring_colors(self, top: Dict, bottom: Dict) -> bool:
        """Check if combination has spring-appropriate colors"""
        spring_colors = ['light pink', 'mint', 'lavender', 'light blue', 'yellow', 'coral', 'white', 'cream', 'light green']
        
        top_color = top.get('color', '').lower()
        bottom_color = bottom.get('color', '').lower()
        
        return top_color in spring_colors or bottom_color in spring_colors
    
    def _has_fall_colors(self, top: Dict, bottom: Dict) -> bool:
        """Check if combination has fall-appropriate colors"""
        fall_colors = ['burgundy', 'rust', 'orange', 'brown', 'olive', 'mustard', 'navy', 'plum', 'camel']
        
        top_color = top.get('color', '').lower()
        bottom_color = bottom.get('color', '').lower()
        
        return top_color in fall_colors or bottom_color in fall_colors
    
    def _is_light_outerwear(self, outerwear: Dict) -> bool:
        """Check if outerwear is light/appropriate for spring"""
        light_outerwear_types = ['cardigan', 'light jacket', 'blazer', 'denim jacket', 'bomber']
        outerwear_category = outerwear.get('category', '').lower()
        outerwear_name = outerwear.get('name', '').lower()
        
        return any(light_type in outerwear_category or light_type in outerwear_name for light_type in light_outerwear_types)
    
    def _is_fall_outerwear(self, outerwear: Dict) -> bool:
        """Check if outerwear is appropriate for fall"""
        fall_outerwear_types = ['jacket', 'cardigan', 'blazer', 'coat', 'sweater', 'hoodie']
        outerwear_category = outerwear.get('category', '').lower()
        outerwear_name = outerwear.get('name', '').lower()
        
        return any(fall_type in outerwear_category or fall_type in outerwear_name for fall_type in fall_outerwear_types)

    def _determine_outfit_occasion(self, items: List[Dict]) -> str:
        """Determine the most suitable occasion for an outfit"""
        all_occasions = []
        for item in items:
            if 'occasion' in item:
                all_occasions.extend(item['occasion'])
        
        # Find most common occasion
        if all_occasions:
            return max(set(all_occasions), key=all_occasions.count)
        
        return 'casual'

    def _determine_outfit_season(self, items: List[Dict]) -> str:
        """Determine the most suitable season for an outfit"""
        all_seasons = []
        for item in items:
            if 'season' in item:
                all_seasons.extend(item['season'])
        
        if all_seasons:
            return max(set(all_seasons), key=all_seasons.count)
        
        return 'all_seasons'

    async def find_missing_pieces(self, outfit_items: List[Dict], 
                                 all_available_products: List[Dict]) -> List[Dict]:
        """
        Find products that would complete or enhance an outfit
        """
        recommendations = []
        
        # Analyze current outfit
        categories_present = set(item['category'] for item in outfit_items)
        dominant_colors = []
        for item in outfit_items:
            if 'color' in item:
                dominant_colors.append(item['color'])
        
        # Essential pieces that might be missing
        essential_categories = ['shirt', 'pants', 'shoes']
        missing_essentials = set(essential_categories) - categories_present
        
        # Find matching products for missing pieces
        for missing_category in missing_essentials:
            suitable_products = [
                product for product in all_available_products
                if product['category'] == missing_category
                and any(self._colors_match_advanced(product['color'], color) 
                       for color in dominant_colors)
            ]
            
            # Score and sort products
            for product in suitable_products[:3]:  # Top 3 per category
                recommendation = {
                    'product': product,
                    'recommendation_type': 'missing_piece',
                    'reason': f"Complete your outfit with a {missing_category}",
                    'confidence_score': 0.8
                }
                recommendations.append(recommendation)
        
        # Suggest accessories
        accessory_categories = ['jacket', 'belt', 'hat', 'bag']
        for acc_category in accessory_categories:
            if acc_category not in categories_present:
                suitable_accessories = [
                    product for product in all_available_products
                    if product['category'] == acc_category
                    and any(self._colors_match_advanced(product['color'], color) 
                           for color in dominant_colors)
                ]
                
                if suitable_accessories:
                    recommendation = {
                        'product': suitable_accessories[0],
                        'recommendation_type': 'accessory',
                        'reason': f"Enhance your look with a stylish {acc_category}",
                        'confidence_score': 0.6
                    }
                    recommendations.append(recommendation)
        
        return sorted(recommendations, key=lambda x: x['confidence_score'], reverse=True)

# Utility function to initialize the service
def get_ai_style_service() -> AIStyleService:
    return AIStyleService() 