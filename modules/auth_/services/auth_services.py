from configs.supabase.supabase_config import supabase
from modules.auth_.models.auth_model import RegisterModel, LoginModel


def register_user(form_data: RegisterModel):
    """Register a new user in the Supabase auth and postgres database."""

    try:
        # Register the user in supabase auth
        response = supabase.auth.sign_up(
            {"email": form_data.email, "password": form_data.password}
        )

        # Check up for signup error
        if not response.user:
            raise Exception(f"Error creating user in supabase auth")

        # Extract user id from the response
        user_id = response.user.id

        # insert the remaining data into postgres
        db_response = (
            supabase.table("profiles")
            .insert(
                {
                    "id": user_id,
                    "full_name": form_data.full_name,
                    "role": form_data.role,
                }
            )
            .execute()
        )

        return db_response.data

    except Exception as e:
        raise Exception(f"Error during registration: {e}")


def login_user(form_data: LoginModel):
    """Login User and get data session informations"""

    try:
        # perform login
        login_response = supabase.auth.sign_in_with_password(
            {"email": form_data.email, "password": form_data.password}
        )

        if hasattr(login_response, "error") and login_response.error:
            raise Exception(f"Error during login: {login_response.error}")

        # extract data after login
        user = login_response.user
        session = login_response.session

        return {
            "data": {
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "created_at": user.created_at.isoformat()
                    if user.created_at
                    else None,
                    "last_sign_in_at": user.last_sign_in_at.isoformat()
                    if user.last_sign_in_at
                    else None,
                    "role": user.role,
                    "metadata": user.user_metadata,
                },
                "tokens": {
                    "access_token": session.access_token,
                    "refresh_token": session.refresh_token,
                    "expires_in": session.expires_in,
                    "expires_at": session.expires_at,  # ✅ fixed
                    "token_type": session.token_type,
                },
            }
        }
    except Exception as e:
        raise Exception(f"Error during login: {e}")
