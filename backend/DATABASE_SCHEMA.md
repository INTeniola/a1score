# A1Score Database Schema

## Overview
This document describes the PostgreSQL database schema for the A1Score AI study tool application.

## Tables

### 1. Users
Stores user account information and study preferences.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique user identifier |
| email | VARCHAR | UNIQUE, NOT NULL | User's email address |
| username | VARCHAR | UNIQUE, NOT NULL | User's username |
| hashed_password | VARCHAR | NOT NULL | Bcrypt hashed password |
| is_active | BOOLEAN | DEFAULT TRUE | Account status |
| study_preferences | JSON | DEFAULT {} | User's study preferences |
| created_at | TIMESTAMP | DEFAULT NOW() | Account creation time |
| updated_at | TIMESTAMP | | Last update time |

### 2. Documents
Stores uploaded study documents and their metadata.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique document identifier |
| title | VARCHAR(255) | NOT NULL | Document title |
| content | TEXT | NOT NULL | Document content |
| user_id | INTEGER | FOREIGN KEY | Owner of the document |
| upload_date | TIMESTAMP | DEFAULT NOW() | Upload timestamp |
| file_type | ENUM | NOT NULL | PDF, DOCX, TXT, MD, HTML |
| file_size | INTEGER | | File size in bytes |
| file_path | VARCHAR(500) | | Path to uploaded file |

### 3. Study_Sessions
Tracks user study sessions and their details.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique session identifier |
| user_id | INTEGER | FOREIGN KEY | User who studied |
| duration | FLOAT | NOT NULL | Session duration in minutes |
| topics_covered | JSON | DEFAULT [] | List of topics studied |
| session_date | TIMESTAMP | DEFAULT NOW() | When session occurred |
| notes | VARCHAR(1000) | | Optional session notes |
| efficiency_score | FLOAT | | Efficiency rating (1-10) |

### 4. Quizzes
Stores quiz questions and configuration.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique quiz identifier |
| document_id | INTEGER | FOREIGN KEY | Source document |
| title | VARCHAR(255) | NOT NULL | Quiz title |
| questions | JSON | NOT NULL | Array of questions |
| difficulty_level | ENUM | NOT NULL | EASY, MEDIUM, HARD, EXPERT |
| created_at | TIMESTAMP | DEFAULT NOW() | Creation time |
| is_active | BOOLEAN | DEFAULT TRUE | Quiz status |
| time_limit | INTEGER | | Time limit in minutes |
| passing_score | INTEGER | DEFAULT 70 | Passing score percentage |

### 5. Quiz_Attempts
Records user quiz attempts and results.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique attempt identifier |
| quiz_id | INTEGER | FOREIGN KEY | Quiz attempted |
| user_id | INTEGER | FOREIGN KEY | User who attempted |
| answers | JSON | NOT NULL | User's answers |
| score | FLOAT | NOT NULL | Score percentage |
| time_taken | FLOAT | | Time taken in minutes |
| completed_at | TIMESTAMP | DEFAULT NOW() | Completion time |
| is_passed | BOOLEAN | DEFAULT FALSE | Whether user passed |

### 6. User_Progress
Tracks user progress across different topics.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | Unique progress identifier |
| user_id | INTEGER | FOREIGN KEY | User whose progress |
| topic | VARCHAR(255) | NOT NULL | Topic name |
| completion_percentage | FLOAT | NOT NULL | Completion (0.0-100.0) |
| last_studied | TIMESTAMP | DEFAULT NOW() | Last study time |
| study_time | FLOAT | DEFAULT 0.0 | Total study time in minutes |
| difficulty_level | VARCHAR(50) | | Current difficulty |
| mastery_score | FLOAT | DEFAULT 0.0 | Mastery score (0.0-10.0) |
| notes | VARCHAR(1000) | | User notes |
| metadata | JSON | DEFAULT {} | Additional data |

## Relationships

- **Users** → **Documents** (1:many) - A user can have multiple documents
- **Users** → **Study_Sessions** (1:many) - A user can have multiple study sessions
- **Users** → **User_Progress** (1:many) - A user can have progress in multiple topics
- **Users** → **Quiz_Attempts** (1:many) - A user can attempt multiple quizzes
- **Documents** → **Quizzes** (1:many) - A document can have multiple quizzes
- **Quizzes** → **Quiz_Attempts** (1:many) - A quiz can have multiple attempts

## Indexes

- Primary keys on all tables
- Unique indexes on user email and username
- Foreign key indexes for efficient joins
- Indexes on frequently queried columns (upload_date, session_date, topic)

## Enums

### FileType
- PDF
- DOCX
- TXT
- MD
- HTML

### DifficultyLevel
- EASY
- MEDIUM
- HARD
- EXPERT

## JSON Fields

### study_preferences (Users)
```json
{
  "preferred_difficulty": "medium",
  "study_reminders": true,
  "daily_goal_minutes": 60,
  "topics_of_interest": ["math", "science"]
}
```

### topics_covered (Study_Sessions)
```json
["algebra", "calculus", "statistics"]
```

### questions (Quizzes)
```json
[
  {
    "id": 1,
    "question": "What is 2+2?",
    "options": ["3", "4", "5", "6"],
    "correct_answer": 1,
    "explanation": "Basic addition"
  }
]
```

### answers (Quiz_Attempts)
```json
{
  "1": 1,
  "2": 3,
  "3": 0
}
```

### metadata (User_Progress)
```json
{
  "last_quiz_score": 85.5,
  "streak_days": 7,
  "favorite_resources": ["textbook", "videos"]
}
```
