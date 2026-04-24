from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

pontos = {}
usuarios = {}

async def registrar_usuario(update: Update):
    user = update.effective_user
    if user:
        usuarios[user.id] = {
            "nome": user.first_name,
            "username": user.username
        }

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await registrar_usuario(update)
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Bem-vindo! 👋\n\nUse /ranking para ver os melhores 👑"
    )

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    member = await context.bot.get_chat_member(
        update.effective_chat.id,
        update.effective_user.id
    )
    return member.status in ["administrator", "creator"]

def buscar_usuario_por_username(username):
    username = username.lower()
    for user_id, dados in usuarios.items():
        if dados["username"] and dados["username"].lower() == username:
            return user_id, dados
    return None, None

async def add_pontos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await registrar_usuario(update)

    if not await is_admin(update, context):
        await context.bot.send_message(update.effective_chat.id, "❌ Apenas administradores podem usar.")
        return

    try:
        if update.message.reply_to_message:
            if len(context.args) < 1:
                await context.bot.send_message(update.effective_chat.id, "Uso: /addpontos 10")
                return

            user = update.message.reply_to_message.from_user
            quantidade = int(context.args[0])
            user_id = user.id
            nome = user.first_name

        else:
            if len(context.args) < 2:
                await context.bot.send_message(update.effective_chat.id, "Uso: /addpontos @usuario 10")
                return

            username = context.args[0].replace("@", "")
            quantidade = int(context.args[1])

            user_id, dados = buscar_usuario_por_username(username)

            if not user_id:
                await context.bot.send_message(update.effective_chat.id, "❌ Usuário não encontrado.")
                return

            nome = dados["nome"]

        pontos[user_id] = pontos.get(user_id, 0) + quantidade

        await context.bot.send_message(
            update.effective_chat.id,
            f"✅ {quantidade} pontos para {nome}!"
        )

    except ValueError:
        await context.bot.send_message(update.effective_chat.id, "❌ Quantidade inválida.")
    except Exception as e:
        print("Erro:", e)
        await context.bot.send_message(update.effective_chat.id, "❌ Erro ao executar comando.")

async def ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await registrar_usuario(update)

    if not pontos:
        await context.bot.send_message(update.effective_chat.id, "Sem pontuações ainda.")
        return

    top = sorted(pontos.items(), key=lambda x: x[1], reverse=True)[:10]

    msg = "🏆 Top 10:\n\n"
    for i, (user_id, pts) in enumerate(top, 1):
        nome = usuarios.get(user_id, {}).get("nome", "Usuário")
        msg += f"{i}. {nome} - {pts} pts\n"

    await context.bot.send_message(update.effective_chat.id, msg)

async def mensagens(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await registrar_usuario(update)

import os

token = os.getenv("BOT_TOKEN")
app = ApplicationBuilder().token(token).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addpontos", add_pontos))
app.add_handler(CommandHandler("ranking", ranking))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensagens))

print("Bot rodando...")
app.run_polling()