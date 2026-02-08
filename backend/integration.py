"""
Integration module for connecting backend with Claude agents and skills.

This module demonstrates how the FastAPI backend integrates with:
- Claude agents for specific tasks
- Claude skills for enhanced functionality
"""

from typing import Dict, Any, Optional
from fastapi import Depends, HTTPException, status
from sqlmodel import Session
import sys
import os

# Add the backend directory to the path to allow absolute imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    # Try absolute imports first (when running as a module from project root or directly)
    from database.db import get_session
    from api.deps import get_current_user
    from utils.security import verify_token
    from models.task import User, Task
    from schemas.task import UserResponse
except ImportError:
    try:
        # Try relative imports (when running as a module from project root)
        from .database.db import get_session
        from .api.deps import get_current_user
        from .utils.security import verify_token
        from .models.task import User, Task
        from .schemas.task import UserResponse
    except ImportError:
        # Last resort: direct import
        from backend.database.db import get_session
        from backend.api.deps import get_current_user
        from backend.utils.security import verify_token
        from backend.models.task import User, Task
        from backend.schemas.task import UserResponse


class AgentIntegration:
    """
    Integration class for connecting with Claude agents.
    """

    def __init__(self):
        self.agents = {
            "fastapi-backend-builder": {
                "description": "Expert in Python FastAPI development",
                "skills": ["async/await", "RESTful APIs", "Pydantic schemas", "dependency injection"]
            },
            "postgres-db-designer": {
                "description": "Expert in PostgreSQL and SQLModel",
                "skills": ["database modeling", "migrations", "relationships", "type annotations"]
            },
            "jwt-auth-specialist": {
                "description": "Expert in JWT authentication",
                "skills": ["token management", "user isolation", "security", "secret management"]
            },
            "security-hardening-specialist": {
                "description": "Expert in security best practices",
                "skills": ["input validation", "rate limiting", "error handling", "secure coding"]
            },
            "performance-optimizer": {
                "description": "Expert in performance optimization",
                "skills": ["caching", "database optimization", "async operations", "resource management"]
            }
        }

    def get_agent_capabilities(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get capabilities of a specific agent."""
        return self.agents.get(agent_name)

    def list_available_agents(self) -> Dict[str, str]:
        """List all available agents with their descriptions."""
        return {name: details["description"] for name, details in self.agents.items()}


class SkillIntegration:
    """
    Integration class for connecting with Claude skills.
    """

    def __init__(self):
        self.skills = {
            "fastapi": {
                "description": "FastAPI backend development",
                "competencies": ["async/await", "RESTful APIs", "Pydantic schemas", "dependency injection"]
            },
            "sqlmodel": {
                "description": "SQLModel and PostgreSQL database operations",
                "competencies": ["database modeling", "migrations", "relationships", "type annotations"]
            },
            "better-auth": {
                "description": "Better Auth integration for JWT management",
                "competencies": ["token management", "user isolation", "security", "secret management"]
            }
        }

    def get_skill_details(self, skill_name: str) -> Optional[Dict[str, Any]]:
        """Get details of a specific skill."""
        return self.skills.get(skill_name)

    def list_available_skills(self) -> Dict[str, str]:
        """List all available skills with their descriptions."""
        return {name: details["description"] for name, details in self.skills.items()}


# Initialize integration instances
agent_integration = AgentIntegration()
skill_integration = SkillIntegration()


def get_agent_integration():
    """Dependency to get agent integration instance."""
    return agent_integration


def get_skill_integration():
    """Dependency to get skill integration instance."""
    return skill_integration


# Example usage in API endpoints
def integrate_with_agents_and_skills(
    current_user: dict = Depends(get_current_user),
    agent_int: AgentIntegration = Depends(get_agent_integration),
    skill_int: SkillIntegration = Depends(get_skill_integration)
) -> Dict[str, Any]:
    """
    Example function demonstrating integration with agents and skills.
    This could be used as a dependency in API endpoints.
    """
    return {
        "user": current_user,
        "available_agents": agent_int.list_available_agents(),
        "available_skills": skill_int.list_available_skills()
    }


# Example endpoint that demonstrates integration
def register_integration_endpoints(app):
    """
    Register integration endpoints with the FastAPI app.
    This function should be called during app initialization.
    """
    from fastapi import APIRouter

    router = APIRouter(prefix="/integration", tags=["integration"])

    @router.get("/agents")
    def list_agents(agent_int: AgentIntegration = Depends(get_agent_integration)):
        """List all available Claude agents."""
        return agent_int.list_available_agents()

    @router.get("/agents/{agent_name}")
    def get_agent_details(agent_name: str, agent_int: AgentIntegration = Depends(get_agent_integration)):
        """Get details about a specific Claude agent."""
        agent_details = agent_int.get_agent_capabilities(agent_name)
        if not agent_details:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent '{agent_name}' not found"
            )
        return {agent_name: agent_details}

    @router.get("/skills")
    def list_skills(skill_int: SkillIntegration = Depends(get_skill_integration)):
        """List all available Claude skills."""
        return skill_int.list_available_skills()

    @router.get("/skills/{skill_name}")
    def get_skill_details(skill_name: str, skill_int: SkillIntegration = Depends(get_skill_integration)):
        """Get details about a specific Claude skill."""
        skill_details = skill_int.get_skill_details(skill_name)
        if not skill_details:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill '{skill_name}' not found"
            )
        return {skill_name: skill_details}

    @router.get("/capabilities")
    def get_all_capabilities(
        current_user: dict = Depends(get_current_user),
        agent_int: AgentIntegration = Depends(get_agent_integration),
        skill_int: SkillIntegration = Depends(get_skill_integration)
    ):
        """Get all available agents and skills."""
        return {
            "user": {
                "id": current_user.get("sub"),
                "email": current_user.get("email"),
                "name": current_user.get("name")
            },
            "agents": agent_int.list_available_agents(),
            "skills": skill_int.list_available_skills()
        }

    # Include the router in the main app
    app.include_router(router)