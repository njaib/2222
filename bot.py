import telebot
import feedparser
import time
from deep_translator import GoogleTranslator
import re
import pycountry
import flag

# --- Configuration ---
BOT_TOKEN = "8805157616:AAHhD_bRckdy3CH_KkmGX8lXbLVg08OE83M"
CHANNEL_ID = "@AFGaziz"

RSS_FEEDS = [
    "http://feeds.bbci.co.uk/news/world/rss.xml",
    "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "http://feeds.reuters.com/reuters/topNews",
    "http://feeds.foxnews.com/foxnews/latest",
    "https://www.france24.com/en/rss",
    "https://rss.dw.com/xml/rss-en-all",
    "http://rss.cnn.com/rss/edition_world.rss",
    "https://www.theguardian.com/world/rss",
    "https://www.rt.com/rss/news/"
]

bot = telebot.TeleBot(BOT_TOKEN)
translator = GoogleTranslator(source='auto', target='fa')

sent_news = set()

def get_country_flag(text):
    for country in pycountry.countries:
        if country.name in text:
            return flag.flag(country.alpha_2)
    return "🌍"

def get_image_url(entry):
    if 'media_content' in entry:
        return entry.media_content[0].get('url')
    
    if 'links' in entry:
        for link in entry.links:
            if 'image' in link.get('type', ''):
                return link.get('href')
    
    if 'description' in entry:
        img_match = re.search(r'<img src="([^"]+)"', entry.description)
        if img_match:
            return img_match.group(1)

    return None

def process_news():
    for url in RSS_FEEDS:
        print(f"Checking feed: {url}")
        feed = feedparser.parse(url)

        for entry in feed.entries:
            news_id = entry.get('id', entry.link)

            if news_id in sent_news:
                continue

            try:
                title = entry.title
                summary = entry.get('summary', '')

                summary = re.sub('<[^<]+?>', '', summary)

                country_flag = get_country_flag(title + " " + summary)

                translated_title = translator.translate(title)
                translated_summary = translator.translate(summary[:1000])

                img_url = get_image_url(entry)

                caption = (
                    f"{country_flag} <b>{translated_title}</b>\n\n"
                    f"{translated_summary}\n\n"
                    f"🔗 <a href='{entry.link}'>مشاهده منبع خبر</a>\n"
                    f"🆔 {CHANNEL_ID}"
                )

                if img_url:
                    bot.send_photo(CHANNEL_ID, img_url, caption=caption, parse_mode='HTML')
                else:
                    bot.send_message(CHANNEL_ID, caption, parse_mode='HTML')

                print(f"Sent: {title}")
                sent_news.add(news_id)

                # 1 خبر در دقیقه
                time.sleep(60)

            except Exception as e:
                print(f"Error processing entry: {e}")
                continue


if __name__ == "__main__":
    print("Enhanced News Bot started...")

    while True:
        try:
            process_news()
            print("Cycle complete. Waiting for new updates...")
            time.sleep(30)

        except Exception as e:
            print(f"Global error: {e}")
            time.sleep(30)