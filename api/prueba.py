import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Configuración
user = "colmenaresabrahan5f@gmail.com"
app_password = "dter ekgo psoj qtkf" # La que generaste en el paso anterior
receiver = "colmenaresabrahan5f@gmail.com" # <--- ¡Aquí pon el que quieras probar!

# Crear el mensaje
message = MIMEMultipart()
message["From"] = user
message["To"] = receiver
message["Subject"] = "Prueba de envío libre"

body = """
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
message.attach(MIMEText(body, _subtype="html", _charset="utf-8"))

try:
    # Conexión al servidor Gmail (Puerto 465 para SSL)
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(user, app_password)
    server.send_message(message)
    server.close()
    print("¡Correo enviado con éxito a cualquier destinatario!")
except Exception as e:
    print(f"Error al enviar: {e}")