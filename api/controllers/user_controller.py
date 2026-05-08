from fastapi import HTTPException, status
from api.repository.user import UserRepository
from api.utils.send_mail import SendMail

class UserController:
    @staticmethod
    def get_user_permissions(user_id: int):
        user = UserRepository.find_and_verify_user(user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Usuario no encontrado"
            )
        
        permissions = UserRepository.get_user_permissions(user_id)
        
        if permissions is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="El usuario no posee permisos registrados."
            )
        
        return permissions
    
    @staticmethod
    def create_user(email: str, roles: list):
        user_exists = UserRepository.check_user_exists_by_email(email)

        if user_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Ya existe un usuario registrado con este correo."
            )
        
        response = UserRepository.create_user(email, roles)

        if response is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="Error al crear el usuario."
            )
        
        return response

    @staticmethod
    def send_email(email):
        try:
            response = SendMail().send_invitation_email(email)

            if response:
                return True
            return False
        except Exception as e:
            print(f"Error {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al enviar el correo de invitacion."
            )
