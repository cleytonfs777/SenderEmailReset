import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()

MSG_SUCCESS_TEXT = (
    "Senha do sistema PRODEMGE resetada com sucesso. Sua senha padrão será: "
    "SNHRCF. Para a sua segurança crie uma nova senha"
)
MSG_ERROR_TEXT = (
    "Cadastro não localizado no sistema. Entre em contato com o administrador "
    "através do telefone (31) 3915-7699."
)


def send_email(
    message_body,
    email_to,
    assunto="Sua solicitação de Recuperação foi processada!!",
):
    email_from = os.getenv("EMAILAPP")
    password = os.getenv("SENHAAPP")

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = email_from
    msg["To"] = email_to
    msg.set_content(
        "Seu e-mail não suporta HTML. Por favor, habilite a exibição de conteúdo HTML."
    )
    msg.add_alternative(message_body, subtype="html")

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(email_from, password)
            smtp.send_message(msg)
            return True
    except Exception as e:
        print(f"Erro ao enviar email: {e}")
        return False


def _email_shell(accent_color, badge_bg, badge_text, badge_label, title, body_html, footer_note):
    return f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
</head>
<body style="margin:0; padding:0; background-color:#eef1f4; font-family:Arial, Helvetica, sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#eef1f4; padding:32px 12px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px; background-color:#ffffff; border-radius:12px; overflow:hidden; box-shadow:0 8px 24px rgba(15, 23, 42, 0.08);">
          <tr>
            <td style="background:linear-gradient(135deg, {accent_color} 0%, #0f172a 100%); padding:28px 32px;">
              <p style="margin:0 0 8px 0;">
                <span style="display:inline-block; background-color:{badge_bg}; color:{badge_text}; font-size:12px; font-weight:700; letter-spacing:0.6px; text-transform:uppercase; padding:6px 12px; border-radius:999px;">
                  {badge_label}
                </span>
              </p>
              <h1 style="margin:0; color:#ffffff; font-size:22px; line-height:1.35; font-weight:700;">
                {title}
              </h1>
            </td>
          </tr>
          <tr>
            <td style="padding:32px;">
              {body_html}
            </td>
          </tr>
          <tr>
            <td style="padding:18px 32px 28px 32px; border-top:1px solid #e2e8f0;">
              <p style="margin:0; color:#64748b; font-size:12px; line-height:1.5;">
                {footer_note}
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def send_email_full(email, type="success"):
    msg_success = _email_shell(
        accent_color="#166534",
        badge_bg="rgba(255,255,255,0.18)",
        badge_text="#ffffff",
        badge_label="PRODEMGE",
        title="Senha resetada com sucesso",
        body_html="""
              <p style="margin:0 0 18px 0; color:#334155; font-size:16px; line-height:1.6;">
                Sua solicitação de recuperação foi processada. Use a senha padrão abaixo para acessar o sistema:
              </p>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 22px 0;">
                <tr>
                  <td align="center" style="background-color:#f0fdf4; border:1px solid #bbf7d0; border-radius:10px; padding:22px 16px;">
                    <p style="margin:0 0 8px 0; color:#166534; font-size:12px; font-weight:700; letter-spacing:1px; text-transform:uppercase;">
                      Senha padrão
                    </p>
                    <p style="margin:0; color:#14532d; font-size:32px; font-weight:800; letter-spacing:4px; font-family:Consolas, 'Courier New', monospace;">
                      SNHRCF
                    </p>
                  </td>
                </tr>
              </table>
              <p style="margin:0; color:#475569; font-size:14px; line-height:1.6; background-color:#f8fafc; border-left:4px solid #22c55e; padding:14px 16px; border-radius:0 8px 8px 0;">
                Por segurança, altere essa senha assim que fizer o primeiro acesso.
              </p>
        """,
        footer_note="Mensagem automática do sistema de recuperação de senha. Não responda este e-mail.",
    )

    msg_error = _email_shell(
        accent_color="#b91c1c",
        badge_bg="rgba(255,255,255,0.18)",
        badge_text="#ffffff",
        badge_label="PRODEMGE",
        title="Cadastro não localizado",
        body_html="""
              <p style="margin:0 0 18px 0; color:#334155; font-size:16px; line-height:1.6;">
                Não encontramos um cadastro correspondente à sua solicitação no sistema.
              </p>
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 8px 0;">
                <tr>
                  <td style="background-color:#fef2f2; border:1px solid #fecaca; border-radius:10px; padding:20px 18px;">
                    <p style="margin:0 0 10px 0; color:#991b1b; font-size:13px; font-weight:700; letter-spacing:0.4px; text-transform:uppercase;">
                      Contato do administrador
                    </p>
                    <p style="margin:0; color:#7f1d1d; font-size:22px; font-weight:800; letter-spacing:0.5px;">
                      (31) 3915-7699
                    </p>
                    <p style="margin:10px 0 0 0; color:#9f1239; font-size:14px; line-height:1.5;">
                      Entre em contato para verificar seus dados e concluir a recuperação.
                    </p>
                  </td>
                </tr>
              </table>
        """,
        footer_note="Mensagem automática do sistema de recuperação de senha. Não responda este e-mail.",
    )

    if type == "success":
        return send_email(msg_success, email)
    return send_email(msg_error, email)


def send_email_teste(msg_body, e_to):
    return True


if __name__ == "__main__":
    send_email_full("cleyton.jesus@bombeiros.mg.gov.br")
