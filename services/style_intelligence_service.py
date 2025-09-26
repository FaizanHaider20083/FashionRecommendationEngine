import numpy as np
from typing import List, Dict, Tuple, Optional
import json
from datetime import datetime
from collections import defaultdict
import re

class StyleIntelligenceService:
    """AI-powered fashion style analysis and recommendation service"""
    
    def __init__(self):
        self.color_harmony_rules = self._load_color_theory()
        self.style_patterns = self._load_style_patterns()
        self.seasonal_rules = self._load_seasonal_rules()
        self.occasion_mappings = self._load_occasion_mappings()
        
    def _load_color_theory(self) -> Dict:
        """Color theory rules for harmonious combinations"""
        return {
            'complementary': {
                'red': ['green', 'teal'],
                'blue': ['orange', 'coral'],
                'yellow': ['purple', 'violet'],
                'green': ['red', 'pink'],
                'orange': ['blue', 'navy'],
                'purple': ['yellow', 'gold']
            },
            'analogous': {
                'red': ['orange', 'pink', 'burgundy'],
                'blue': ['navy', 'teal', 'cyan'],
                'yellow': ['orange', 'green', 'gold'],
                'green': ['yellow', 'teal', 'mint'],
                'orange': ['red', 'yellow', 'coral'],
                'purple': ['blue', 'pink', 'magenta']
            },
            'neutral_base': ['black', 'white', 'gray', 'beige', 'cream', 'navy'],
            'versatile_colors': ['navy', 'black', 'white', 'denim']
        }
    
    def _load_style_patterns(self) -> Dict:
        """Style pattern recognition rules"""
        return {
            'formal': {
                'required_categories': ['dress_shoes', 'blazer'],
                'compatible_items': ['dress_shirt', 'suit_pants', 'dress', 'heels'],
                'incompatible_items': ['sneakers', 'flip_flops', 'tank_top']
            },
            'casual': {
                'required_categories': [],
                'compatible_items': ['jeans', 'tshirt', 'sneakers', 'hoodie', 'shorts'],
                'incompatible_items': ['blazer', 'dress_shoes', 'formal_dress']
            },
            'business_casual': {
                'required_categories': [],
                'compatible_items': ['chinos', 'polo', 'loafers', 'blazer', 'dress_shirt'],
                'incompatible_items': ['flip_flops', 'tank_top', 'athletic_wear']
            },
            'athletic': {
                'required_categories': ['sneakers'],
                'compatible_items': ['leggings', 'shorts', 'tank_top', 'hoodie'],
                'incompatible_items': ['dress_shoes', 'blazer', 'formal_dress']
            }
        }
    
    def _load_seasonal_rules(self) -> Dict:
        """Seasonal appropriateness rules"""
        return {
            'spring': {
                'colors': ['pastel', 'light', 'fresh'],
                'materials': ['cotton', 'linen', 'light_wool'],
                'categories': ['light_jacket', 'cardigan', 'sneakers']
            },
            'summer': {
                'colors': ['bright', 'light', 'white'],
                'materials': ['cotton', 'linen', 'breathable'],
                'categories': ['shorts', 'tank_top', 'sandals', 'sundress']
            },
            'fall': {
                'colors': ['earth_tones', 'warm', 'deep'],
                'materials': ['wool', 'cashmere', 'denim'],
                'categories': ['boots', 'sweater', 'jacket']
            },
            'winter': {
                'colors': ['dark', 'rich', 'deep'],
                'materials': ['wool', 'cashmere', 'thermal'],
                'categories': ['coat', 'boots', 'sweater', 'scarf']
            }
        }
    
    def _load_occasion_mappings(self) -> Dict:
        """Occasion-appropriate clothing mappings"""
        return {
            'work': ['business_casual', 'formal'],
            'date': ['smart_casual', 'elegant'],
            'party': ['dressy', 'trendy'],
            'casual': ['relaxed', 'comfortable'],
            'sport': ['athletic', 'active'],
            'travel': ['comfortable', 'versatile']
        }
    
    def analyze_outfit_style(self, items: List[Dict]) -> Dict:
        """Analyze the overall style direction of current outfit items"""
        if not items:
            return {'style': 'undefined', 'confidence': 0}
        
        # Extract features
        categories = [item.get('category', '') for item in items]
        colors = [item.get('color', '') for item in items]
        tags = []
        for item in items:
            tags.extend(item.get('ai_tags', []))
        
        # Style scoring
        style_scores = defaultdict(float)
        
        # Analyze categories
        for style, patterns in self.style_patterns.items():
            category_score = 0
            for category in categories:
                if category in patterns['compatible_items']:
                    category_score += 1
                elif category in patterns['incompatible_items']:
                    category_score -= 1
            
            # Required items bonus
            required_present = sum(1 for req in patterns['required_categories'] if req in categories)
            if patterns['required_categories']:
                category_score += (required_present / len(patterns['required_categories'])) * 2
            
            style_scores[style] += category_score
        
        # Analyze tags
        for style in style_scores:
            tag_matches = sum(1 for tag in tags if style in tag.lower() or tag.lower() in style)
            style_scores[style] += tag_matches * 0.5
        
        # Determine dominant style
        if not style_scores:
            return {'style': 'casual', 'confidence': 0.3}
        
        dominant_style = max(style_scores, key=style_scores.get)
        max_score = style_scores[dominant_style]
        total_possible = len(categories) * 2  # Max possible score
        confidence = min(max_score / total_possible, 1.0) if total_possible > 0 else 0
        
        return {
            'style': dominant_style,
            'confidence': max(confidence, 0.1),
            'all_scores': dict(style_scores),
            'suggested_direction': self._suggest_style_direction(style_scores)
        }
    
    def _suggest_style_direction(self, style_scores: Dict) -> str:
        """Suggest which direction to take the outfit"""
        if not style_scores:
            return "Start with basics like jeans and a simple top"
        
        sorted_styles = sorted(style_scores.items(), key=lambda x: x[1], reverse=True)
        top_style = sorted_styles[0][0]
        
        suggestions = {
            'formal': "Consider adding a blazer or dress shoes to complete the formal look",
            'casual': "Perfect for everyday wear - maybe add accessories for personality",
            'business_casual': "Great for work - consider adding a structured piece",
            'athletic': "Ideal for active activities - ensure comfort and breathability"
        }
        
        return suggestions.get(top_style, "Consider your occasion and comfort level")
    
    def find_complementary_items(self, selected_items: List[Dict], available_items: List[Dict]) -> List[Dict]:
        """Main AI recommendation function"""
        if not selected_items:
            return self._get_starter_recommendations(available_items)
            
        recommendations = []
        for item in available_items:
            if any(item['id'] == selected['id'] for selected in selected_items):
                continue
                
            score = self._calculate_compatibility_score(selected_items, item)
            if score > 0.3:
                recommendations.append({
                    'item': item,
                    'score': score,
                    'reasons': self._explain_recommendation(selected_items, item)
                })
        
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:10]
    
    def _calculate_compatibility_score(self, selected_items: List[Dict], candidate_item: Dict) -> float:
        """Calculate overall compatibility score"""
        category_score = self._score_category_compatibility(selected_items, candidate_item)
        color_score = self._score_color_harmony(selected_items, candidate_item)
        style_score = self._score_style_consistency(selected_items, candidate_item)
        
        # Weighted average
        total_score = (category_score * 0.4 + color_score * 0.35 + style_score * 0.25)
        return min(total_score, 1.0)
    
    def _score_category_compatibility(self, selected_items: List[Dict], candidate_item: Dict) -> float:
        """Score based on category rules"""
        selected_categories = [item.get('category', '') for item in selected_items]
        candidate_category = candidate_item.get('category', '')
        
        # Check for outfit completeness
        has_top = any(cat in ['tshirt', 'shirt', 'dress', 'hoodie', 'blouse'] for cat in selected_categories)
        has_bottom = any(cat in ['jeans', 'pants', 'shorts', 'skirt', 'dress'] for cat in selected_categories)
        has_shoes = any('shoes' in cat or cat in ['sneakers', 'boots', 'heels'] for cat in selected_categories)
        
        score = 0.5  # Base score
        
        # Bonus for completing outfit
        if not has_shoes and 'shoes' in candidate_category:
            score += 0.4
        elif not has_top and candidate_category in ['tshirt', 'shirt', 'blouse']:
            score += 0.4
        elif not has_bottom and candidate_category in ['jeans', 'pants', 'shorts']:
            score += 0.4
        
        return score
    
    def _score_color_harmony(self, selected_items: List[Dict], candidate_item: Dict) -> float:
        """Score based on color harmony"""
        selected_colors = [item.get('color', '').lower() for item in selected_items]
        candidate_color = candidate_item.get('color', '').lower()
        
        # Neutral colors always work
        if candidate_color in [c.lower() for c in self.color_harmony_rules['neutral_base']]:
            return 0.8
        
        # Check complementary colors
        for selected_color in selected_colors:
            if selected_color in self.color_harmony_rules['complementary']:
                if candidate_color in self.color_harmony_rules['complementary'][selected_color]:
                    return 0.9
        
        return 0.5  # Default score
    
    def _score_style_consistency(self, selected_items: List[Dict], candidate_item: Dict) -> float:
        """Score based on style tags"""
        selected_tags = []
        for item in selected_items:
            selected_tags.extend(item.get('ai_tags', []))
        
        candidate_tags = candidate_item.get('ai_tags', [])
        
        # Calculate tag overlap
        common_tags = set(selected_tags) & set(candidate_tags)
        if common_tags:
            return 0.7 + (len(common_tags) * 0.1)
        
        return 0.5
    
    def _explain_recommendation(self, selected_items: List[Dict], recommended_item: Dict) -> List[str]:
        """Generate explanation for recommendation"""
        reasons = []
        
        selected_categories = [item.get('category', '') for item in selected_items]
        rec_category = recommended_item.get('category', '')
        
        if 'shoes' not in str(selected_categories) and 'shoes' in rec_category:
            reasons.append("Completes your outfit with footwear")
        
        if recommended_item.get('color', '').lower() in [c.lower() for c in self.color_harmony_rules['neutral_base']]:
            reasons.append("Versatile color that works with any outfit")
        
        return reasons
    
    def _get_starter_recommendations(self, available_items: List[Dict]) -> List[Dict]:
        """Recommend starter pieces when no items selected"""
        starter_categories = ['jeans', 'tshirt', 'sneakers', 'dress']
        
        recommendations = []
        for item in available_items:
            if item.get('category', '') in starter_categories:
                recommendations.append({
                    'item': item,
                    'score': 0.8,
                    'reasons': ["Great foundation piece for building outfits"]
                })
        
        return recommendations[:10] 