"""
Query Categorization Module
Classifies user queries into predefined categories for better routing and search
"""
import re
from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum

class QueryCategory(Enum):
    """Predefined query categories"""
    TECHNICAL = "technical"
    AUTHENTICATION = "authentication"
    API = "api"
    CONFIGURATION = "configuration"
    TROUBLESHOOTING = "troubleshooting"
    GENERAL = "general"
    PRICING = "pricing"
    FEATURES = "features"

@dataclass
class CategoryMatch:
    """Result of query categorization"""
    category: QueryCategory
    confidence: float
    matched_keywords: List[str]

class QueryCategorizer:
    def __init__(self):
        """Initialize categorizer with keyword patterns"""
        self.category_patterns = {
            QueryCategory.AUTHENTICATION: {
                'keywords': ['login', 'auth', 'password', 'token', 'oauth', 'jwt', 'signin', 'signup', 
                           'credentials', 'authentication', 'authorization', 'permission', 'access'],
                'patterns': [r'\bauth\w*', r'\blogin\b', r'\btoken\b', r'\bjwt\b']
            },
            QueryCategory.API: {
                'keywords': ['api', 'endpoint', 'request', 'response', 'rest', 'graphql', 'webhook',
                           'method', 'parameter', 'header', 'body', 'json', 'xml'],
                'patterns': [r'\bapi\b', r'\bendpoint\b', r'\brest\b', r'\bpost\b', r'\bget\b']
            },
            QueryCategory.CONFIGURATION: {
                'keywords': ['config', 'setup', 'install', 'configure', 'settings', 'environment',
                           'deploy', 'deployment', 'initialization', 'env', 'variable'],
                'patterns': [r'\bconfig\w*', r'\bsetup\b', r'\binstall\b', r'\benv\b']
            },
            QueryCategory.TROUBLESHOOTING: {
                'keywords': ['error', 'bug', 'issue', 'problem', 'fix', 'debug', 'failed', 'exception',
                           'crash', 'broken', 'not working', 'help', 'trouble'],
                'patterns': [r'\berror\b', r'\bbug\b', r'\bfailed\b', r'\bnot working\b']
            },
            QueryCategory.TECHNICAL: {
                'keywords': ['how', 'implement', 'code', 'function', 'class', 'method', 'algorithm',
                           'library', 'framework', 'database', 'sql', 'query'],
                'patterns': [r'\bhow to\b', r'\bimplement\b', r'\bcode\b', r'\bfunction\b']
            },
            QueryCategory.PRICING: {
                'keywords': ['price', 'cost', 'billing', 'payment', 'subscription', 'plan', 'free',
                           'premium', 'tier', 'limit', 'quota'],
                'patterns': [r'\bprice\b', r'\bcost\b', r'\bbilling\b', r'\bplan\b']
            },
            QueryCategory.FEATURES: {
                'keywords': ['feature', 'capability', 'functionality', 'what does', 'what can',
                           'support', 'available', 'offer'],
                'patterns': [r'\bfeature\b', r'\bwhat does\b', r'\bwhat can\b', r'\bsupport\b']
            }
        }
    
    def categorize_query(self, query: str) -> CategoryMatch:
        """Categorize a user query and return the best matching category"""
        query_lower = query.lower()
        category_scores = {}
        
        for category, patterns in self.category_patterns.items():
            score = 0
            matched_keywords = []
            
            # Check keyword matches
            for keyword in patterns['keywords']:
                if keyword in query_lower:
                    score += 1
                    matched_keywords.append(keyword)
            
            # Check regex pattern matches (weighted higher)
            for pattern in patterns['patterns']:
                if re.search(pattern, query_lower):
                    score += 2
                    matched_keywords.append(f"pattern:{pattern}")
            
            if score > 0:
                category_scores[category] = {
                    'score': score,
                    'keywords': matched_keywords
                }
        
        # Find best matching category
        if category_scores:
            best_category = max(category_scores.keys(), 
                              key=lambda x: category_scores[x]['score'])
            
            total_possible_score = len(self.category_patterns[best_category]['keywords']) + \
                                 len(self.category_patterns[best_category]['patterns']) * 2
            
            confidence = min(category_scores[best_category]['score'] / max(total_possible_score * 0.3, 1), 1.0)
            
            return CategoryMatch(
                category=best_category,
                confidence=confidence,
                matched_keywords=category_scores[best_category]['keywords']
            )
        
        # Default to GENERAL if no specific category matches
        return CategoryMatch(
            category=QueryCategory.GENERAL,
            confidence=0.1,
            matched_keywords=[]
        )
    
    def get_search_strategy(self, category: QueryCategory) -> Dict[str, any]:
        """Get search parameters based on category"""
        strategies = {
            QueryCategory.AUTHENTICATION: {
                'top_k': 5,
                'similarity_threshold': 0.6,
                'boost_keywords': ['auth', 'login', 'token']
            },
            QueryCategory.API: {
                'top_k': 7,
                'similarity_threshold': 0.65,
                'boost_keywords': ['api', 'endpoint', 'request']
            },
            QueryCategory.CONFIGURATION: {
                'top_k': 6,
                'similarity_threshold': 0.7,
                'boost_keywords': ['config', 'setup', 'install']
            },
            QueryCategory.TROUBLESHOOTING: {
                'top_k': 8,
                'similarity_threshold': 0.55,
                'boost_keywords': ['error', 'fix', 'debug']
            },
            QueryCategory.TECHNICAL: {
                'top_k': 6,
                'similarity_threshold': 0.6,
                'boost_keywords': ['how', 'implement', 'code']
            },
            QueryCategory.PRICING: {
                'top_k': 3,
                'similarity_threshold': 0.7,
                'boost_keywords': ['price', 'cost', 'plan']
            },
            QueryCategory.FEATURES: {
                'top_k': 5,
                'similarity_threshold': 0.65,
                'boost_keywords': ['feature', 'capability', 'support']
            },
            QueryCategory.GENERAL: {
                'top_k': 5,
                'similarity_threshold': 0.6,
                'boost_keywords': []
            }
        }
        
        return strategies.get(category, strategies[QueryCategory.GENERAL])
    
    def explain_categorization(self, query: str, category_match: CategoryMatch) -> str:
        """Provide explanation for why query was categorized as it was"""
        explanation = f"Query categorized as '{category_match.category.value}' "
        explanation += f"with {category_match.confidence:.2f} confidence. "
        
        if category_match.matched_keywords:
            explanation += f"Matched keywords/patterns: {', '.join(category_match.matched_keywords[:3])}"
        else:
            explanation += "No specific keywords matched, defaulting to general category."
        
        return explanation 