import re
from fuzzywuzzy import fuzz

# Dictionary of common synonyms and abbreviations
SYNONYMS = {
    'javascript': ['js', 'ecmascript'],
    'python': ['py'],
    'java': ['jvm'],
    'html': ['html5', 'markup'],
    'css': ['css3', 'stylesheet', 'styles'],
    'react': ['reactjs', 'react.js'],
    'node.js': ['nodejs', 'node'],
    'sql': ['mysql', 'postgresql', 'sqlite', 'database query'],
    'machine learning': ['ml', 'ai', 'artificial intelligence'],
    'deep learning': ['dl', 'neural networks'],
    'data visualization': ['dataviz', 'data viz', 'visualization'],
    'statistics': ['stats', 'statistical analysis'],
    'user research': ['ux research', 'user testing'],
    'wireframing': ['wireframes', 'mockups'],
    'project management': ['pm', 'project coordination'],
    'version control': ['git', 'svn'],
    'responsive design': ['mobile-friendly', 'adaptive design'],
    'ui design': ['user interface', 'interface design'],
    'ux design': ['user experience', 'experience design'],
    'api design': ['rest api', 'graphql', 'api development'],
    'server management': ['devops', 'system administration'],
    'algorithms': ['data structures', 'computational methods'],
    'mathematics': ['math', 'maths', 'calculus', 'linear algebra'],
    'data processing': ['data engineering', 'etl'],
    'model deployment': ['mlops', 'model serving'],
    'tensorflow': ['tf', 'keras'],
    'pytorch': ['torch'],
    'figma': ['figma design'],
    'adobe xd': ['xd'],
    'design thinking': ['human-centered design', 'user-centered design'],
    'structural analysis': ['structural engineering', 'structural mechanics'],
    'autocad': ['cad', 'computer-aided design'],
    'material science': ['materials engineering', 'materials'],
    'construction': ['building', 'construction management'],
    'environmental engineering': ['environmental science', 'environmental design'],
    'surveying': ['land surveying', 'geomatics']
}

# Build a reverse mapping for lookups
REVERSE_SYNONYMS = {}
for main_term, synonyms in SYNONYMS.items():
    for synonym in synonyms:
        REVERSE_SYNONYMS[synonym] = main_term

def normalize_text(text):
    """Normalize text by converting to lowercase, removing special characters, and extra spaces"""
    if not text:
        return ""
    # Convert to lowercase
    text = text.lower()
    # Remove special characters except spaces and commas
    text = re.sub(r'[^\w\s,]', '', text)
    # Replace multiple spaces with a single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def normalize_items(items_text):
    """Split comma-separated text into normalized items"""
    if not items_text:
        return []
    
    # Split by comma and normalize each item
    items = [normalize_text(item) for item in items_text.split(',')]
    # Remove empty items
    return [item for item in items if item]

def standardize_skill(skill):
    """Convert skill to its standard form using synonyms dictionary"""
    skill = skill.lower().strip()
    
    # Check if it's a synonym and return the main term
    if skill in REVERSE_SYNONYMS:
        return REVERSE_SYNONYMS[skill]
    
    # Check if it's a plural form (simple s removal)
    if skill.endswith('s') and skill[:-1] in REVERSE_SYNONYMS:
        return REVERSE_SYNONYMS[skill[:-1]]
    
    # Return the original if no match
    return skill

def fuzzy_match_skills(user_skills, required_skills, threshold=80):
    """Match user skills with required skills using fuzzy matching"""
    matched_skills = []
    missing_skills = []
    
    # Standardize user skills
    standardized_user_skills = [standardize_skill(skill) for skill in user_skills]
    
    for req_skill in required_skills:
        # Check for exact match after standardization
        if req_skill in standardized_user_skills:
            matched_skills.append(req_skill)
            continue
        
        # Check for fuzzy matches
        best_match = None
        best_score = 0
        
        for user_skill in user_skills:
            # Calculate fuzzy match score
            score = fuzz.ratio(req_skill.lower(), user_skill.lower())
            
            # Check if this is the best match so far
            if score > best_score and score >= threshold:
                best_score = score
                best_match = req_skill
        
        if best_match:
            matched_skills.append(best_match)
        else:
            missing_skills.append(req_skill)
    
    return matched_skills, missing_skills