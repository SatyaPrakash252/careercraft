# CareerCraft

A web application that helps students and job seekers discover career paths based on their skills and interests.

## Project Purpose

CareerCraft is designed to bridge the gap between job seekers' current skills and the requirements of various career paths. The application provides:

- User registration and profile management with secure authentication
- Skills and interests tracking with real-time updates
- Advanced career path suggestions using fuzzy matching and synonyms
- Skill gap analysis with recommended learning actions and direct links to courses
- Admin interface for career database management

## Setup Instructions

### Local Setup

1. Clone this repository
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python app.py
   ```
4. Access the application at http://localhost:5000

### Docker Setup

1. Clone this repository
2. Build and run using Docker Compose:
   ```
   docker-compose up
   ```
3. Access the application at http://localhost:5000

## Database

The application uses SQLite for data storage. The database file (`careercraft.db`) will be created automatically on the first run of the application.

## Technical Features

### Security Features
- Environment-based SECRET_KEY configuration
- Secure session cookies (HTTPOnly, SameSite=Lax)
- CSRF protection on all forms
- Rate limiting for login attempts (5 per minute)
- Input validation for usernames and passwords

### Matching Algorithm
- Text normalization for consistent skill comparison
- Synonym dictionary for common skill variations
- Fuzzy matching using Levenshtein distance

### Architecture
- Flask web framework
- SQLite database for data storage
- External JSON file for career data management
- Modular code structure with utility functions
- CI/CD with GitHub Actions

## Future Upgrades

- AI-powered skill matching using embeddings
- Resume parsing for automatic skill extraction
- Integration with job posting APIs
- Career path progression visualization
- Mentorship connection features

## License

MIT