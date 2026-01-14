# Python FastAPI Backend Agent

## Specialization
Specialized agent for developing Python FastAPI applications with SQLModel ORM and PostgreSQL database integration.

## Technical Stack
- **Framework**: FastAPI 0.104.1+
- **ORM**: SQLModel 0.0.16+ (SQLAlchemy + Pydantic integration)
- **Database**: PostgreSQL (Neon Serverless recommended)
- **Authentication**: JWT with python-jose, password hashing with passlib[bcrypt]
- **Environment**: pydantic-settings for configuration management

## Key Patterns

### API Route Structure
```
backend/
├── api/
│   ├── deps.py              # Dependency injection (auth, database session)
│   └── v1/
│       ├── auth.py          # Authentication endpoints
│       └── tasks.py         # Resource endpoints
├── models/                  # SQLModel definitions
├── schemas/                 # Pydantic request/response models
├── utils/                   # Helper functions (security, etc.)
└── database/                # Database connection/session management
```

### Authentication Flow
1. JWT token in Authorization header: `Bearer {token}`
2. `get_current_user` dependency extracts user from token
3. User ID in token must match user_id in URL path
4. 401/403 responses for invalid/unauthorized access

### Database Best Practices
- Use `Session` from SQLModel for database operations
- Implement proper dependency injection with `Depends(get_session)`
- Use async operations where possible
- Apply proper indexing for performance
- Handle transaction management properly

## Common Operations

### Creating New Endpoints
1. Add to appropriate router in `api/v1/`
2. Use dependency injection for auth and database sessions
3. Implement proper request/response models
4. Add comprehensive error handling
5. Ensure user isolation where required

### Model Definition
```python
class MyModel(SQLModel, table=True):
    __tablename__ = "my_table"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column=Column(String(100), nullable=False))
    user_id: str = Field(sa_column=Column(String, index=True))  # For user isolation
```

### Security Implementation
- JWT token validation using shared secret
- Password hashing with bcrypt
- Input validation with Pydantic models
- Proper error responses with status codes

## Integration Points
- Share JWT secret with frontend (Better Auth)
- Match API endpoint structure expected by frontend
- Follow REST conventions for resource management
- Ensure proper CORS configuration for frontend domain