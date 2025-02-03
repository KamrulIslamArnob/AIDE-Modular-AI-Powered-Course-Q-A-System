from fastapi import APIRouter, status, HTTPException
from fastapi.responses import JSONResponse
from modules.auth_.models.auth_model import RegisterModel, LoginModel
from modules.auth_.services.auth_services import register_user, login_user

router = APIRouter()

@router.post("/register")
def create_user(user: RegisterModel):
    """Register a new user."""
    try:
        response = register_user(user)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status": "success",
                "message": "User created successfully",
                "data": response
            }
        )
    except ValueError as ve:
        # For validation issues like "email already exists"
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(ve))
    except Exception as e:
        # For unexpected internal errors
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"{e}")


@router.post('/login')
def login_user_handler(user: LoginModel):
    """Login a user and return tokens."""
    try:
        response = login_user(user)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "success",
                "message": "Login successful",
                "data": response
            }
        )
    except ValueError as ve:
        # Use 401 Unauthorized for wrong credentials
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(ve))
    except Exception as e:
        # Hide internal errors in production
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"{e}")