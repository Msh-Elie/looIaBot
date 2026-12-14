import os
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ChatJoinRequestHandler,
    ContextTypes,
)

# --- CONFIG LOGGING ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logging.info("🚀 Démarrage du bot 2...")

# === CONFIGURATION ===
TOKEN6 = os.environ.get("TELEGRAM_TOKEN6")
CANAL_ID6_RAW = os.environ.get("CANAL_ID6")
CANAL_LINK6 = os.environ.get("CANAL_LINK6")
IMAGE_PATH6 = os.environ.get("IMAGE_PATH6", "assets/pu.jpg")

missing_config = [
    name
    for name, value in (
        ("TELEGRAM_TOKEN6", TOKEN6),
        ("CANAL_ID6", CANAL_ID6_RAW),
        ("CANAL_LINK6", CANAL_LINK6),
    )
    if not value
]
if missing_config:
    logging.error("❌ Variables d'environnement manquantes : %s", ", ".join(missing_config))
    raise SystemExit(1)

try:
    CANAL_ID6 = int(CANAL_ID6_RAW)
except ValueError:
    logging.error("❌ CANAL_ID6 doit être un identifiant numérique valide.")
    raise SystemExit(1)

if CANAL_ID6 == 0:
    logging.error("❌ CANAL_ID6 ne peut pas être égal à 0.")
    raise SystemExit(1)

if not os.path.exists(IMAGE_PATH6):
    logging.warning(f"⚠ Image introuvable : {os.path.abspath(IMAGE_PATH6)}")
else:
    logging.info(f"✅ Image trouvée : {os.path.abspath(IMAGE_PATH6)}")

# === MESSAGE D'ACCUEIL ===
WELCOME_MESSAGE = (
    "Bienvenue sur mon canal ! 💕\n\n"
    "Je suis Lola, une petite timide qui peut être très coquine une fois qu'elle est à l'aise.\n\n"
    "Je sais pourquoi tu es là… et tu vas trouver exactement ce que tu cherches 😏\n\n"
    "Sache que je suis douce, un peu taquine, et que j’aime vraiment discuter avant de passer aux choses sérieuses. "
    "Si tu es cool, je le serai aussi 🥺\n\n"
    "Avant d’accéder à mon canal privé, es-tu bien majeur ? 🔞"
)

# --- Fonction pour afficher le message principal après validation ---
async def show_main_menu(user_id, bot):
    """Montre le message principal et les liens après confirmation"""
    try:
        keyboard = [
            [InlineKeyboardButton("🔥 Accéder au canal privé", url=CANAL_LINK6)]
        ]

        await bot.send_message(
            chat_id=user_id,
            text=(
                "Tu peux maintenant rejoindre mon canal privé ! 🔥\n\n"
                "Ce que je poste ici n’est qu’un avant-goût.\n\n"
                "Les vrais moments et le contenu que je ne montre à personne d’autre se passent en DM, "
                "avec ceux qui prennent le temps de me parler et qui sont prêts à mettre des Stars.\n\n"
                "Les plus généreux sont toujours mieux traités 😏\n\n"
                "Clique en dessous pour entrer 👇"
            ),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        logging.info(f"✅ Message principal envoyé à {user_id}")
    except Exception as e:
        logging.error(f"❌ Erreur envoi message principal à {user_id}: {e}")

# --- Fonction d'envoi du premier message (welcome) ---
async def send_welcome(user_id, context):
    # Bouton qui ouvre directement le bot avec start
    bot_username = context.application.bot_data["bot_username"]
    keyboard = [[InlineKeyboardButton(
        "✅ OUI, JE SUIS MAJEUR",
        url=f"https://t.me/{bot_username}?start=confirm"
    )]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    try:
        with open(IMAGE_PATH6, "rb") as photo:
            await context.bot.send_photo(
                chat_id=user_id,
                photo=photo,
                caption=WELCOME_MESSAGE,
                reply_markup=reply_markup
            )
            logging.info(f"✅ Message de bienvenue envoyé à {user_id}")
    except Exception as e:
        logging.error(f"❌ Erreur envoi photo/bouton à {user_id}: {e}")

# --- /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    logging.info("/start reçu de %s avec args=%s", user_id, context.args)

    # Vérifie si le paramètre start=confirm a été passé
    if context.args == ["confirm"]:
        logging.info("Confirmation reçue de %s; envoi du message puis approbation", user_id)
        await show_main_menu(user_id, context.bot)
        try:
            await context.bot.approve_chat_join_request(chat_id=CANAL_ID6, user_id=user_id)
            logging.info(f"✅ Demande d'approbation acceptée pour {user_id}")
        except Exception as e:
            logging.warning(f"⚠ Impossible d'approuver {user_id}: {e}")
    else:
        await send_welcome(user_id, context)

# --- Demande de rejoindre le canal ---
async def on_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    join_request = update.chat_join_request
    logging.info(
        "📨 Requête join reçue de %s; envoi du message au chat temporaire autorisé",
        join_request.from_user.id,
    )
    await send_welcome(join_request.user_chat_id, context)


async def post_init(application):
    bot_info = await application.bot.get_me()
    if not bot_info.username:
        raise RuntimeError("Le bot Telegram n'a pas de nom d'utilisateur public.")
    application.bot_data["bot_username"] = bot_info.username
    logging.info("Bot Telegram authentifié : @%s", bot_info.username)

# === CONFIGURATION DU BOT ===
app_bot = ApplicationBuilder().token(TOKEN6).post_init(post_init).build()

app_bot.add_handler(CommandHandler("start", start))
app_bot.add_handler(ChatJoinRequestHandler(on_join_request))

# === LANCEMENT DU BOT (polling) ===
if __name__ == "__main__":
    logging.info("🚀 Lancement du bot2 en mode POLLING (Render Background Worker)")
    # Python 3.14 ne crée plus de boucle d'événements automatiquement
    asyncio.set_event_loop(asyncio.new_event_loop())
    app_bot.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=False,
    )
