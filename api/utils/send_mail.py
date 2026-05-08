
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib

from api.utils.env_keys import EMAIL, EMAIL_PASSWORD

INVITATION_MSG = {
    'subject': '¡Bienvenido a RacksLink! Tu red logística te espera',
    'body': """
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee;">
            <div style="text-align: center; padding-bottom: 20px;">
                <h1 style="color: #0056b3;">¡Hola!</h1>
                <p style="font-size: 18px;">Has sido invitado a formar parte de <strong>RacksLink</strong>.</p>
                <p>Conéctate con la red de logística más eficiente y lleva tus operaciones al siguiente nivel.</p>
            </div>
    
            <div style="text-align: center; margin: 30px 0;">
                <a href="URL_DE_TU_PLATAFORMA" style="background-color: #007bff; color: white; padding: 15px 25px; text-decoration: none; border-radius: 5px; font-weight: bold; font-size: 16px; display: inline-block;">
                    Aceptar Invitación y Comenzar
                </a>
            </div>
    
            <hr style="border: 0; border-top: 1px solid #eee; margin: 40px 0;">
    
            <div style="text-align: center;">
                <p style="font-size: 14px; color: #666;">También puedes descargar nuestra aplicación móvil:</p>
                <div style="margin-top: 15px;">
                    <a href="URL_PLAY_STORE" style="display: inline-block; margin: 5px;">
                        <img src="https://upload.wikimedia.org/wikipedia/commons/7/78/Google_Play_Store_badge_EN.svg" alt="Get it on Google Play" style="height: 45px;">
                    </a>
                    <a href="URL_APP_STORE" style="display: inline-block; margin: 5px;">
                        <img src="https://upload.wikimedia.org/wikipedia/commons/3/3c/Download_on_the_App_Store_Badge.svg" alt="Download on the App Store" style="height: 45px;">
                    </a>
                </div>
            </div>
    
            <div style="text-align: center; margin-top: 40px; font-size: 12px; color: #999;">
                <p>&copy; 2026 RacksLink. Todos los derechos reservados.</p>
            </div>
        </body>
        </html>
    """
}

SECURITY_CODE_MSG = {
    'subject': 'Código de Verificación de Seguridad para RacksLink',
    'body': """
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee;">
            <div style="text-align: center; padding-bottom: 20px;">
                <h1 style="color: #FFA500;">¡Verificación de Seguridad!</h1>
                <p style="font-size: 18px;">Tu código de verificación es:</p>
                <p style="font-size: 24px; font-weight: bold; color: #0056b3;">{code}</p>
                <p>Por favor, usa este código para completar tu proceso de verificación.</p>
                <p>Este código expirará en los próximos 10 minutos.</p>
            </div>
            <div style="text-align: center; margin-top: 40px; font-size: 12px; color: #999;">
                <p>&copy; 2026 RacksLink. Todos los derechos reservados.</p>
            </div>
        </body>
        </html>
    """
}

EMAIL_VERIFIED_MSG = {
    'subject': '¡Correo Electrónico Verificado en RacksLink!',
    'body': """
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee;">
            <div style="text-align: center; padding-bottom: 20px;">
                <h1 style="color: #28A745;">¡Correo Verificado!</h1>
                <p style="font-size: 18px;">Tu dirección de correo electrónico ha sido verificada exitosamente en <strong>RacksLink</strong>.</p>
                <p>Ahora puedes disfrutar de todas las funcionalidades de nuestra plataforma.</p>
            </div>
            <div style="text-align: center; margin-top: 40px; font-size: 12px; color: #999;">
                <p>&copy; 2026 RacksLink. Todos los derechos reservados.</p>
            </div>
        </body>
        </html>
    """
}

REGISTRATION_COMPLETE_MSG = {
    'subject': '¡Bienvenido a RacksLink! Tu registro ha sido completado.',
    'body': """
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee;">
            <div style="text-align: center; padding-bottom: 20px;">
                <h1 style="color: #007bff;">¡Registro Completado!</h1>
                <p style="font-size: 18px;">¡Felicidades! Tu cuenta en <strong>RacksLink</strong> ha sido creada exitosamente.</p>
                <p>Estamos emocionados de tenerte a bordo. Haz clic en el botón de abajo para iniciar sesión y comenzar a explorar.</p>
            </div>
            <div style="text-align: center; margin: 30px 0;">
                <a href="URL_DE_INICIO_SESION" style="background-color: #007bff; color: white; padding: 15px 25px; text-decoration: none; border-radius: 5px; font-weight: bold; font-size: 16px; display: inline-block;">
                    Iniciar Sesión
                </a>
            </div>
            <div style="text-align: center; margin-top: 40px; font-size: 12px; color: #999;">
                <p>&copy; 2026 RacksLink. Todos los derechos reservados.</p>
            </div>
        </body>
        </html>
    """
}


class SendMail:
    def __init__(self):
        self.sender = EMAIL
        self._password = EMAIL_PASSWORD

    def _send_email(self, receiver: str, subject: str, body: str):
        message = MIMEMultipart()
        message["From"] = self.sender
        message["To"] = receiver
        message["Subject"] = subject
        message.attach(MIMEText(body, "html"))

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(self.sender, self._password)
        server.send_message(message)
        server.close()
        return True

    def send_invitation_email(self, receiver: str):
        subject = INVITATION_MSG.get("subject")
        body = INVITATION_MSG.get("body")
        return self._send_email(receiver, subject, body)

    def send_security_code_email(self, receiver: str, code: str):
        subject = SECURITY_CODE_MSG.get("subject")
        body = SECURITY_CODE_MSG.get("body").format(code=code)
        return self._send_email(receiver, subject, body)

    def send_email_verified_email(self, receiver: str):
        subject = EMAIL_VERIFIED_MSG.get("subject")
        body = EMAIL_VERIFIED_MSG.get("body")
        return self._send_email(receiver, subject, body)

    def send_registration_complete_email(self, receiver: str):
        subject = REGISTRATION_COMPLETE_MSG.get("subject")
        body = REGISTRATION_COMPLETE_MSG.get("body")
        return self._send_email(receiver, subject, body)