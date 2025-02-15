from pydantic import BaseModel

class RegisterModel(BaseModel):
    """Model for user registration."""
    full_name: str
    email: str
    password: str
    role: str
    
    
class LoginModel(BaseModel):
    """Model for user login."""
    email: str
    password: str